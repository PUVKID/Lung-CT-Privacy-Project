"""Original-image reconstruction from the ACTUAL saved PNG or its Conv1 packet.

No closed-gallery lookup. Decoder fits train only; attack selection uses validation;
test is evaluated after selection. The source PNG quantization is part of protocol.
"""
from collections import OrderedDict, defaultdict
from contextlib import contextmanager
import csv
import hashlib
import json
import math
import os
import random
import secrets
from pathlib import Path
import time
import numpy as np
from PIL import Image
import torch
from torch import nn
from torch.nn import functional as F
from .model import _dct, _idct
from .state import atomic_json, check_stop_requested, now_kst
from .identity import file_sha256, safe_path, json_digest
from .checkpoint_io import (atomic_torch_save, replace_with_retry, best_effort_alias, committed_snapshot_path,
                            committed_snapshots, prune_committed_snapshots, _unique_stage)

EXPOSURES = ("blurred_image", "split_feature")
DEFAULT_BUDGET = {
    "decoder_epochs": 30, "decoder_min_epochs": 10, "decoder_patience": 8,
    "batch_size": 4, "learning_rate": .001, "weight_decay": .00001,
    "seed": 20261121, "conv_inverse_iterations": 96,
    "conv_inverse_ridge": .000001, "conv_inverse_tolerance": .000001,
    "deblur_alphas": [1e-12, 1e-9, 1e-6, .001, .1, 1.],
}

def gaussian_transfer(height, width, sigma, device, dtype=torch.float32):
    yy = torch.arange(height, device=device, dtype=dtype) * (math.pi / height)
    xx = torch.arange(width, device=device, dtype=dtype) * (math.pi / width)
    return torch.exp(-0.5 * float(sigma) ** 2 * (yy[:, None].square() + xx[None, :].square()))


def dct_deblur(observed_gray, prior_gray, sigma, alpha):
    """알려진 DCT 반사 경계 가우스 관측의 원본 ridge 추정.

    min_x ||B x - y||² + alpha ||x - train_mean||² 의 닫힌 형식 해.
    실제 시험 원본을 인자로 받지 않습니다. 출력만 [0,1] 범위로 제한합니다.
    """
    if not math.isfinite(float(alpha)) or alpha <= 0:
        raise ValueError("복원 정규화 계수는 유한한 양수여야 합니다.")
    with torch.no_grad(), torch.autocast(device_type=observed_gray.device.type, enabled=False):
        y = observed_gray.float()
        prior = prior_gray.float().expand(len(y), -1, -1, -1)
        h = gaussian_transfer(*y.shape[-2:], sigma, y.device)
        yd = _dct(_dct(y).transpose(-1, -2)).transpose(-1, -2)
        pd = _dct(_dct(prior).transpose(-1, -2)).transpose(-1, -2)
        recovered = pd + h * (yd - h * pd) / (h.square() + float(alpha))
        result = _idct(_idct(recovered).transpose(-1, -2)).transpose(-1, -2)
        return result.clamp(0, 1)


def invert_conv1(model, observed, blurred_prior, iterations=96, ridge=1e-6, tolerance=1e-6, stop_check=None):
    """선택 경계가 순수 Conv1인 경우에만 적용하는 선형 역연산.

    min_b mean((Conv1(normalize(b))-z)^2) + ridge*mean((b-prior)^2).
    RGB 정규화의 affine offset과 실제 zero padding을 모두 포함합니다.
    BN/ReLU/MaxPool/layer1 뒤의 특징에는 이 공액 기울기 공격을 적용하지 않습니다.
    """
    if model.split_boundary != "conv1" or model.edge.groups != 1 or model.edge.bias is not None:
        raise ValueError("선형 CG 공격은 bias 없는 순수 Conv1 경계에서만 유효합니다.")
    if iterations < 1 or ridge <= 0 or tolerance <= 0:
        raise ValueError("Conv1 역연산의 고정 예산이 유효하지 않습니다.")
    with torch.no_grad(), torch.autocast(device_type=observed.device.type, enabled=False):
        observed = observed.float()
        n, _, oh, ow = observed.shape
        height, width = blurred_prior.shape[-2:]
        weight = model.edge.weight.detach().float()
        stride, padding, dilation = model.edge.stride, model.edge.padding, model.edge.dilation
        standard, mean = model.rgb_std.detach().float(), model.rgb_mean.detach().float()
        zero = torch.zeros((1, 3, height, width), device=observed.device, dtype=torch.float32)
        offset = F.conv2d((zero-mean)/standard, weight, None, stride, padding, dilation)
        rhs_observation = observed-offset
        output_padding = (height-((oh-1)*stride[0]-2*padding[0]+dilation[0]*(weight.shape[-2]-1)+1),
                          width-((ow-1)*stride[1]-2*padding[1]+dilation[1]*(weight.shape[-1]-1)+1))
        if any(not 0 <= item < step for item, step in zip(output_padding, stride)):
            raise ValueError("Conv1 전치 연산의 형태가 실제 입력과 다릅니다.")
        def operator(gray):
            return F.conv2d(gray.expand(-1, 3, -1, -1)/standard, weight, None, stride, padding, dilation)
        def adjoint(packet):
            rgb = F.conv_transpose2d(packet, weight, None, stride, padding, output_padding, 1, dilation)
            return (rgb/standard).sum(dim=1, keepdim=True)
        regularizer = float(ridge) * (observed[0].numel()/(height*width))
        prior = blurred_prior.float().expand(n, -1, -1, -1)
        rhs = adjoint(rhs_observation) + regularizer*prior
        def normal(gray): return adjoint(operator(gray)) + regularizer*gray
        estimate = prior.clone()
        residual = rhs-normal(estimate)
        direction = residual.clone()
        rr = residual.square().flatten(1).sum(dim=1, dtype=torch.float64)
        initial = rr.clone()
        active = initial > 0
        completed = torch.zeros(n, dtype=torch.int64, device=observed.device)
        tiny = torch.finfo(torch.float64).tiny
        for step in range(iterations):
            if stop_check is not None: stop_check()
            if not bool(active.any()): break
            ap = normal(direction)
            denominator = (direction.double()*ap.double()).flatten(1).sum(dim=1)
            if bool((active & ((denominator <= 0) | ~torch.isfinite(denominator))).any()):
                raise FloatingPointError("Conv1 CG 역연산에 비양수/비유한 분모가 발생했습니다.")
            scale = torch.where(active, rr/denominator.clamp_min(tiny), 0).float().view(-1, 1, 1, 1)
            estimate = estimate + scale*direction
            residual = residual - scale*ap
            next_rr = residual.square().flatten(1).sum(dim=1, dtype=torch.float64)
            completed[active] = step+1
            next_active = active & (next_rr > initial*float(tolerance)**2)
            ratio = torch.where(next_active, next_rr/rr.clamp_min(tiny), 0).float().view(-1, 1, 1, 1)
            direction = (residual+ratio*direction) * next_active.float().view(-1, 1, 1, 1)
            rr, active = next_rr, next_active
        if not torch.isfinite(estimate).all():
            raise FloatingPointError("Conv1 CG 역연산에 비유한 영상이 발생했습니다.")
        result = estimate.clamp(0, 1)
        fit = (operator(result)+offset-observed).double().square().flatten(1).mean(1).cpu().tolist()
        return result, {"iterations": completed.cpu().tolist(),
                        "normal_relative_residual": torch.sqrt(rr/initial.clamp_min(tiny)).cpu().tolist(),
                        "observed_feature_mse": fit, "converged": (~active).cpu().tolist(), "ridge": ridge,
                        "objective": "feature_mean_squared_error + ridge * prior_pixel_mean_squared_error",
                        "uses_test_original": False, "valid_only_at_boundary": "conv1"}


def _ssim_values(target, reconstructed, window=11, sigma=1.5):
    size = min(int(window), int(target.shape[-2]), int(target.shape[-1]))
    size = size if size % 2 else size - 1
    if size < 3:
        raise ValueError("국소 SSIM에는 3×3 이상 영상이 필요합니다.")
    axis = torch.arange(size, device=target.device, dtype=torch.float32) - size // 2
    kernel = torch.exp(-axis.square() / (2 * float(sigma)**2))
    kernel = kernel / kernel.sum()
    kernel = (kernel[:, None] * kernel[None, :])[None, None]
    inputs = torch.cat((target, reconstructed, target.square(), reconstructed.square(), target*reconstructed), dim=0)
    means = F.conv2d(inputs, kernel)
    ux, uy, exx, eyy, exy = means.chunk(5)
    vx, vy = (exx - ux.square()).clamp_min(0), (eyy - uy.square()).clamp_min(0)
    covariance = exy - ux*uy
    c1, c2 = 0.01**2, 0.03**2
    value = ((2*ux*uy+c1) * (2*covariance+c2)) / ((ux.square()+uy.square()+c1) * (vx+vy+c2))
    return value.flatten(1).mean(1).clamp(-1, 1)


def image_metric_rows(target, reconstructed, include_center=True):
    if target.shape != reconstructed.shape or target.ndim != 4 or target.shape[1] != 1:
        raise ValueError("원본과 복원 영상은 같은 N×1×H×W 형태여야 합니다.")
    if not torch.isfinite(target).all() or not torch.isfinite(reconstructed).all():
        raise ValueError("복원 수치에 NaN/Inf가 있습니다.")
    if bool(((target < 0) | (target > 1) | (reconstructed < 0) | (reconstructed > 1)).any()):
        raise ValueError("복원 평가는 [0,1] 데이터 범위를 고정합니다.")
    with torch.no_grad():
        delta = (target.double() - reconstructed.double()).flatten(1)
        mse = delta.square().mean(1).cpu().tolist()
        mae = delta.abs().mean(1).cpu().tolist()
        left, right = target.double().flatten(1), reconstructed.double().flatten(1)
        left, right = left-left.mean(1, keepdim=True), right-right.mean(1, keepdim=True)
        denominator = torch.sqrt(left.square().sum(1) * right.square().sum(1))
        correlations = ((left*right).sum(1) / denominator.clamp_min(torch.finfo(torch.float64).tiny)).clamp(-1, 1).cpu().tolist()
        valid_pcc = (denominator > 0).cpu().tolist()
        ssim = _ssim_values(target.float(), reconstructed.float()).cpu().tolist()
    rows = [{"mse": float(m), "rmse": float(math.sqrt(m)), "mae": float(a),
             "psnr_db": None if m == 0 else float(-10*math.log10(m)), "psnr_is_infinite": m == 0,
             "ssim": float(s), "pcc": float(p) if valid else None,
             "ssim_ge_080": bool(s >= .8), "ssim_ge_090": bool(s >= .9)}
            for m, a, s, p, valid in zip(mse, mae, ssim, correlations, valid_pcc)]
    if include_center:
        height, width = target.shape[-2:]
        top, left = height // 4, width // 4
        bottom, right = top + height // 2, left + width // 2
        center = image_metric_rows(target[..., top:bottom, left:right], reconstructed[..., top:bottom, left:right], include_center=False)
        for row, crop in zip(rows, center):
            row.update({"center50_"+key: value for key, value in crop.items()})
    return rows


def aggregate_metrics(rows, include_center=True):
    if not rows:
        raise ValueError("복원 평가 영상이 0개입니다.")
    mean_mse = float(np.mean([row["mse"] for row in rows], dtype=np.float64))
    pcc = [row["pcc"] for row in rows if row["pcc"] is not None]
    result = {"n_images": len(rows), "mse": mean_mse, "rmse": math.sqrt(mean_mse),
              "mae": float(np.mean([row["mae"] for row in rows], dtype=np.float64)),
              "psnr_db": None if mean_mse == 0 else -10*math.log10(mean_mse),
              "psnr_is_infinite": mean_mse == 0,
              "ssim": float(np.mean([row["ssim"] for row in rows], dtype=np.float64)),
              "pcc": float(np.mean(pcc)) if pcc else None, "pcc_valid_images": len(pcc),
              "ssim_ge_080_rate": sum(row["ssim_ge_080"] for row in rows)/len(rows),
              "ssim_ge_090_rate": sum(row["ssim_ge_090"] for row in rows)/len(rows),
              "perfect_pixel_images": sum(row["mse"] == 0 for row in rows),
              "psnr_aggregation": "-10*log10(mean_image_mse), data_range=1",
              "ssim_definition": "11x11 Gaussian sigma=1.5, population covariance, valid window, data_range=1",
              "thresholds_note": "SSIM 0.8/0.9는 사전 고정한 실험상 기준이며 임상/신원 복원 성공을 보장하지 않음"}
    if include_center:
        crops = [{key[9:]: value for key, value in row.items() if key.startswith("center50_")} for row in rows]
        result["center50"] = {**aggregate_metrics(crops, include_center=False),
                              "region": "fixed central 50% width and height; not a lung segmentation"}
    return result


class ReconstructionDecoder(nn.Module):
    """관측 채널/공간 크기만 맞춘 고정 소형 U-Net. 분류기는 갱신하지 않습니다."""
    def __init__(self, exposure, input_channels=64, spatial_scale=2):
        super().__init__()
        self.input_channels = int(input_channels)
        self.spatial_scale = int(spatial_scale)
        if exposure == "split_feature":
            if self.input_channels not in (64, 256) or self.spatial_scale not in (2, 4):
                raise ValueError("선택한 분할 피처맵 채널/공간 배율이 지원 범위와 다릅니다.")
            layers = [nn.Conv2d(self.input_channels, 8, 1), nn.ReLU()]
            for _ in range(int(math.log2(self.spatial_scale))):
                layers.extend([nn.ConvTranspose2d(8, 8, 4, 2, 1), nn.ReLU()])
            self.front = nn.Sequential(*layers)
        elif exposure == "blurred_image":
            if self.input_channels != 3 or self.spatial_scale != 1:
                raise ValueError("블러 사진 관측의 형태가 N×3×H×W와 다릅니다.")
            self.front = nn.Sequential(nn.Conv2d(3, 8, 3, padding=1), nn.ReLU())
        else:
            raise ValueError("알 수 없는 복원 노출 지점입니다.")
        self.down1 = nn.Sequential(nn.Conv2d(8, 16, 3, stride=2, padding=1), nn.ReLU(), nn.Conv2d(16, 16, 3, padding=1), nn.ReLU())
        self.down2 = nn.Sequential(nn.Conv2d(16, 32, 3, stride=2, padding=1), nn.ReLU(), nn.Conv2d(32, 32, 3, padding=1), nn.ReLU())
        self.up1 = nn.Sequential(nn.Conv2d(48, 16, 3, padding=1), nn.ReLU())
        self.output = nn.Sequential(nn.Conv2d(24, 8, 3, padding=1), nn.ReLU(), nn.Conv2d(8, 1, 1), nn.Sigmoid())

    def forward(self, observed):
        first = self.front(observed)
        second = self.down1(first)
        third = self.down2(second)
        decoded = self.up1(torch.cat((F.interpolate(third, size=second.shape[-2:], mode="nearest"), second), dim=1))
        return self.output(torch.cat((F.interpolate(decoded, size=first.shape[-2:], mode="nearest"), first), dim=1))


def tensor_digest(state):
    digest = hashlib.sha256()
    for name, tensor in sorted(state.items()):
        item = tensor.detach().cpu().contiguous()
        digest.update(json.dumps([name, str(item.dtype), list(item.shape)], ensure_ascii=False).encode())
        digest.update(item.reshape(-1).view(torch.uint8).numpy().tobytes())
    return digest.hexdigest()


def artifact(root, path):
    path = safe_path(root, path)
    return {"relative_path": path.relative_to(Path(root)).as_posix(), "sha256": file_sha256(path)}


def verify_artifact(root, item):
    path = safe_path(root, item["relative_path"])
    if not path.is_file() or file_sha256(path) != item["sha256"]:
        raise ValueError("복원 증거 파일이 없거나 변경됐습니다: " + str(path))
    return path


def atomic_torch(path, value):
    """Never write a shared fixed-name .tmp checkpoint on Windows."""
    return atomic_torch_save(path, value)


def _resume_decoder(directory, last_path, binding, root, device):
    """Prefer the newest fully committed immutable epoch, even if legacy alias is locked/stale."""
    snapshots = committed_snapshots(directory)
    candidates = [*snapshots]
    if last_path.is_file():
        candidates.append(last_path)
    if not candidates:
        return None
    failures = []
    valid = []
    for candidate in candidates:
        try:
            saved = torch.load(candidate, map_location=device, weights_only=True)
            if saved.get("binding") != binding:
                raise ValueError("실행/데이터/공격 예산 식별자 불일치")
            epoch = saved["epoch"]
            if (type(epoch) is not int or epoch < 1 or
                len(saved["history"]) != epoch or
                any(row.get("epoch") != i for i, row in enumerate(saved["history"], 1))):
                raise ValueError("완료 에폭 및 학습 이력이 일치하지 않음")
            best = safe_path(root, saved["best_path"])
            if not best.is_file() or file_sha256(best) != saved["best_sha256"]:
                raise ValueError("저장된 최적 복원 모델의 SHA-256 불일치")
            # Prefer immutable commit over alias at equal epoch.
            valid.append((epoch, candidate != last_path, saved, candidate))
            if candidate != last_path and candidate == snapshots[0]:
                # The first snapshot is the newest; legacy alias cannot be newer
                # except when resuming a pre-upgrade run, which has no snapshots.
                break
        except (OSError, ValueError, RuntimeError, KeyError, TypeError, EOFError) as exc:
            failures.append(f"{candidate.name}: {exc}")
    if not valid:
        raise ValueError("복원 체크포인트를 복구할 수 없습니다. 원본 파일은 보존했습니다. " + "; ".join(failures[:3]))
    _, _, saved, selected = max(valid, key=lambda item: (item[0], item[1]))
    if failures:
        import warnings
        warnings.warn("손상/불일치 복원 저장 파일을 제외하고 정상 스냅샷을 사용했습니다: " +
                      "; ".join(failures[:3]), RuntimeWarning, stacklevel=2)
    return saved


@contextmanager
def preserve_classifier(model):
    """Attacks must not change classifier weights, BN buffers, modes, or RNG."""
    modes = [(module, module.training) for module in model.modules()]
    requires = [(parameter, parameter.requires_grad) for parameter in model.parameters()]
    python_rng, numpy_rng = random.getstate(), np.random.get_state()
    cpu_rng = torch.get_rng_state()
    cuda_rng = torch.cuda.get_rng_state_all() if torch.cuda.is_initialized() else None
    before = tensor_digest(model.state_dict())
    try:
        model.eval().requires_grad_(False)
        yield before
    finally:
        for parameter, flag in requires:
            parameter.requires_grad_(flag)
        for module, flag in modes:
            module.training = flag
        random.setstate(python_rng)
        np.random.set_state(numpy_rng)
        torch.set_rng_state(cpu_rng)
        if cuda_rng is not None:
            torch.cuda.set_rng_state_all(cuda_rng)
        if tensor_digest(model.state_dict()) != before:
            raise ValueError("복원 평가가 분류 모델의 가중치/BN 상태를 변경했습니다.")


class PairedPNGs:
    """Canonical source images only; exact saved observation, exact sigma0 target."""
    def __init__(self, root, rows, image_size, verify=True):
        self.root, self.records, self.size = Path(root), list(rows), int(image_size)
        self.cache = OrderedDict()
        if not self.records:
            raise ValueError("복원 평가에 필요한 원본 대표 분할이 비어 있습니다.")
        for row in self.records:
            if not row.get("canonical"):
                raise ValueError("복원 평가는 원본당 한 개의 증강 없는 표본을 사용합니다.")
            for key, hash_key in (("path", "byte_sha256"), ("unblurred_path", "unblurred_sha256")):
                path = safe_path(self.root, row[key])
                if not path.is_file() or (verify and file_sha256(path) != row[hash_key]):
                    raise ValueError("실제 입력/원본 목표 PNG가 기록과 다릅니다: " + str(path))

    def __len__(self):
        return len(self.records)

    def gray(self, path):
        path = str(path)
        if path not in self.cache:
            with Image.open(path) as image:
                if image.size != (self.size, self.size) or image.mode != "L":
                    raise ValueError("저장된 8비트 흑백 PNG 형태가 다릅니다: " + path)
                value = np.asarray(image, dtype=np.uint8).copy()
            self.cache[path] = value
            if len(self.cache) > 128:
                self.cache.popitem(last=False)
        self.cache.move_to_end(path)
        return torch.from_numpy(self.cache[path].copy()).float().div_(255).unsqueeze(0)

    def batch(self, indexes, device):
        observations = torch.stack([self.gray(self.records[i]["path"]) for i in indexes])
        targets = torch.stack([self.gray(self.records[i]["unblurred_path"]) for i in indexes])
        return observations.expand(-1, 3, -1, -1).to(device), targets.to(device)


def batches(dataset, batch_size, device, order=None):
    indexes = list(range(len(dataset))) if order is None else list(order)
    for offset in range(0, len(indexes), batch_size):
        selected = indexes[offset:offset+batch_size]
        yield selected, *dataset.batch(selected, device)


def observe(model, inputs, exposure):
    if exposure == "blurred_image":
        return inputs.float()
    with torch.no_grad(), torch.autocast(device_type=inputs.device.type, enabled=False):
        # THE STORED IMAGE IS ALREADY BLURRED. Calling model.transmitted_features
        # here would blur twice and is deliberately forbidden by the tests.
        packet = model.transmitted_features_from_blurred(inputs)
    if packet.dtype != torch.float32:
        raise ValueError("전송 피처맵은 FP32여야 합니다.")
    return packet.detach()


def status(state, **values):
    if state is not None:
        state.update(phase="reconstruction", **values)


def mean_prior(dataset, batch_size, device, stop):
    total = torch.zeros((1, 1, dataset.size, dataset.size), device=device, dtype=torch.float64)
    for _, _, targets in batches(dataset, batch_size, device):
        stop()
        total += targets.double().sum(dim=0, keepdim=True)
    return (total / len(dataset)).float()


def _decoder_loss(decoder, model, dataset, exposure, batch_size, device, stop):
    total, count = 0., 0
    decoder.eval()
    with torch.no_grad():
        for _, inputs, target in batches(dataset, batch_size, device):
            stop()
            reconstructed = decoder(observe(model, inputs, exposure))
            loss = F.mse_loss(reconstructed, target)
            if not torch.isfinite(loss):
                raise FloatingPointError("복원 검증 손실에 NaN/Inf가 있습니다.")
            total += float(loss) * len(inputs)
            count += len(inputs)
    return total / count


def fit_decoder(model, training, validation, exposure, budget, root, directory, binding, state=None):
    device = next(model.parameters()).device
    stop = lambda: check_stop_requested(root, state)
    torch.manual_seed(int(budget["seed"]))
    inputs, _ = training.batch([0], device)
    packet = observe(model, inputs, exposure)
    decoder = ReconstructionDecoder(exposure, packet.shape[1], inputs.shape[-1] // packet.shape[-1]).to(device)
    del inputs, packet
    optimizer = torch.optim.AdamW(decoder.parameters(), lr=budget["learning_rate"], weight_decay=budget["weight_decay"])
    last_path, best_path = directory / "decoder_last.pt", None
    history_path = directory / "decoder_history.json"
    history, best, bad, completed, stopped = [], math.inf, 0, 0, False
    saved = _resume_decoder(directory, last_path, binding, root, device)
    if saved is not None:
        decoder.load_state_dict(saved["decoder"])
        optimizer.load_state_dict(saved["optimizer"])
        history, best, bad = saved["history"], saved["best_loss"], saved["bad_epochs"]
        completed, stopped = saved["epoch"], saved["stopped"]
        best_path = safe_path(root, saved["best_path"])
        if not best_path.is_file() or file_sha256(best_path) != saved["best_sha256"]:
            raise ValueError("복원 최적 체크포인트가 재개 기록과 다릅니다.")
        torch.set_rng_state(saved["rng"].cpu())
        if device.type == "cuda" and saved.get("cuda_rng") is not None:
            torch.cuda.set_rng_state_all([item.cpu() for item in saved["cuda_rng"]])
    for epoch in range(completed+1, int(budget["decoder_epochs"])+1):
        if stopped:
            break
        stop()
        decoder.train()
        total, count = 0., 0
        order = np.random.default_rng(int(budget["seed"])+epoch).permutation(len(training))
        for batch, (_, inputs, target) in enumerate(batches(training, budget["batch_size"], device, order), 1):
            stop()
            optimizer.zero_grad(set_to_none=True)
            reconstructed = decoder(observe(model, inputs, exposure))
            loss = F.mse_loss(reconstructed, target)
            if not torch.isfinite(loss):
                raise FloatingPointError("복원 학습 손실에 NaN/Inf가 있습니다.")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(decoder.parameters(), 1., error_if_nonfinite=True)
            optimizer.step()
            total += float(loss.detach()) * len(inputs)
            count += len(inputs)
            if batch == 1 or batch % 10 == 0:
                status(state, reconstruction_exposure=exposure, reconstruction_epoch=epoch,
                       reconstruction_epochs=budget["decoder_epochs"], reconstruction_batch=batch,
                       reconstruction_batches=math.ceil(len(training)/budget["batch_size"]),
                       reconstruction_attack="learned_decoder_train",
                       message="원본 복원 공격기 학습 · 분류 모델 가중치는 고정")
        status(state, reconstruction_attack="learned_decoder_validation")
        validation_loss = _decoder_loss(decoder, model, validation, exposure, budget["batch_size"], device, stop)
        if validation_loss < best:
            best, bad = validation_loss, 0
            # A new best never overwrites the best referenced by the last
            # committed epoch. An interrupted commit can safely replay.
            # Immutable: retrying the same epoch never has to replace a locked best file.
            best_path = directory / f"decoder_best_epoch_{epoch:03d}_{os.getpid()}_{secrets.token_hex(4)}.pt"
            atomic_torch(best_path, {"binding": binding, "epoch": epoch, "loss": best,
                                    "decoder": decoder.state_dict()})
        else:
            bad += 1
        stopped = epoch >= budget["decoder_min_epochs"] and bad >= budget["decoder_patience"]
        history.append({"epoch": epoch, "train_mse": total/count, "validation_mse": validation_loss,
                        "best_validation_mse": best, "bad_epochs": bad})
        committed = {"binding": binding, "epoch": epoch, "decoder": decoder.state_dict(),
                     "optimizer": optimizer.state_dict(), "history": history, "best_loss": best,
                     "bad_epochs": bad, "stopped": stopped, "best_sha256": file_sha256(best_path),
                     "best_path": best_path.relative_to(Path(root)).as_posix(),
                     "rng": torch.get_rng_state(), "cuda_rng": torch.cuda.get_rng_state_all() if device.type == "cuda" else None}
        # Authoritative checkpoint is immutable. Antivirus/file viewers can
        # lock decoder_last.pt forever without aborting the reconstruction epoch.
        committed_path = committed_snapshot_path(directory, epoch)
        atomic_torch(committed_path, committed)
        alias_updated = best_effort_alias(committed_path, last_path, timeout=3.)
        prune_committed_snapshots(directory, keep=3)
        status(state, reconstruction_checkpoint=committed_path.name,
               reconstruction_checkpoint_alias_updated=alias_updated)
        atomic_json(history_path, {"binding": binding, "history": history})
    if best_path is None or not best_path.is_file():
        raise ValueError("복원 공격기 최적 모델이 없습니다.")
    saved = torch.load(best_path, map_location=device, weights_only=True)
    if saved.get("binding") != binding:
        raise ValueError("복원 공격기 최적 모델 식별자가 다릅니다.")
    decoder.load_state_dict(saved["decoder"])
    decoder.eval()
    # History may be interrupted between the committed checkpoint and its JSON.
    atomic_json(history_path, {"binding": binding, "history": history})
    return decoder, {"best_epoch": saved["epoch"], "epochs_ran": len(history), "early_stopped": stopped,
                     "best_validation_mse": saved["loss"], "artifacts": [artifact(root, best_path), artifact(root, history_path)]}


def _gray_for_whitebox(model, observation, exposure, prior, budget, stop):
    if exposure == "blurred_image":
        return observation[:, :1], None
    with torch.no_grad():
        prior_blurred = dct_deblur(prior, prior, 0, 1.) if model.sigma == 0 else None
        if prior_blurred is None:
            transfer = gaussian_transfer(*prior.shape[-2:], model.sigma, prior.device)
            transformed = _dct(_dct(prior).transpose(-1, -2)).transpose(-1, -2) * transfer
            prior_blurred = _idct(_idct(transformed).transpose(-1, -2)).transpose(-1, -2).clamp(0, 1)
    return invert_conv1(model, observation, prior_blurred, iterations=budget["conv_inverse_iterations"],
                        ridge=budget["conv_inverse_ridge"], tolerance=budget["conv_inverse_tolerance"], stop_check=stop)


def tune_alpha(model, dataset, exposure, prior, budget, root, state):
    device = next(model.parameters()).device
    stop = lambda: check_stop_requested(root, state)
    totals = {float(alpha): 0. for alpha in budget["deblur_alphas"]}
    n = 0
    with torch.no_grad():
        for batch, (_, inputs, target) in enumerate(batches(dataset, budget["batch_size"], device), 1):
            stop()
            gray, _ = _gray_for_whitebox(model, observe(model, inputs, exposure), exposure, prior, budget, stop)
            for alpha in totals:
                recon = dct_deblur(gray, prior, model.sigma, alpha)
                totals[alpha] += float((recon.double()-target.double()).square().flatten(1).mean(1).sum())
            n += len(inputs)
            status(state, reconstruction_exposure=exposure, reconstruction_batch=batch,
                   reconstruction_batches=math.ceil(len(dataset)/budget["batch_size"]),
                   reconstruction_epoch=None, reconstruction_epochs=None,
                   reconstruction_attack="whitebox_inverse_validation",
                   message="검증 세트로만 역복원 공격 강도 선택")
    chosen = min(totals, key=lambda alpha: (totals[alpha], alpha))
    return chosen, [{"alpha": a, "validation_mse": value/n} for a, value in totals.items()]


def candidate_images(model, observation, exposure, decoder, prior, alpha, budget, stop):
    with torch.no_grad():
        output = {"mean_prior": prior.expand(len(observation), -1, -1, -1),
                  "learned_decoder": decoder(observation)}
        gray, diagnostics = _gray_for_whitebox(model, observation, exposure, prior, budget, stop)
        if exposure == "blurred_image":
            output["copy_blurred"] = gray
        output["whitebox_inverse"] = dct_deblur(gray, prior, model.sigma, alpha)
    return output, diagnostics


def evaluate_attacks(model, dataset, exposure, decoder, prior, alpha, budget, root, state, split):
    device = next(model.parameters()).device
    stop = lambda: check_stop_requested(root, state)
    output, inverse_diagnostics = defaultdict(list), []
    for batch, (_, inputs, target) in enumerate(batches(dataset, budget["batch_size"], device), 1):
        stop()
        candidates, diagnostics = candidate_images(model, observe(model, inputs, exposure), exposure,
                                                   decoder, prior, alpha, budget, stop)
        for name, reconstructed in candidates.items():
            output[name].extend(image_metric_rows(target, reconstructed.clamp(0, 1)))
        if diagnostics is not None:
            inverse_diagnostics.append(diagnostics)
        status(state, reconstruction_exposure=exposure, reconstruction_batch=batch,
               reconstruction_batches=math.ceil(len(dataset)/budget["batch_size"]),
               reconstruction_epoch=None, reconstruction_epochs=None,
               reconstruction_attack="attack_suite_" + split,
               message=("검증" if split == "validation" else "최종 시험") + " 원본 복원 평가 · 원본당 1회")
    return dict(output), inverse_diagnostics


def privacy_statistics(selected_rows, baseline_rows, records, seed=20261121):
    mse = np.asarray([row["mse"] for row in selected_rows], dtype=np.float64)
    baseline = np.asarray([row["mse"] for row in baseline_rows], dtype=np.float64)
    if len(mse) != len(baseline) or len(mse) != len(records):
        raise ValueError("프라이버시 점수의 시험 표본 수가 다릅니다.")
    denominator = float(baseline.mean())
    ratio = float(mse.mean()/denominator) if denominator > 0 else None
    groups = defaultdict(list)
    for index, row in enumerate(records):
        groups[row["source_group"]].append(index)
    score = None if ratio is None else 100*float(np.clip(ratio, 0, 1))
    intervals = None
    if len(groups) >= 2 and denominator > 0:
        values = list(groups.values())
        sums = np.asarray([(mse[ids].sum(), baseline[ids].sum()) for ids in values])
        generator = np.random.default_rng(seed)
        boot = []
        for _ in range(1000):
            resampled = sums[generator.integers(0, len(values), len(values))].sum(axis=0)
            if resampled[1] > 0:
                boot.append(100*float(np.clip(resampled[0]/resampled[1], 0, 1)))
        if boot:
            intervals = [float(x) for x in np.quantile(boot, [.025, .975])]
    return {"privacy_score": score, "relative_mse_unclipped": ratio,
            "selected_test_mse": float(mse.mean()), "prior_test_mse": denominator,
            "privacy_score_group_bootstrap_ci95": intervals,
            "n_source_images": len(records), "n_source_groups": len(groups),
            "formula": "100 * clip(mean(selected_test_mse) / mean(train_mean_prior_test_mse), 0, 1)",
            "meaning": "0: 원본 픽셀 복원이 쉬움, 100: 이 공격 예산에서 평균 영상 사전정보보다 개선되지 않음",
            "limitation": "실험상 복원 난이도 지표. 보안 확률·차등 프라이버시·환자 신원 보호 보장이 아님.",
            "undefined_reason": "학습 평균 영상 기준 오차가 0" if denominator == 0 else None}


def _write_metric_rows(root, path, records, attacks, selected):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for attack, metrics in attacks.items():
        for record, values in zip(records, metrics):
            rows.append({"id": record["id"], "source_id": record["source_id"], "source_group": record["source_group"],
                         "class": "NG" if record["label"] else "OK", "source_class": record["source_class"],
                         "attack": attack, "selected_by_validation": attack == selected, **values})
    temporary = _unique_stage(path)
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    replace_with_retry(temporary, path, timeout=8.0)
    return artifact(root, path)


def _save_examples(model, dataset, exposure, decoder, prior, alpha, selected, budget, root, directory, state):
    device = next(model.parameters()).device
    stop = lambda: check_stop_requested(root, state)
    examples = []
    for label, category in ((0, "OK"), (1, "NG")):
        candidates = [i for i, row in enumerate(dataset.records) if row["label"] == label]
        if not candidates:
            continue
        index = min(candidates, key=lambda i: dataset.records[i]["id"])
        inputs, target = dataset.batch([index], device)
        output, _ = candidate_images(model, observe(model, inputs, exposure), exposure, decoder, prior, alpha, budget, stop)
        folder = directory / "examples" / category
        folder.mkdir(parents=True, exist_ok=True)
        files = []
        for name, value in {"original_target": target, "actual_blurred_input": inputs[:, :1], **output}.items():
            path = folder / (name + ".png")
            Image.fromarray(np.rint(value[0, 0].detach().cpu().numpy().clip(0, 1)*255).astype(np.uint8)).save(path)
            files.append(artifact(root, path))
        note = {"id": dataset.records[index]["id"], "source_id": dataset.records[index]["source_id"],
                "selection": "lexicographically first canonical test image of each class; not chosen by reconstruction success",
                "selected_attack": selected, "exposure": exposure, "files": files}
        atomic_json(folder / "explanation.json", note)
        examples.append({**note, "manifest": artifact(root, folder / "explanation.json")})
    return examples


def run_reconstruction_suite(model, splits, config, root, run_id, selection, state=None):
    root = Path(root).resolve()
    if model.split_boundary != "conv1":
        raise ValueError("이번 고정 1만장 프로토콜의 복원 공격 경계는 Conv1입니다.")
    budget = {**DEFAULT_BUDGET, **config.get("reconstruction", {})}
    for key in ("decoder_epochs", "decoder_min_epochs", "decoder_patience", "batch_size", "conv_inverse_iterations"):
        if type(budget[key]) is not int or budget[key] < 1:
            raise ValueError("복원 공격 예산이 유효하지 않습니다: " + key)
    if budget["decoder_min_epochs"] > budget["decoder_epochs"]:
        raise ValueError("복원 최소 에폭이 최대 에폭보다 큽니다.")
    for key in ("learning_rate", "weight_decay", "conv_inverse_ridge", "conv_inverse_tolerance"):
        if not math.isfinite(budget[key]) or budget[key] <= 0:
            raise ValueError("복원 공격 수치가 유효하지 않습니다: " + key)
    if not budget["deblur_alphas"] or any(not math.isfinite(a) or a <= 0 for a in budget["deblur_alphas"]):
        raise ValueError("역복원 정규화 후보가 유효하지 않습니다.")
    if selection.get("run_id") != run_id or selection.get("sigma") != model.sigma or selection.get("regime") != model.regime:
        raise ValueError("복원 평가와 분류 선정 모델의 실행 조건이 다릅니다.")
    if selection.get("model_state_sha256") != tensor_digest(model.state_dict()):
        raise ValueError("복원 평가 모델이 검증 최적 모델의 가중치와 다릅니다.")
    if "selected_checkpoint" in selection:
        verify_artifact(root, {"relative_path": selection["selected_checkpoint"], "sha256": selection["checkpoint_sha256"]})
    canonical = {key: sorted([row for row in splits[key] if row.get("canonical")], key=lambda r: r["id"])
                 for key in ("train", "validation", "test")}
    group_sets = [set(row["source_group"] for row in canonical[key]) for key in canonical]
    if any(group_sets[i] & group_sets[j] for i in range(3) for j in range(i+1, 3)):
        raise ValueError("복원 공격의 학습/검증/시험에 같은 원본 그룹이 중복됐습니다.")
    datasets = {key: PairedPNGs(root, rows, config["image_size"]) for key, rows in canonical.items()}
    data_identity = {key: [{name: row[name] for name in ("id", "source_id", "source_group", "byte_sha256", "unblurred_sha256")}
                           for row in rows] for key, rows in canonical.items()}
    binding = {"run_id": run_id, "sigma": model.sigma, "regime": model.regime,
               "selection": selection, "budget": budget, "canonical_data_sha256": json_digest(data_identity),
               "target": "unaugmented_sigma0_png8_per_source", "observation": "actual_saved_sigma_png8_or_conv1_fp32"}
    directory = safe_path(root, f"work/reconstruction/run_{run_id}/{model.regime}/sigma_{int(model.sigma)}")
    result_path = safe_path(root, f"work/results/run_{run_id}/{model.regime}/sigma_{int(model.sigma)}_reconstruction.json")
    if result_path.exists():
        result = json.loads(result_path.read_text(encoding="utf-8"))
        if result.get("binding") != binding or not result.get("complete"):
            raise ValueError("기존 복원 결과의 데이터/공격 설정이 다릅니다.")
        for item in result["artifacts"]:
            verify_artifact(root, item)
        return {**result, "artifact": artifact(root, result_path)}
    result = {"binding": binding, "exposures": {}, "complete": False,
              "canonical_counts": {key: len(rows) for key, rows in canonical.items()},
              "selection_policy": "decoder and deblur alpha and attack family selected by validation mean MSE only",
              "no_test_original_gallery": True, "reconstruction_target": "original unblurred 512px canonical image"}
    with preserve_classifier(model) as before:
        if selection.get("model_state_sha256") != before:
            raise ValueError("복원 평가 모델이 검증 최적 모델의 가중치와 다릅니다.")
        device = next(model.parameters()).device
        stop = lambda: check_stop_requested(root, state)
        prior = mean_prior(datasets["train"], budget["batch_size"], device, stop)
        directory.mkdir(parents=True, exist_ok=True)
        prior_path = directory / "training_mean_prior.npy"
        np.save(prior_path, prior.cpu().numpy(), allow_pickle=False)
        all_artifacts = [artifact(root, prior_path)]
        for exposure in EXPOSURES:
            stop()
            exposed_dir = directory / exposure
            exposed_dir.mkdir(parents=True, exist_ok=True)
            exposed_binding = {**binding, "exposure": exposure, "classifier_state": before}
            status(state, reconstruction_exposure=exposure, reconstruction_epoch=0,
                   reconstruction_epochs=budget["decoder_epochs"], reconstruction_batch=None,
                   reconstruction_batches=None, reconstruction_attack="decoder_preparing",
                   message="사진/Conv1 피처맵으로부터 원본 복원 공격 준비")
            decoder, decoder_info = fit_decoder(model, datasets["train"], datasets["validation"], exposure,
                                                 budget, root, exposed_dir, exposed_binding, state)
            alpha, alpha_search = tune_alpha(model, datasets["validation"], exposure, prior, budget, root, state)
            validation_rows, _ = evaluate_attacks(model, datasets["validation"], exposure, decoder, prior,
                                                   alpha, budget, root, state, "validation")
            # Tie preference for observable copy is pre-specified; never inspect test here.
            priority = {"copy_blurred": 0, "whitebox_inverse": 1, "learned_decoder": 2, "mean_prior": 3}
            selected = min(validation_rows, key=lambda k: (np.mean([r["mse"] for r in validation_rows[k]]), priority[k]))
            choice = {"binding": exposed_binding, "alpha": alpha, "selected_attack": selected,
                      "validation_mean_mse": {k: float(np.mean([r["mse"] for r in v])) for k, v in validation_rows.items()}}
            atomic_json(exposed_dir / "validation_selection.json", choice)
            test_rows, inverse_diagnostics = evaluate_attacks(model, datasets["test"], exposure, decoder, prior,
                                                              alpha, budget, root, state, "test")
            files = [*decoder_info["artifacts"], artifact(root, exposed_dir / "validation_selection.json")]
            for split, rows in (("validation", validation_rows), ("test", test_rows)):
                files.append(_write_metric_rows(root, exposed_dir / (split + "_per_image_metrics.csv"), canonical[split], rows, selected))
            examples = _save_examples(model, datasets["test"], exposure, decoder, prior, alpha, selected,
                                      budget, root, exposed_dir, state)
            for example in examples:
                files.extend(example["files"])
                files.append(example["manifest"])
            summary = {**privacy_statistics(test_rows[selected], test_rows["mean_prior"], canonical["test"]),
                       "selected_attack": selected, "selected_alpha": alpha, "alpha_validation_search": alpha_search,
                       "test_metrics": aggregate_metrics(test_rows[selected]),
                       "validation_metrics": {k: aggregate_metrics(v) for k, v in validation_rows.items()},
                       "test_all_attacks": {k: aggregate_metrics(v) for k, v in test_rows.items()},
                       "test_by_class": {name: aggregate_metrics([r for r, source in zip(test_rows[selected], canonical["test"]) if source["label"] == label])
                                         for name, label in (("OK", 0), ("NG", 1)) if any(r["label"] == label for r in canonical["test"])},
                       "decoder": decoder_info, "whitebox_test_diagnostics": inverse_diagnostics,
                       "representatives": examples, "artifacts": files}
            result["exposures"][exposure] = summary
            all_artifacts.extend(files)
            status(state, **{"reconstruction_photo" if exposure == "blurred_image" else "reconstruction_feature": summary,
                              "privacy_photo" if exposure == "blurred_image" else "privacy_feature": summary["privacy_score"]})
            del decoder
        result.update(complete=True, completed_at=now_kst(), classifier_state_sha256=before,
                      artifacts=all_artifacts)
        atomic_json(result_path, result)
    return {**result, "artifact": artifact(root, result_path)}


