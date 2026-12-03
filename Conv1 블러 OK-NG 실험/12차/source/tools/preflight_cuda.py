"""Fail-closed strict CUDA smoke test for the actual Stage12 image size.

Two ResNet50 training backward graphs and two reconstruction decoder backward
paths are checked *before* the supervisor is started. The test uses only
synthetic tensors; no user CTs, checkpoints, or trial results are changed.
"""
from __future__ import annotations
import gc
import json
from pathlib import Path
import sys
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.identity import read_config, safe_path
from src.model import SplitResNet50
from src.reconstruction import ReconstructionDecoder
from src.training import seed_everything, training_forward, backward_loss, stable_binary_loss


def _verify_decoder_backward(observed, images, exposure, *, image_size):
    channels = int(observed.shape[1])
    spatial_size = int(observed.shape[-1])
    if image_size % spatial_size:
        raise RuntimeError('복원 선행검사 영상 크기/전송 피처맵이 일치하지 않습니다.')
    decoder = ReconstructionDecoder(exposure, channels, image_size // spatial_size).cuda()
    try:
        decoder.train()
        predictions = decoder(observed.detach().float())
        if predictions.shape != images[:, :1].shape:
            raise RuntimeError('복원 선행검사 결과와 영상 형상이 일치하지 않습니다.')
        loss = torch.nn.functional.mse_loss(predictions, images[:, :1])
        loss.backward()
        first = next(decoder.parameters())
        if not torch.isfinite(loss).item() or first.grad is None or not torch.isfinite(first.grad).all().item():
            raise RuntimeError('복원 선행검사 손실 또는 기울기가 유효하지 않습니다.')
    finally:
        del decoder


def verify_cuda_backward(root: Path):
    root = Path(root).resolve()
    cfg = read_config(root, verify=True)
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError('CUDA/BF16 GPU를 확인할 수 없습니다. CPU로 대체하지 않습니다.')
    seed_everything(cfg['seed'], cfg.get('cpu_threads', 4))
    if not torch.are_deterministic_algorithms_enabled():
        raise RuntimeError('엄격한 CUDA 결정적 연산 설정이 비활성화됐습니다.')
    weights = safe_path(root, cfg['initial_weights_path'])
    image_size = int(cfg['image_size'])
    microbatch = int(cfg['batch_size'])
    if image_size != 512 or microbatch != 2:
        raise RuntimeError('12차 검증 이미지 512x512/실제 배치2 설정이 변경돼 선행검사를 중단합니다.')
    entries = []
    # Trainable ResNet graph for both regimes at the *real* image resolution.
    # Reuse the first regime for the two decoder attack pathways.
    for index, regime in enumerate(cfg['regimes']):
        model = None
        images = None
        try:
            model = SplitResNet50(sigma=0, regime=regime,
                                  split_boundary=cfg['split_boundary'], pretrained=True,
                                  weights_path=weights,
                                  expected_weights_sha256=cfg['initial_weights_sha256']).cuda()
            model.train()
            if cfg.get('batch_norm_running_stats_frozen'):
                for layer in model.modules():
                    if isinstance(layer, torch.nn.modules.batchnorm._BatchNorm):
                        layer.eval()
            images = torch.rand(microbatch, 3, image_size, image_size, device='cuda', dtype=torch.float32)
            target = torch.tensor([0., 1.], device='cuda')
            with torch.autocast('cuda', dtype=torch.bfloat16):
                logits, boundary = training_forward(model, images)
                loss = stable_binary_loss(logits, target, smoothing=cfg['label_smoothing'])
            scaler = torch.amp.GradScaler('cuda', enabled=False)
            backward_loss(loss, scaler, boundary)
            if (not torch.isfinite(loss).item() or
                model.front.conv1.weight.grad is None or
                not torch.isfinite(model.front.conv1.weight.grad).all().item()):
                raise RuntimeError('512x512 분류 손실 또는 Conv1 기울기가 유효하지 않습니다.')
            entry = {'regime': regime, 'strict_determinism': True, 'backward': 'passed',
                     'cuda_bf16': True, 'real_image_size': image_size, 'real_microbatch': microbatch}
            if index == 0:
                with torch.no_grad():
                    packet = model.encode_from_blurred(images)
                _verify_decoder_backward(images, images, 'blurred_image', image_size=image_size)
                _verify_decoder_backward(packet, images, 'split_feature', image_size=image_size)
                entry['decoder_backward'] = ['blurred_image', 'split_feature']
                del packet
            entries.append(entry)
        finally:
            del model, images
            gc.collect()
            torch.cuda.empty_cache()
    return {'status': 'pass', 'research_results': False, 'test_image_size': image_size,
            'tested_classification_regimes': len(entries), 'tested_reconstruction_paths': 2,
            'entries': entries,
            'message': 'CUDA 실제 역전파 선행 검사이며 40조건/20만장 전체 학습을 보장하지 않습니다.'}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    args = ap.parse_args()
    result = verify_cuda_backward(Path(args.root))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
