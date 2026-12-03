"""실제로 저장된 블러 PNG를 한 번씩 읽는 로더. 재블러·재증강·재오버샘플링 없음."""
from __future__ import annotations
import hashlib
import io
from pathlib import Path
import random
import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset, DataLoader, Sampler


class FixedPNGDataset(Dataset):
    def __init__(self, records, image_size=512):
        self.records = list(records)
        self.image_size = image_size

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        row = self.records[index]
        path = Path(row['path'])
        if path.is_symlink():
            raise ValueError('학습 PNG가 연결 파일입니다: ' + str(path))
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != row['byte_sha256']:
            raise ValueError('생성 이후 학습 PNG가 변경됐습니다: ' + str(path))
        with Image.open(io.BytesIO(raw)) as image:
            image.load()
            if image.mode != 'L' or image.size != (self.image_size, self.image_size):
                raise ValueError('고정 PNG의 회색조/크기가 다릅니다: ' + str(path))
            pixels = np.array(image, dtype=np.uint8, copy=True)
        tensor = torch.from_numpy(pixels).unsqueeze(0).repeat(3, 1, 1).float().div_(255.)
        return tensor, torch.tensor(float(row['label']), dtype=torch.float32)


class EpochSampler(Sampler):
    """모든 고정 이미지를 정확히 한 번, 조건 사이 같은 에폭 순서로 사용합니다."""
    def __init__(self, length, seed=42):
        self.length, self.seed, self.epoch = int(length), int(seed), 0

    def set_epoch(self, epoch):
        self.epoch = int(epoch)

    def __iter__(self):
        rng = np.random.default_rng(np.random.SeedSequence([self.seed, self.epoch]))
        return iter(rng.permutation(self.length).tolist())

    def __len__(self):
        return self.length


def initialize_worker(_worker):
    torch.set_num_threads(1)
    seed = torch.initial_seed() % (2 ** 32)
    random.seed(seed)
    np.random.seed(seed)


def make_loader(records, config, device, *, training=False):
    dataset = FixedPNGDataset(records, config['image_size'])
    workers = config.get('num_workers', 4) if training else config.get('eval_num_workers', 0)
    sampler = EpochSampler(len(dataset), config['seed']) if training else None
    kwargs = dict(dataset=dataset, batch_size=config['batch_size'], shuffle=False, sampler=sampler,
                  num_workers=workers, pin_memory=device.type == 'cuda' and config.get('pin_memory', True),
                  worker_init_fn=initialize_worker, generator=torch.Generator().manual_seed(config['seed']))
    if workers:
        kwargs.update(prefetch_factor=config.get('prefetch_factor', 2),
                      persistent_workers=config.get('persistent_workers', True),
                      timeout=config.get('worker_timeout_seconds', 120))
    return DataLoader(**kwargs)
