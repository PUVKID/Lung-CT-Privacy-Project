"""고정 1만장 PNG 분류: 독립 초기화, 실제 조기 종료, 검증 최적 모델, 완전 에폭 재개."""
from __future__ import annotations
import csv
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import random
import secrets
import time
import numpy as np
import torch
from torch import nn
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score
from .identity import (PROTOCOL, SIGMAS, REGIMES, PIPELINE_IDENTITY, validate_config, prepare_run,
                       condition_binding, assert_binding, file_sha256, json_digest, safe_path)
from .input_pipeline import make_loader
from .checkpoint_io import (atomic_torch_save, replace_with_retry, _unique_stage, CheckpointSaveError,
                            best_effort_alias, classifier_snapshot_path, classifier_snapshots, prune_classifier_snapshots)
from .model import SplitResNet50, block_weight_downloads
from .state import atomic_json, now_kst, check_stop_requested


def seed_everything(seed, cpu_threads=4):
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(cpu_threads)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)


def tensor_state_digest(state):
    digest = hashlib.sha256()
    for name, tensor in sorted(state.items()):
        item = tensor.detach().cpu().contiguous()
        digest.update(json.dumps([name, str(item.dtype), list(item.shape)]).encode())
        digest.update(item.reshape(-1).view(torch.uint8).numpy().tobytes())
    return digest.hexdigest()


def cpu_state(model):
    return {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}


def capture_rng():
    np_state = np.random.get_state()
    return {'torch': torch.get_rng_state(),
            'cuda': torch.cuda.get_rng_state_all() if torch.cuda.is_initialized() else [],
            'python': random.getstate(),
            'numpy': [np_state[0], np_state[1].tolist(), np_state[2], np_state[3], np_state[4]]}


def restore_rng(value):
    torch.set_rng_state(value['torch'].cpu())
    if value['cuda'] and torch.cuda.is_available():
        torch.cuda.set_rng_state_all([x.cpu() for x in value['cuda']])
    random.setstate(value['python'])
    name, array, position, gaussian, cached = value['numpy']
    np.random.set_state((name, np.asarray(array, dtype=np.uint32), position, gaussian, cached))


def stable_binary_loss(logits, target, *, smoothing=0., reduction='mean', dtype=torch.float32):
    # Hard-label evaluation uses signed softplus to avoid cancellation near p=0/1.
    x, y = logits.to(dtype), target.to(dtype)
    hard = torch.nn.functional.softplus(-x * (2 * y - 1))
    if smoothing:
        uniform = .5 * (torch.nn.functional.softplus(-x) + torch.nn.functional.softplus(x))
        values = (1 - smoothing) * hard + smoothing * uniform
    else:
        values = hard
    if reduction == 'sum':
        return values.sum()
    if reduction == 'none':
        return values
    if reduction != 'mean':
        raise ValueError('지원하지 않는 손실 집계입니다.')
    return values.mean()


def binary_metrics(labels, logits):
    y, score = np.asarray(labels, dtype=np.int64), np.asarray(logits, dtype=np.float64)
    if len(y) == 0 or len(y) != len(score) or not np.isfinite(score).all() or not set(y).issubset({0, 1}):
        raise ValueError('정답 또는 실제 모델 예측이 유효하지 않습니다.')
    p = np.empty_like(score)
    pos = score >= 0
    p[pos] = 1 / (1 + np.exp(-score[pos]))
    exp = np.exp(score[~pos])
    p[~pos] = exp / (1 + exp)
    predicted = (score >= 0).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel()
    div = lambda a, b: float(a / b) if b else None
    confidence = np.where(predicted == 1, p, 1-p)
    correct = predicted == y
    ece = 0.
    for lo, hi in zip(np.linspace(0, 1, 11)[:-1], np.linspace(0, 1, 11)[1:]):
        selected = (confidence >= lo) & (confidence < hi if hi < 1 else confidence <= hi)
        if selected.any():
            ece += selected.mean() * abs(correct[selected].mean() - confidence[selected].mean())
    present_recalls = [value for value in [div(tp, tp+fn), div(tn, tn+fp)] if value is not None]
    mcc_denominator = math.sqrt(float((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn)))
    return {'accuracy': float(correct.mean()), 'n_images': len(y),
            'n_correct': int(correct.sum()), 'n_errors': int((~correct).sum()),
            'auc': float(roc_auc_score(y, score)) if len(set(y)) == 2 else None,
            'pr_auc': float(average_precision_score(y, score)) if len(set(y)) == 2 else None,
            'balanced_accuracy': float(np.mean(present_recalls)),
            'ok_accuracy': div(tn, tn+fp), 'ng_accuracy': div(tp, tp+fn),
            'ok_support': int(tn+fp), 'ng_support': int(tp+fn),
            'sensitivity': div(tp, tp+fn), 'specificity': div(tn, tn+fp),
            'precision': div(tp, tp+fp), 'negative_predictive_value': div(tn, tn+fn),
            'f1': float(div(2*tp, 2*tp+fp+fn) or 0.),
            'mcc': float((tp*tn-fp*fn)/mcc_denominator) if mcc_denominator else 0.,
            'brier_score': float(np.mean((p-y)**2)),
            'ece_10_bins': float(ece), 'confusion_matrix': [[int(tn), int(fp)], [int(fn), int(tp)]],
            'threshold': .5, 'ranking_score': 'raw_logits', 'evaluation_unit': 'image',
            'patient_grouping': False}


class TrainingControl:
    def __init__(self, *, patience=15, min_delta=1e-4, min_epochs=20, enabled=True):
        if patience < 1 or min_epochs < 1 or min_delta < 0:
            raise ValueError('조기 종료 설정 오류')
        self.patience, self.min_delta, self.min_epochs, self.enabled = patience, min_delta, min_epochs, enabled
        self.best_loss = math.inf
        self.best_epoch = 0
        self.meaningful_best = math.inf
        self.stale_epochs = 0
        self.stop_reason = None

    def observe(self, loss, epoch):
        if not math.isfinite(loss) or loss < 0:
            raise ValueError('검증 손실이 유한하지 않습니다.')
        improved = loss < self.best_loss
        if improved:
            self.best_loss, self.best_epoch = float(loss), int(epoch)
        if loss < self.meaningful_best - self.min_delta:
            self.meaningful_best, self.stale_epochs = float(loss), 0
        else:
            self.stale_epochs += 1
        stop = self.enabled and epoch >= self.min_epochs and self.stale_epochs >= self.patience
        if stop:
            self.stop_reason = 'early_stopping_validation_loss'
        return improved, stop

    def state_dict(self):
        return dict(self.__dict__)

    def load_state_dict(self, state):
        for key in ('patience', 'min_delta', 'min_epochs', 'enabled'):
            if state.get(key) != getattr(self, key):
                raise ValueError('체크포인트의 조기 종료 정책이 다릅니다: ' + key)
        self.__dict__.update(state)


def training_only_augmentation(images, probability):
    # Training-only label preserving mirror. Source PNG remains the exact fixed generated file.
    if probability <= 0 or images.shape[0] == 0:
        return images
    selection = torch.rand(images.shape[0], device=images.device) < probability
    mirrored = torch.flip(images, dims=(-1,))
    return torch.where(selection.view(-1, 1, 1, 1), mirrored, images)


def training_forward(model, images):
    if model.regime == 'split_trainable':
        logits, packet, wire = model.split_forward_from_blurred(images)
        if not packet.requires_grad or not wire.is_leaf or wire.grad_fn is not None or packet.dtype != torch.float32:
            raise AssertionError('실제 Conv1 전송/기울기 반환 경계가 다릅니다.')
        return logits, (packet, wire)
    return model.forward_from_blurred(images), None


def backward_loss(loss, scaler, boundary):
    scaler.scale(loss).backward()
    if boundary is not None:
        packet, wire = boundary
        if wire.grad is None or wire.grad.shape != packet.shape:
            raise AssertionError('후단에서 앞단으로 반환할 기울기가 없습니다.')
        packet.backward(wire.grad.detach())


def _state(state, **values):
    if state is not None:
        state.update(**values)


def empty_condition_progress():
    """새 조건에서 이전 조건의 손실·복원 점수를 현재 값처럼 표시하지 않습니다."""
    return {'epoch':0, 'completed_epoch':0, 'batch':0, 'batches':0, 'done':0, 'total':0,
            'history':[], 'train_loss':None, 'train_hard_loss':None, 'train_accuracy':None,
            'val_loss':None, 'val_accuracy':None, 'val_auc':None, 'test_accuracy':None,
            'ok_accuracy':None, 'ng_accuracy':None, 'ok_accuracy_canonical':None, 'ng_accuracy_canonical':None,
            'canonical_accuracy':None, 'auc':None, 'best_epoch':0, 'best_val_loss':None,
            'stale_epochs':0, 'early_stopping':None, 'stop_reason':None,
            'learning_rate':None, 'last_gradient_norm':None, 'seen_per_class':None,
            'train_ok_accuracy':None, 'train_ng_accuracy':None, 'val_ok_accuracy':None, 'val_ng_accuracy':None,
            'reconstruction_photo':None, 'reconstruction_feature':None, 'new_privacy_scores':None,
            'privacy_photo':None, 'privacy_feature':None, 'reconstruction_exposure':None,
            'reconstruction_epoch':0, 'reconstruction_epochs':0,
            'reconstruction_batch':0, 'reconstruction_batches':0}


def completed_condition_progress(directory, checkpoints, row):
    """완료 캐시를 읽을 때도 표시값을 해당 조건의 검증된 파일에 연결합니다."""
    result = json.loads((Path(directory)/'classification.json').read_text(encoding='utf-8-sig'))
    history = json.loads((Path(checkpoints)/'history.json').read_text(encoding='utf-8-sig'))
    reconstruction = json.loads((Path(directory).parent/f'sigma_{row["sigma"]}_reconstruction.json').read_text(encoding='utf-8-sig'))
    exposures = reconstruction['exposures']
    extra_file=Path(directory)/'12차_새로운_프라이버시_수식.json'
    extra=json.loads(extra_file.read_text(encoding='utf-8'))['scores'] if extra_file.is_file() else None
    values = empty_condition_progress()
    values.update({key:value for key,value in history[-1].items() if key in values})
    values.update(epoch=row['epochs_ran'], completed_epoch=row['epochs_ran'], history=history,
                  best_epoch=row['best_epoch'], best_val_loss=result['best_validation_loss'],
                  val_loss=result['validation']['generated']['loss'], val_accuracy=row['val_accuracy'],
                  val_ok_accuracy=result['validation']['generated'].get('ok_accuracy'),
                  val_ng_accuracy=result['validation']['generated'].get('ng_accuracy'),
                  test_accuracy=row['test_accuracy'], canonical_accuracy=row.get('canonical_accuracy'), auc=row.get('auc'),
                  early_stopping=result.get('early_stopping'), stop_reason=row.get('stop_reason'),
                  reconstruction_photo=exposures['blurred_image'], reconstruction_feature=exposures['split_feature'],
                  privacy_photo=exposures['blurred_image']['privacy_score'],
                  privacy_feature=exposures['split_feature']['privacy_score'], new_privacy_scores=extra)
    return values


def _stop(root, state):
    if root is not None:
        check_stop_requested(root, state)


def evaluate(model, loader, device, *, root=None, state=None, stage='validation'):
    model.eval()
    labels, logits_all = [], []
    loss_sum, count, tick = 0., 0, time.monotonic()
    with torch.inference_mode():
        for batch, (images, target) in enumerate(loader, 1):
            _stop(root, state)
            images = images.to(device, non_blocking=True)
            target = target.to(device, non_blocking=True)
            with torch.autocast(device.type, enabled=False):
                logits = model.forward_from_blurred(images.float())
            loss = stable_binary_loss(logits, target, dtype=torch.float64, reduction='sum')
            if not torch.isfinite(loss) or not torch.isfinite(logits).all():
                raise FloatingPointError('평가에서 NaN/Inf가 발생했습니다.')
            count += len(target)
            loss_sum += float(loss.item())
            labels.extend(target.cpu().int().tolist())
            logits_all.extend(logits.double().cpu().tolist())
            if batch == 1 or batch == len(loader) or time.monotonic() - tick >= 1:
                _state(state, phase=stage, stage=stage, batch=batch, batches=len(loader),
                       message=f'{stage}: 실제 저장 PNG {count}/{len(loader.dataset)}장 평가')
                tick = time.monotonic()
    metrics = binary_metrics(labels, logits_all)
    metrics['loss'] = loss_sum / count
    metrics['forward_precision'] = 'fp32'
    metrics['loss_precision'] = 'fp64_hard_labels'
    if count != len(loader.dataset):
        raise AssertionError('평가 이미지 수가 고정 분할과 다릅니다.')
    return metrics, labels, logits_all


def _atomic_torch(path, value):
    # Unique staging filename, closed handle, Windows lock retry and recovery copy.
    return atomic_torch_save(path, value)


def _checkpoint_load(path, binding):
    value = torch.load(path, map_location='cpu', weights_only=True)
    assert_binding(value, binding)
    return value


def fit_classifier(model, train_loader, val_loader, config, directory, binding, device, *, root=None, state=None):
    """재개 단위는 완전히 저장된 에폭. early-stop 완료 플래그도 같은 커밋에 저장합니다."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    last_path, best_path = directory/'last.pt', directory/'best.pt'
    optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=config['weight_decay'])
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', factor=config['scheduler_factor'], patience=config['scheduler_patience'],
        threshold=config['min_delta'], threshold_mode='abs', min_lr=config['min_learning_rate'])
    scaler = torch.amp.GradScaler('cuda', enabled=False)  # BF16 does not require a gradient scaler.
    control = TrainingControl(patience=config['early_stopping_patience'], min_delta=config['min_delta'],
                              min_epochs=config['early_stopping_min_epochs'], enabled=config['early_stopping_enabled'])
    history, best_model, start, training_done = [], None, 1, False
    initial_digest = tensor_state_digest(model.state_dict())
    snapshots = classifier_snapshots(directory)
    candidates = [*snapshots, *([last_path] if last_path.is_file() else [])]
    if candidates:
        valid = []
        errors = []
        for candidate in candidates:
            try:
                saved = _checkpoint_load(candidate, binding)
                if saved['initial_model_sha256'] != initial_digest or saved['policy'] != training_policy(config):
                    raise ValueError('초기 가중치 또는 학습 정책이 기존 체크포인트와 다릅니다.')
                if (type(saved['epoch']) is not int or saved['epoch'] < 1 or
                    len(saved['history']) != saved['epoch'] or
                    any(row.get('epoch') != n for n,row in enumerate(saved['history'],1)) or
                    saved['early_stopping']['best_epoch'] > saved['epoch']):
                    raise ValueError('저장 에폭 및 이력이 맞지 않습니다.')
                valid.append((saved['epoch'], candidate != last_path, saved))
                if candidate != last_path and candidate == snapshots[0]:
                    # The newest immutable snapshot is authoritative; alias can be stale.
                    break
            except (OSError, ValueError, RuntimeError, KeyError, TypeError, EOFError) as exc:
                errors.append(f'{candidate.name}: {exc}')
        if not valid:
            raise ValueError('분류 체크포인트 재개 불가. 정상 저장 파일을 덮어쓰지 않습니다. ' + '; '.join(errors[:3]))
        _, _, saved = max(valid,key=lambda item:(item[0],item[1]))
        if errors:
            import warnings
            warnings.warn('분류 저장본 오류를 제외하고 정상 커밋을 사용합니다: '+'; '.join(errors[:3]),RuntimeWarning,stacklevel=2)
        model.load_state_dict(saved['model'], strict=True)
        optimizer.load_state_dict(saved['optimizer'])
        scheduler.load_state_dict(saved['scheduler'])
        scaler.load_state_dict(saved['scaler'])
        control.load_state_dict(saved['early_stopping'])
        history, best_model = saved['history'], saved['best_model']
        start, training_done = saved['epoch'] + 1, saved['training_done']
        restore_rng(saved['rng'])
        # The immutable last commit also stores the best model. On a stale,
        # locked best.pt alias, use a separate fully committed fallback file.
        expected_best = {**binding, 'model': best_model, 'epoch': control.best_epoch,
                         'validation_loss': control.best_loss, 'policy': training_policy(config)}
        try:
            old_best = _checkpoint_load(best_path, binding) if best_path.exists() else None
            repair_best = (old_best is None or old_best.get('epoch') != control.best_epoch or
                           old_best.get('policy') != training_policy(config) or
                           tensor_state_digest(old_best['model']) != tensor_state_digest(best_model))
            if repair_best:
                _atomic_torch(best_path, expected_best)
        except (CheckpointSaveError, PermissionError, OSError):
            best_path = directory/f'best_recovery_epoch_{control.best_epoch:04d}_{secrets.token_hex(6)}.pt'
            _atomic_torch(best_path, expected_best)
        atomic_json(directory/'history.json', history)
        del saved
    elif best_path.exists():
        raise ValueError('진행 중 학습의 last 없이 best만 남았습니다. 새 학습으로 덮어쓰지 않습니다.')
    if not training_done:
        for epoch in range(start, config['epochs'] + 1):
            _stop(root, state)
            model.train().requires_grad_(True)
            # Physical batch=2 with accumulation=4 is NOT equivalent to batch=8 for BN.
            # Freeze only BN running statistics, not its affine gamma/beta or gradients.
            if config.get('batch_norm_running_stats_frozen', False):
                for module in model.modules():
                    if isinstance(module, torch.nn.modules.batchnorm._BatchNorm):
                        module.eval()
            if hasattr(train_loader.sampler, 'set_epoch'):
                train_loader.sampler.set_epoch(epoch - 1)
            total_loss = hard_loss = 0.
            train_labels, train_logits = [], []
            seen = {0: 0, 1: 0}
            tick = begin = time.monotonic()
            _state(state, status='running', phase='training', stage='training', epoch=epoch,
                   completed_epoch=epoch-1, batch=0, batches=len(train_loader),
                   best_epoch=control.best_epoch, best_val_loss=None if control.best_epoch == 0 else control.best_loss,
                   message='고정된 학습 분할 PNG를 한 번씩 사용합니다. 재블러/재오버샘플링 없음.')
            accumulate = int(config.get('gradient_accumulation_steps', 1))
            optimizer.zero_grad(set_to_none=True)
            grad_norm = None
            for batch, (images, target) in enumerate(train_loader, 1):
                _stop(root, state)
                images, target = images.to(device, non_blocking=True), target.to(device, non_blocking=True)
                images = training_only_augmentation(images, float(config.get('train_flip_probability', 0.)))
                # Batch-size 2 with 4-step gradient accumulation: last group is weighted by its actual sample count.
                group_begin = ((batch-1)//accumulate)*accumulate
                group_end = min(group_begin+accumulate, len(train_loader))
                group_examples = min(len(train_loader.dataset), group_end*config['batch_size']) - group_begin*config['batch_size']
                weight = len(target)/group_examples
                with torch.autocast(device.type, dtype=torch.bfloat16, enabled=device.type == 'cuda'):
                    logits, boundary = training_forward(model, images)
                    loss = stable_binary_loss(logits, target, smoothing=config['label_smoothing'])
                if not torch.isfinite(loss):
                    raise FloatingPointError('학습 손실에 NaN/Inf가 발생했습니다.')
                backward_loss(loss * weight, scaler, boundary)
                if batch == group_end:
                    scaler.unscale_(optimizer)
                    grad_norm = nn.utils.clip_grad_norm_(model.parameters(), config.get('gradient_clip_norm', 1.), error_if_nonfinite=True)
                    scaler.step(optimizer)
                    scaler.update()
                    optimizer.zero_grad(set_to_none=True)
                total_loss += float(loss.item()) * len(target)
                hard_loss += float(stable_binary_loss(logits.detach(), target, dtype=torch.float64, reduction='sum').item())
                train_labels.extend(target.cpu().int().tolist())
                train_logits.extend(logits.detach().double().cpu().tolist())
                ng = int(target.sum().item())
                seen[1] += ng
                seen[0] += len(target) - ng
                if batch == 1 or batch == len(train_loader) or time.monotonic() - tick >= 1:
                    online = float(np.mean((np.asarray(train_logits) >= 0) == np.asarray(train_labels)))
                    _state(state, batch=batch, train_loss=total_loss/len(train_labels), train_accuracy=online,
                           seen_per_class={'OK': seen[0], 'NG': seen[1]},
                           train_ok_accuracy=(float(np.mean(np.asarray(train_logits)[np.asarray(train_labels)==0]<0)) if seen[0] else None),
                           train_ng_accuracy=(float(np.mean(np.asarray(train_logits)[np.asarray(train_labels)==1]>=0)) if seen[1] else None),
                           last_gradient_norm=float(grad_norm.item()) if grad_norm is not None else None,
                           learning_rate=optimizer.param_groups[0]['lr'],
                           message=f'epoch {epoch}/{config["epochs"]} · 실제 학습 PNG {len(train_labels)}/{len(train_loader.dataset)}장')
                    tick = time.monotonic()
            expected = {label:sum(row['label'] == label for row in train_loader.dataset.records) for label in [0,1]}
            if seen != expected or len(train_labels) != len(train_loader.dataset):
                raise AssertionError('한 에폭에서 실제 학습 분할의 모든 이미지를 정확히 한 번 처리하지 않았습니다.')
            validation, _, _ = evaluate(model, val_loader, device, root=root, state=state)
            train_metrics = binary_metrics(train_labels, train_logits)
            improved, early_stop = control.observe(validation['loss'], epoch)
            scheduler.step(validation['loss'])
            if improved:
                best_model = cpu_state(model)
            training_done = early_stop or epoch == config['epochs']
            if epoch == config['epochs'] and not early_stop:
                control.stop_reason = 'maximum_epochs_reached'
            row = {'epoch': epoch, 'train_loss': total_loss/len(train_labels),
                   'train_hard_loss': hard_loss/len(train_labels), 'train_accuracy': train_metrics['accuracy'],
                   'val_loss': validation['loss'], 'val_accuracy': validation['accuracy'], 'val_auc': validation['auc'],
                   'train_ok_accuracy':train_metrics['ok_accuracy'], 'train_ng_accuracy':train_metrics['ng_accuracy'],
                   'val_ok_accuracy':validation.get('ok_accuracy'), 'val_ng_accuracy':validation.get('ng_accuracy'),
                   'best_epoch': control.best_epoch, 'best_val_loss': control.best_loss, 'stale_epochs': control.stale_epochs,
                   'learning_rate': optimizer.param_groups[0]['lr'], 'seconds': time.monotonic()-begin,
                   'seen_per_class': {'OK': seen[0], 'NG': seen[1]},
                   'training_metric_mode': 'online_train_mode_dropout_on', 'stop_reason': control.stop_reason}
            history.append(row)
            committed = {**binding, 'model': cpu_state(model), 'best_model': best_model,
                         'optimizer': optimizer.state_dict(), 'scheduler': scheduler.state_dict(), 'scaler': scaler.state_dict(),
                         'rng': capture_rng(), 'early_stopping': control.state_dict(), 'history': history,
                         'epoch': epoch, 'training_done': training_done, 'initial_model_sha256': initial_digest,
                         'policy': training_policy(config)}
            # The immutable epoch commit is authoritative. A Windows lock on
            # last.pt must not cause the loss of a correctly committed epoch.
            commit_path = classifier_snapshot_path(directory, epoch)
            _atomic_torch(commit_path, committed)
            alias_updated = best_effort_alias(commit_path, last_path, timeout=2.)
            prune_classifier_snapshots(directory, keep=3)
            if improved or not best_path.exists():
                if improved and best_path.name.startswith('best_recovery_epoch_'):
                    best_path = directory/f'best_recovery_epoch_{control.best_epoch:04d}_{secrets.token_hex(6)}.pt'
                best_value = {**binding, 'model': best_model, 'epoch': control.best_epoch,
                              'validation_loss': control.best_loss, 'policy': training_policy(config)}
                try:
                    _atomic_torch(best_path, best_value)
                except CheckpointSaveError:
                    # Keep the last valid best alias unmodified and use a unique
                    # best file for evaluation; future resume can reconstruct it.
                    best_path = directory/f'best_recovery_epoch_{control.best_epoch:04d}_{secrets.token_hex(6)}.pt'
                    _atomic_torch(best_path, best_value)
            atomic_json(directory/'history.json', history)
            _state(state, **{k:v for k,v in row.items() if k != 'epoch'}, completed_epoch=epoch, epoch=epoch,
                   history=history, early_stopping=control.state_dict(),
                   message=('검증 손실 조기 종료 · 최적 모델 평가 준비' if early_stop else '에폭 및 체크포인트 저장 완료'))
            del committed
            _stop(root, state)
            if training_done:
                break
    if best_model is None or not history:
        raise ValueError('평가할 검증 최적 모델이 없습니다.')
    model.load_state_dict(best_model, strict=True)
    model.eval().requires_grad_(False)
    model.zero_grad(set_to_none=True)
    return {'history': history, 'epochs_ran': len(history), 'best_epoch': control.best_epoch,
            'best_validation_loss': control.best_loss, 'stop_reason': control.stop_reason,
            'best_path': best_path, 'last_path': last_path, 'initial_model_sha256': initial_digest,
            'model_state_sha256': tensor_state_digest(model.state_dict()), 'early_stopping': control.state_dict(),
            'policy': training_policy(config)}


def remove_finished_classifier_snapshots(directory):
    """Only called after verified condition completion; preserve best.pt and evidence."""
    from .checkpoint_io import classifier_snapshots
    for filename in classifier_snapshots(directory):
        try:
            filename.unlink()
        except OSError:
            # Do not invalidate a completed study because a reader holds a file.
            pass


def training_policy(config):
    keys = ['epochs', 'batch_size', 'gradient_accumulation_steps', 'train_flip_probability', 'seed', 'precision', 'early_stopping_enabled', 'early_stopping_min_epochs',
            'early_stopping_patience', 'min_delta', 'dropout', 'learning_rate', 'weight_decay',
            'scheduler_patience', 'scheduler_factor', 'min_learning_rate', 'label_smoothing', 'gradient_clip_norm']
    return {key:config.get(key) for key in keys} | {'input': 'actual_saved_png8', 'online_image_augmentation': 'horizontal_flip_train_only_0.25',
            'oversample_after_split': False, 'validation_and_test_smoothing': 0.0,
            'selection': 'minimum_validation_raw_hard_label_loss', 'split_boundary': config.get('split_boundary', 'conv1')}


def _subset_metrics(labels, logits, indices):
    return binary_metrics([labels[i] for i in indices], [logits[i] for i in indices]) if indices else None


def _result_bundle(metrics, labels, logits, records):
    canonical = [i for i,row in enumerate(records) if row['canonical']]
    groups, canonical_groups = set(), []
    for i in canonical:
        group = records[i]['source_group']
        if group not in groups:
            canonical_groups.append(i)
            groups.add(group)
    per_source = {}
    for source in sorted({row['source_class'] for row in records}):
        indices = [i for i,row in enumerate(records) if row['source_class'] == source]
        per_source[source] = _subset_metrics(labels, logits, indices)
    return {'generated': metrics, 'canonical_source': _subset_metrics(labels, logits, canonical),
            'canonical_group': _subset_metrics(labels, logits, canonical_groups), 'per_source_class': per_source,
            'unique_source_images': len({r['source_id'] for r in records}),
            'unique_source_groups': len({r['source_group'] for r in records}),
            'note': '생성 사진 수는 독립 원본 수가 아닙니다. canonical_source는 원본별 첫 생성본, canonical_group은 유사 그룹당 한 원본입니다.'}


def classify(model, loaders, splits, root, directory, binding, fit, *, state=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    before = tensor_state_digest(model.state_dict())
    previous_path = directory/'classification.json'
    if previous_path.exists():
        previous = json.loads(previous_path.read_text(encoding='utf-8'))
        assert_binding(previous, binding)
        if (previous.get('model_state_sha256') != before
                or previous.get('checkpoint_sha256') != file_sha256(fit['best_path'])
                or previous.get('best_epoch') != fit['best_epoch']
                or not previous.get('prediction_files')
                or not all(_artifact_valid(root, item) for item in previous['prediction_files'])):
            raise ValueError('이미 완료한 분류 평가의 모델/예측 파일이 변경됐습니다.')
        return previous, {'relative_path':previous_path.relative_to(root).as_posix(),
                          'sha256':file_sha256(previous_path)}
    results, artifacts = {}, []
    for name in ('validation', 'test'):
        _stop(root, state)
        metrics, labels, logits = evaluate(model, loaders[name], next(model.parameters()).device,
                                          root=root, state=state, stage=name)
        results[name] = _result_bundle(metrics, labels, logits, splits[name])
        path = directory / (name + '_predictions.csv')
        temporary = _unique_stage(path)
        with temporary.open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=['id','source_id','source_group','source_class','canonical',
                'label','predicted','ng_probability','logit','run_id','sigma','regime','data_manifest_sha256'])
            writer.writeheader()
            for row, label, logit in zip(splits[name], labels, logits):
                prob = 1/(1+math.exp(-logit)) if logit >= 0 else math.exp(logit)/(1+math.exp(logit))
                writer.writerow({**{k:row[k] for k in ['id','source_id','source_group','source_class','canonical']},
                                 'label':label,'predicted':int(logit>=0),'ng_probability':prob,'logit':logit,
                                 **{k:binding[k] for k in ['run_id','sigma','regime','data_manifest_sha256']}})
        replace_with_retry(temporary, path, timeout=8.0)
        artifacts.append({'relative_path':path.relative_to(root).as_posix(),'sha256':file_sha256(path)})
    # Auxiliary, fixed two-view TTA. Selection is finished; never use these test results for training.
    from .tta import evaluate_hflip2
    tta,_,_ = evaluate_hflip2(model,loaders['test'],splits['test'],next(model.parameters()).device)
    results['test_tta_hflip2'] = tta
    if before != tensor_state_digest(model.state_dict()) or any(p.grad is not None for p in model.parameters()):
        raise AssertionError('시험 평가가 모델 가중치 또는 기울기를 변경했습니다.')
    test = results['test']['generated']
    notes = []
    if test['accuracy'] >= .995:
        notes.append(f'매우 높은 시험 성능: {test["n_correct"]}/{test["n_images"]} 정답, '
                     f'정확도 {100*test["accuracy"]:.3f}%. 예측 CSV/원본 계보/배경 단서를 검토하세요. 정확도 임의 보정 없음.')
    last = fit['history'][-1]
    if last['train_accuracy'] - last['val_accuracy'] > .05:
        notes.append('온라인 학습 정확도와 검증 정확도 차이가 5%p를 넘습니다. 손실 추이와 선정 모델을 확인하세요.')
    result = {**binding, **results, 'epochs_ran':fit['epochs_ran'],'best_epoch':fit['best_epoch'],
              'stop_reason':fit['stop_reason'],'best_validation_loss':fit['best_validation_loss'],
              'checkpoint_sha256':file_sha256(fit['best_path']),'model_state_sha256':before,
              'selected_checkpoint':fit['best_path'].relative_to(root).as_posix(),
              'completed_at':now_kst(),'prediction_files':artifacts,'diagnostics':notes,
              'test_selection_used':False,'eval_optimizer_steps':0,
              'training_policy':fit['policy'], 'early_stopping':fit['early_stopping'], 'pipeline':PIPELINE_IDENTITY,
              'training_metrics_note':'학습 수치는 Dropout 활성 온라인 예측이며 학습 손실에는 label smoothing 0.02가 포함됩니다. 검증/시험은 eval 모드와 hard-label 손실입니다.'}
    path = directory/'classification.json'
    atomic_json(path, result)
    return result, {'relative_path':path.relative_to(root).as_posix(),'sha256':file_sha256(path)}


def _artifact_valid(root, artifact):
    return (isinstance(artifact, dict) and isinstance(artifact.get('relative_path'), str)
            and safe_path(root, artifact['relative_path']).is_file()
            and file_sha256(safe_path(root, artifact['relative_path'])) == artifact.get('sha256'))


def _find_artifacts(root, value):
    found = []
    if isinstance(value, dict):
        if 'relative_path' in value and 'sha256' in value:
            if not _artifact_valid(root, value):
                raise ValueError('완료 결과의 파일 지문이 다릅니다: ' + str(value.get('relative_path')))
            found.append(value)
        for child in value.values():
            found.extend(_find_artifacts(root, child))
    elif isinstance(value, (list, tuple)):
        for child in value:
            found.extend(_find_artifacts(root, child))
    return found


def run_training(config, root, state, device_name='cuda'):
    from .fixed_data import prepare_source, prepare_condition
    from .visualization import save_initial_preview, save_final_featuremaps
    from .reconstruction import run_reconstruction_suite
    from .reporting import generate_condition_reports, generate_summary_reports
    root = Path(root).resolve()
    validate_config(config)
    block_weight_downloads()
    if device_name == 'cuda' and (not torch.cuda.is_available() or not torch.cuda.is_bf16_supported()):
        raise RuntimeError('CUDA/BF16 실행 환경을 확인할 수 없습니다. CPU로 자동 대체하지 않습니다.')
    device = torch.device(device_name)
    run_id, metadata = prepare_run(root, config)
    weights = safe_path(root, config['initial_weights_path'])
    if file_sha256(weights) != config['initial_weights_sha256']:
        raise ValueError('복사한 초기 가중치가 설치 당시와 다릅니다.')
    rows = [{'sigma':sigma,'regime':regime,'status':'pending','epochs_ran':0}
            for sigma in config['sigmas'] for regime in config['regimes']]
    old_rows = state.data.get('conditions') or []
    # Display may reuse only same run's rows; actual completion is revalidated below.
    if state.data.get('run_id') == run_id:
        for old in old_rows:
            for row in rows:
                if row['sigma'] == old.get('sigma') and row['regime'] == old.get('regime'):
                    row.update(old)
    _state(state, **empty_condition_progress(), run_id=run_id, protocol=PROTOCOL, status='running',
           pid=os.getpid(), conditions=rows, sigma=None, regime=None, phase='preparing',
           max_epochs=config['epochs'], early_stopping_enabled=True, pipeline=PIPELINE_IDENTITY)
    stop = lambda: check_stop_requested(root, state)
    def progress(value):
        payload = dict(value)
        payload['status'] = 'running'
        state.update(**payload)
    source = prepare_source(config, root, progress=progress, stop_check=stop)
    _state(state, source_dataset=source.get('source_counts'), dataset_counts=source.get('counts'),
           dataset_split_counts=source.get('split_counts'), source_original_total=source.get('original_total'))
    initial_hash = None
    for si, sigma in enumerate(config['sigmas']):
        stop()
        materializing = empty_condition_progress()
        materializing['total'] = 2*config['samples_per_class']
        _state(state, **materializing, sigma=sigma, regime=config['regimes'][0], phase='materializing',
               condition_index=si*len(config['regimes'])+1, condition_count=len(rows))
        manifest = prepare_condition(config, root, sigma, progress=progress, stop_check=stop)
        if not manifest.get('ready') or manifest['total'] != 2 * config['samples_per_class']:
            raise ValueError('해당 블러 단계의 고정 1만장이 모두 준비되지 않았습니다.')
        for ri, regime in enumerate(config['regimes']):
            index = si*len(config['regimes'])+ri
            row = rows[index]
            binding = condition_binding(config, run_id, manifest, sigma, regime)
            directory = root/f'work/results/run_{run_id}/{regime}/sigma_{sigma}'
            checkpoints = root/f'work/checkpoints/run_{run_id}/{regime}/sigma_{sigma}'
            completion_path = directory/'completion.json'
            if completion_path.exists():
                completed = json.loads(completion_path.read_text(encoding='utf-8-sig'))
                assert_binding(completed, binding)
                if not completed.get('artifacts') or not all(_artifact_valid(root,a) for a in completed['artifacts']):
                    raise ValueError('완료 조건의 결과 파일이 변경되었거나 누락되었습니다.')
                row.update(completed['dashboard'])
                if not config.get('retain_completed_last_checkpoints', False):
                    try: safe_path(root, checkpoints/'last.pt').unlink(missing_ok=True)
                    except OSError: pass
                    remove_finished_classifier_snapshots(checkpoints)
                _state(state, **completed_condition_progress(directory, checkpoints, row),
                       sigma=sigma, regime=regime, condition_index=index+1, condition_count=len(rows),
                       phase='completed', conditions=rows,
                       completed_conditions=sum(r['status']=='completed' for r in rows),
                       message=f'σ={sigma} {regime}: 완료 파일과 기존 측정값 검증 완료')
                continue
            row['status'] = 'training'
            _state(state, **empty_condition_progress(), conditions=rows, sigma=sigma, regime=regime,
                   condition_index=index+1, condition_count=len(rows), phase='initializing')
            seed_everything(config['seed'], config.get('cpu_threads', 4))
            model = SplitResNet50(sigma=sigma, regime=regime, split_boundary=config['split_boundary'],
                                  pretrained=True, weights_path=weights,
                                  expected_weights_sha256=config['initial_weights_sha256']).to(device)
            digest = tensor_state_digest(model.state_dict())
            if initial_hash is None:
                initial_hash = digest
            elif digest != initial_hash:
                raise AssertionError('강도/학습 방식 간 초기 가중치가 다릅니다.')
            directory.mkdir(parents=True, exist_ok=True)
            atomic_json(directory/'initialization.json', {**binding,'initial_model_sha256':digest,
                         'seed':config['seed'],'new_optimizer':True,'same_saved_image_plan':manifest['plan_sha256']})
            splits = manifest['splits']
            loaders = {name:make_loader(records, config, device, training=name=='train') for name,records in splits.items()}
            try:
                save_initial_preview(model, splits['train'], root, run_id, sigma)
                fit = fit_classifier(model, loaders['train'], loaders['validation'], config, checkpoints, binding,
                                     device, root=root, state=state)
                row.update(epochs_ran=fit['epochs_ran'], best_epoch=fit['best_epoch'], stop_reason=fit['stop_reason'])
                _state(state, conditions=rows, phase='classification', completed_epoch=fit['epochs_ran'])
                result, classification_artifact = classify(model, loaders, splits, root, directory, binding, fit, state=state)
                # Validation-selected post-hoc threshold, temperature and lineage-group confidence intervals.
                # This reads saved logits only; it never retrains the model or changes the primary 0.5 test result.
                from tools.extra_evaluation import evaluate as extra_evaluation
                uncertainty_artifact = extra_evaluation(root, run_id, sigma, regime, n_boot=1000)
                # Root's privacy suite observes the same stored PNGs and targets their sigma0 counterparts.
                selection = {**binding, 'selected_checkpoint':fit['best_path'].relative_to(root).as_posix(),
                             'checkpoint_sha256':file_sha256(fit['best_path']), 'model_state_sha256':fit['model_state_sha256'],
                             'best_epoch':fit['best_epoch'],'epochs_ran':fit['epochs_ran'],'split_boundary':config['split_boundary'],
                             'pipeline':PIPELINE_IDENTITY}
                selection_path = directory.parent/f'sigma_{sigma}_selection.json'
                atomic_json(selection_path, selection)
                stop()
                row['status'] = 'reconstruction'
                _state(state, conditions=rows, phase='reconstruction', message='저장된 블러 사진/피처맵의 원본 복원 평가')
                reconstruction = run_reconstruction_suite(model, splits, config, root, run_id, selection, state=state)
                if reconstruction.get('complete') is not True:
                    raise ValueError('원본 복원 평가가 완료 상태가 아닙니다.')
                exposure_values = reconstruction.get('exposures', {})
                photo_value = exposure_values.get('blurred_image', {})
                feature_value = exposure_values.get('split_feature', {})
                _state(state, reconstruction_photo=photo_value, reconstruction_feature=feature_value,
                       privacy_photo=photo_value.get('privacy_score'), privacy_feature=feature_value.get('privacy_score'))
                from .multimetric import write_condition_metrics
                reference_ba = None
                if sigma != 0:
                    zero_path = root/f'work/results/run_{run_id}/{regime}/sigma_0/classification.json'
                    if zero_path.is_file():
                        zero_data = json.loads(zero_path.read_text(encoding='utf-8'))
                        reference = zero_data.get('test',{}).get('canonical_source') or zero_data.get('test',{}).get('generated',{})
                        reference_ba = reference.get('balanced_accuracy')
                else:
                    reference = result['test']['canonical_source'] or result['test']['generated']
                    reference_ba = reference.get('balanced_accuracy')
                new_scores, new_score_artifact = write_condition_metrics(root,run_id,sigma,regime,result,reconstruction,reference_ba)
                _state(state, new_privacy_scores=new_scores)
                evidence = save_final_featuremaps(model, splits['train'], root, run_id, sigma, selection)
                more_artifacts = [new_score_artifact] + _find_artifacts(root, reconstruction) + _find_artifacts(root, evidence)
                if not _find_artifacts(root, reconstruction) or not _find_artifacts(root, evidence):
                    raise ValueError('복원 평가 또는 대표 피처맵의 완료 파일 증거가 없습니다.')
                _state(state, phase='reporting', message='실제 결과의 표·곡선·조건별 보고서 저장')
                reports = generate_condition_reports(root, run_id, sigma, regime, stop_check=stop)
                report_artifacts = _find_artifacts(root, reports)
                if not report_artifacts:
                    raise ValueError('조건별 보고서 완료 파일이 없습니다.')
                artifacts = [classification_artifact, uncertainty_artifact, *result['prediction_files'],
                             {'relative_path':fit['best_path'].relative_to(root).as_posix(),'sha256':file_sha256(fit['best_path'])},
                             {'relative_path':(checkpoints/'history.json').relative_to(root).as_posix(),'sha256':file_sha256(checkpoints/'history.json')},
                             {'relative_path':selection_path.relative_to(root).as_posix(),'sha256':file_sha256(selection_path)},
                             {'relative_path':(directory/'initialization.json').relative_to(root).as_posix(),
                              'sha256':file_sha256(directory/'initialization.json')},
                             *more_artifacts, *report_artifacts]
                canonical = result['test']['canonical_source'] or {}
                row.update(status='completed', train_accuracy=fit['history'][-1]['train_accuracy'],
                           val_accuracy=result['validation']['generated']['accuracy'],
                           test_accuracy=result['test']['generated']['accuracy'],canonical_accuracy=canonical.get('accuracy'),
                           auc=result['test']['generated']['auc'],
                           ok_accuracy=result['test']['generated']['ok_accuracy'],
                           ng_accuracy=result['test']['generated']['ng_accuracy'],
                           ok_accuracy_canonical=canonical.get('ok_accuracy'),
                           ng_accuracy_canonical=canonical.get('ng_accuracy'),
                           result_path=classification_artifact['relative_path'])
                if isinstance(reconstruction, dict):
                    exposures = reconstruction.get('exposures', {})
                    row['privacy_photo'] = exposures.get('blurred_image', {}).get('privacy_score')
                    row['privacy_feature'] = exposures.get('split_feature', {}).get('privacy_score')
                    row['new_privacy_scores'] = new_scores
                complete = {**binding,'completed_at':now_kst(),'dashboard':dict(row),'artifacts':artifacts,
                            'classification_complete':True,'reconstruction_complete':True,'evidence_complete':True}
                atomic_json(completion_path, complete)
                if not all(_artifact_valid(root,a) for a in artifacts):
                    raise ValueError('완료 직후 아티팩트 검증에 실패했습니다.')
                if not config.get('retain_completed_last_checkpoints', False):
                    try: safe_path(root, fit['last_path']).unlink(missing_ok=True)
                    except OSError: pass
                    remove_finished_classifier_snapshots(checkpoints)
                generate_summary_reports(root, run_id, stop_check=stop)
                try:
                    from tools.export_stage12 import export as export_korean_results
                    export_korean_results(root)
                except Exception as export_error:
                    # Never discard completed scientific results due to optional Korean presentation.
                    if state is not None:
                        state.event('korean_export_warning',{'error':str(export_error)})
                _state(state, **completed_condition_progress(directory, checkpoints, row),
                       phase='completed', conditions=rows, completed_conditions=sum(r['status']=='completed' for r in rows),
                       message=f'σ={sigma} {regime}: 분류·복원·대표 이미지 완료')
                stop()
            finally:
                del model, loaders
                gc.collect()
                if device.type == 'cuda':
                    torch.cuda.empty_cache()
    generate_summary_reports(root, run_id, stop_check=stop)
    _state(state, status='completed', phase='completed', pid=None, conditions=rows,
           completed_conditions=len(rows), message='모든 강도의 실제 PNG 생성·독립 학습·분류·복원 평가 완료')
    return state.data


def smoke_check(config, root, *, use_gpu=False):
    """합성 PNG로 실제 경로를 확인합니다. 연구 데이터 학습/성적을 만들지 않습니다."""
    from tempfile import TemporaryDirectory
    from PIL import Image
    from .fixed_data import gaussian_blur_pixels
    from .input_pipeline import FixedPNGDataset
    from .model import audit_materialized_forward
    root = Path(root)
    device = torch.device('cuda' if use_gpu else 'cpu')
    if use_gpu and (not torch.cuda.is_available() or not torch.cuda.is_bf16_supported()):
        raise RuntimeError('CUDA/BF16 실행 환경이 없습니다.')
    # The CPU check never initializes CUDA or calls manual_seed_all.
    random.seed(config['seed'])
    np.random.seed(config['seed'])
    torch.manual_seed(config['seed'])
    torch.set_num_threads(config.get('cpu_threads', 4))
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
    block_weight_downloads()
    size, count = (512, 8) if use_gpu else (64, 2)
    runtime = root/'work/runtime'
    runtime.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='preflight_', dir=runtime) as folder:
        records = []
        raw = np.random.default_rng(config['seed']).integers(0, 256, (size, size), dtype=np.uint8)
        blurred = gaussian_blur_pixels(raw, 4)
        if np.array_equal(raw, blurred) or not np.array_equal(raw, gaussian_blur_pixels(raw, 0)):
            raise AssertionError('sigma0 또는 sigma4 실제 PNG 블러 검사 실패')
        for number in range(count):
            path = Path(folder)/f'{number}.png'
            pixels = blurred if number % 2 else raw
            Image.fromarray(pixels).save(path)
            records.append({'path':str(path),'label':number%2,'byte_sha256':file_sha256(path)})
        dataset = FixedPNGDataset(records, size)
        images = torch.stack([dataset[n][0] for n in range(count)]).to(device)
        target = torch.tensor([r['label'] for r in records], dtype=torch.float32, device=device)
        expected = torch.from_numpy(blurred).float().div(255.)
        if not torch.equal(images[1, 0].cpu(), expected):
            raise AssertionError('실제 PNG를 읽은 값이 저장 픽셀과 다릅니다.')
        model = SplitResNet50(sigma=4, regime='split_trainable', split_boundary='conv1', pretrained=True,
                              weights_path=safe_path(root, config['initial_weights_path']),
                              expected_weights_sha256=config['initial_weights_sha256']).to(device)
        model.eval()
        audit = audit_materialized_forward(model, images)
        model.train()
        optimizer = torch.optim.AdamW(model.parameters(), lr=config['learning_rate'], weight_decay=config['weight_decay'])
        before = model.front.conv1.weight.detach().clone()
        with torch.autocast(device.type, dtype=torch.bfloat16, enabled=use_gpu):
            logits, boundary = training_forward(model, images)
            loss = stable_binary_loss(logits, target, smoothing=config['label_smoothing'])
        scaler = torch.amp.GradScaler('cuda', enabled=False)
        backward_loss(loss, scaler, boundary)
        if model.front.conv1.weight.grad is None or not torch.isfinite(model.front.conv1.weight.grad).all():
            raise AssertionError('후단에서 Conv1으로 전달된 학습 기울기가 없습니다.')
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        optimizer.step()
        if torch.equal(before, model.front.conv1.weight):
            raise AssertionError('Conv1 앞단이 학습되지 않았습니다.')
        value = {'ok':True, 'protocol':PROTOCOL, 'experiment_instance_id':config['experiment_instance_id'],
                 'research_result':False, 'tested_at':now_kst(),
                 'torch':str(torch.__version__), 'device':str(device), 'image_size':size, 'batch_size':count,
                 'bf16_tested':use_gpu, 'cuda_tested':use_gpu,
                 'pipeline':audit, 'actual_png_readback':True, 'sigma0_identity':True,
                 'sigma4_changed_pixels':True, 'front_returned_gradient_and_update':True,
                 'synthetic_loss':float(loss.detach().item()), 'initial_weights_sha256':config['initial_weights_sha256']}
        del model, optimizer, images, target, boundary, loss, before, logits
        gc.collect()
        if use_gpu:
            torch.cuda.empty_cache()
        return value
