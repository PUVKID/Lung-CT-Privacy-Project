"""Physical, fixed, independently blurred OK/NG datasets.

The original source directory is read-only.  A byte-identical source copy and
one deterministic oversampling plan are recorded in this experiment. Sigma0
materializes that plan once. Every other sigma reads those actual sigma0 PNGs,
never regenerating augmentation or reading a previous nonzero blurred stage.
All generated relatives of a source/similarity group stay in one split.

No Torch dependency: preparation runs on CPU, and training reads these PNGs
without another blur or another random image augmentation.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import stat
import tempfile
import time

import numpy as np
import PIL
from PIL import Image, ImageEnhance
import scipy
from scipy.fft import dctn, idctn
from .checkpoint_io import replace_with_retry


SCHEMA = "physical-fixed-okng-corpus-v2"
SPLITS = ("train", "validation", "test")
LABELS = {0: "OK", 1: "NG"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
_SOURCE_CACHE = {}


def _digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def file_sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _plain(path, *, must_exist=False):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("연결된 데이터 경로를 사용하지 않습니다: " + str(part))
    return path.resolve(strict=must_exist)


def _under(root, value):
    value = Path(value)
    result = _plain(value if value.is_absolute() else Path(root) / value)
    if not result.is_relative_to(Path(root).resolve()):
        raise ValueError("실험 폴더 밖으로 생성 데이터를 쓰지 않습니다.")
    return result


def _read(path):
    value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("데이터 명세는 JSON 객체여야 합니다.")
    return value


def _atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=path.stem + "-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        replace_with_retry(temporary, path, timeout=12.0)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _sealed(value, key):
    return {**value, key: _digest(value)}


def _verify_seal(value, key):
    expected = value.get(key)
    if not isinstance(expected, str) or _digest({k: v for k, v in value.items() if k != key}) != expected:
        raise ValueError("데이터 명세 해시가 다릅니다: " + key)


class _Progress:
    def __init__(self, callback, stop_check):
        self.callback, self.stop_check, self.last = callback, stop_check, 0.

    def stop(self):
        if self.stop_check:
            self.stop_check()

    def emit(self, *, force=False, **values):
        self.stop()
        tick = time.monotonic()
        if self.callback and (force or tick - self.last >= 1.):
            self.callback({"phase": "materializing", **values})
            self.last = tick


def binary_label(value):
    key = str(value).strip().lower().replace(" ", "").replace("_", "").replace("-", "")
    if key in {"0", "ok", "normal", "normalcases", "benign", "benigncases", "bengin", "bengincases", "정상", "양성"}:
        return 0
    if key in {"1", "ng", "malignant", "malignantcases", "악성"}:
        return 1
    raise ValueError("원본 폴더 라벨을 확인할 수 없습니다: " + str(value))


def _policy(config):
    size, count, seed = (config.get(k, default) for k, default in
                         (("image_size", 512), ("samples_per_class", 5000), ("seed", 42)))
    if any(type(v) is not int for v in (size, count, seed)) or size < 8 or count < 3 or seed < 0:
        raise ValueError("영상 크기·클래스별 생성 수·seed가 유효하지 않습니다.")
    val, test = float(config.get("validation_ratio", .15)), float(config.get("test_ratio", .15))
    if not 0 < val < 1 or not 0 < test < 1 or val + test >= 1:
        raise ValueError("학습/검증/시험 비율이 유효하지 않습니다.")
    threshold = float(config.get("similarity_rmse_threshold", 5.))
    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("유사 영상 RMSE 기준이 유효하지 않습니다.")
    if int(config.get("similarity_image_size", 64)) != 64:
        raise ValueError("원본 유사 그룹은 64픽셀 표현으로 고정합니다.")
    reserve_gib = float(config.get("data_generation_reserve_gib", 2.))
    if not math.isfinite(reserve_gib) or reserve_gib < 0:
        raise ValueError("사진 생성 뒤 모델·피처 저장 여유 공간은 유한한 0 이상이어야 합니다.")
    return {
        "schema": SCHEMA, "image_size": size, "samples_per_class": count, "seed": seed,
        "validation_ratio": val, "test_ratio": test,
        "similarity_size": 64, "similarity_rmse_threshold_8bit": threshold,
        "sampling": "class-balanced-source-permutation-repeat-once-v1",
        "augmentation": {"version": "fixed-once-original-first-v1", "first_copy": "unchanged",
                         "horizontal_flip_probability": .5, "contrast_range": [.94, 1.06],
                         "brightness_offset_8bit": [-6., 6.]},
        "split_unit": "source-image-similarity-lineage", "split_assignment": "after-fixed-oversample-plan",
        "patient_id_used": False, "blur": "scipy-dct2-ortho-neumann-gaussian-v1",
        "nonzero_blur_input": "actual-fixed-sigma0-png",
        "saved_input": "grayscale-png8-round-clamp", "per_epoch_image_augmentation": False,
        "data_generation_reserve_gib": reserve_gib,
        "libraries": {"numpy": np.__version__, "pillow": PIL.__version__, "scipy": scipy.__version__},
    }


def _counts(rows):
    counts = Counter(int(row["label"]) for row in rows)
    return {"OK": counts[0], "NG": counts[1], "total": len(rows)}


def _discover(dataset, policy, notify):
    items = []
    for path in sorted(dataset.rglob("*")):
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES:
            path = _plain(path, must_exist=True)
            relative = path.relative_to(dataset)
            if len(relative.parts) < 2:
                raise ValueError("원본 사진은 라벨별 폴더 안에 있어야 합니다: " + str(relative))
            label = binary_label(relative.parts[0])
            items.append((path, relative, label))
    if not items:
        raise ValueError("분류 가능한 원본 사진이 없습니다.")
    rows, thumbnails = [], []
    for index, (path, relative, label) in enumerate(items):
        notify.emit(data_phase="source_inventory", done=index, total=len(items), message="원본 사진의 라벨·해시를 확인 중입니다.")
        digest = file_sha256(path)
        with Image.open(path) as im:
            gray = im.convert("L")
            pixels = np.asarray(gray, dtype=np.uint8)
            thumb = np.asarray(gray.resize((64, 64), Image.Resampling.BILINEAR), dtype=np.uint8)
            pixel_sha = hashlib.sha256(f"L:{gray.width}:{gray.height}:".encode() + pixels.tobytes()).hexdigest()
            width, height = gray.size
        source_id = hashlib.sha256((relative.as_posix() + "\0" + digest).encode("utf-8")).hexdigest()[:24]
        rows.append({"source_id": source_id, "original_path": str(path), "relative_path": relative.as_posix(),
                     "source_class": relative.parts[0], "label": label, "byte_sha256": digest,
                     "pixel_sha256": pixel_sha, "width": width, "height": height})
        thumbnails.append(thumb.astype(np.float64).reshape(-1))
    if {r["label"] for r in rows} != {0, 1}:
        raise ValueError("OK와 NG 원본이 모두 있어야 합니다.")
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        parent[find(a)] = find(b)

    seen = {}
    for i, row in enumerate(rows):
        for kind in ("byte_sha256", "pixel_sha256"):
            key = kind, row[kind]
            if key in seen:
                union(i, seen[key])
            else:
                seen[key] = i
    matrix = np.stack(thumbnails)
    # Small fixed chunks keep peak memory bounded and allow cooperative pause.
    for i in range(len(rows)):
        notify.emit(data_phase="source_grouping", done=i, total=len(rows), message="같은 원본·유사 영상의 분할 계보를 확인 중입니다.")
        for start in range(i + 1, len(rows), 64):
            delta = matrix[start:start + 64] - matrix[i]
            mean_squared = np.einsum("ij,ij->i", delta, delta) / matrix.shape[1]
            for offset in np.flatnonzero(mean_squared <= policy["similarity_rmse_threshold_8bit"] ** 2):
                union(i, start + int(offset))
    groups = defaultdict(list)
    for i in range(len(rows)):
        groups[find(i)].append(i)
    for members in groups.values():
        if len({rows[i]["label"] for i in members}) != 1:
            raise ValueError("같거나 근접한 원본 영상에 OK/NG 라벨 충돌이 있습니다.")
        group_id = min(rows[i]["pixel_sha256"] for i in members)
        for i in members:
            rows[i]["source_group"] = group_id
    return rows


def _check_reference(config, root, rows):
    expected = config.get("expected_source_counts")
    actual = dict(Counter(r["source_class"] for r in rows))
    if expected and actual != expected:
        raise ValueError(f"원본 클래스별 수가 기존 명세와 다릅니다: 실제={actual}, 명세={expected}")
    reference_name = config.get("expected_reference_manifest")
    if not reference_name:
        return
    reference_path = _under(root, reference_name)
    if config.get("expected_reference_manifest_sha256") != file_sha256(reference_path):
        raise ValueError("복사해온 기준 원본 명세의 해시가 다릅니다.")
    reference = _read(reference_path)
    originals = reference.get("records")
    if not isinstance(originals, list):
        raise ValueError("기준 명세의 원본 목록이 없습니다.")
    expected_records_sha = hashlib.sha256(json.dumps(originals, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    if expected_records_sha != config.get("expected_reference_records_sha256"):
        raise ValueError("기준 원본 목록의 해시가 다릅니다.")
    keys = ("relative_path", "source_class", "label", "byte_sha256", "pixel_sha256", "width", "height")
    observed = {r["relative_path"]: {k: r[k] for k in keys} for r in rows}
    baseline = {r["relative_path"]: {k: r.get("byte_sha256", r.get("sha256")) if k == "byte_sha256" else r[k]
                                    for k in keys} for r in originals}
    if observed != baseline:
        raise ValueError("현재 원본 사진이 기존 원본 목록과 다릅니다. 기존 데이터를 추측해서 바꾸지 않았습니다.")


def _copy_one(source, destination, expected_sha):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if file_sha256(destination) != expected_sha:
            raise ValueError("이미 복사된 원본 파일이 변경되었습니다: " + str(destination))
        return
    handle, temporary = tempfile.mkstemp(prefix=destination.stem + "-", suffix=".tmp", dir=destination.parent)
    os.close(handle)
    try:
        shutil.copyfile(source, temporary)
        if file_sha256(temporary) != expected_sha:
            raise ValueError("원본 사진 복사 중 해시가 달라졌습니다.")
        replace_with_retry(temporary, destination, timeout=12.0)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _make_plan(records, policy):
    target, seed = policy["samples_per_class"], policy["seed"]
    rng = np.random.default_rng(seed)
    samples = []
    for label in (0, 1):
        candidates = sorted((r for r in records if r["label"] == label), key=lambda r: r["source_id"])
        if len(candidates) > target:
            raise ValueError("클래스별 생성 수가 원본 수보다 작아 오버샘플링으로 만들 수 없습니다.")
        selected = []
        while len(selected) < target:
            selected.extend(candidates[int(i)] for i in rng.permutation(len(candidates)))
        occurrences = Counter()
        for number, row in enumerate(selected[:target], 1):
            occurrence = occurrences[row["source_id"]]
            occurrences[row["source_id"]] += 1
            sample_seed = int(rng.integers(0, 2 ** 63 - 1))
            local = np.random.default_rng(sample_seed)
            augmentation = ({"flip": False, "contrast": 1., "brightness": 0.} if occurrence == 0 else
                            {"flip": bool(local.random() < .5), "contrast": float(local.uniform(.94, 1.06)),
                             "brightness": float(local.uniform(-6., 6.))})
            samples.append({"id": f"{LABELS[label]}_{number:05d}", "label": label,
                            "source_id": row["source_id"], "source_group": row["source_group"],
                            "source_class": row["source_class"], "copy_index": occurrence,
                            "canonical": occurrence == 0, "sample_seed": sample_seed,
                            "augmentation": augmentation})
    # Split AFTER the fixed 10000-entry plan exists, keeping all relatives together.
    _assign_splits(samples, policy)
    return samples


def _assign_splits(samples, policy):
    ratios = {"train": 1 - policy["validation_ratio"] - policy["test_ratio"],
              "validation": policy["validation_ratio"], "test": policy["test_ratio"]}
    rng = np.random.default_rng(policy["seed"] + 617)
    for label in (0, 1):
        groups = defaultdict(list)
        for row in samples:
            if row["label"] == label:
                groups[row["source_group"]].append(row)
        if len(groups) < 3:
            raise ValueError("각 클래스에 독립된 원본 이미지 그룹이 3개 이상 있어야 세 분할을 만들 수 있습니다.")
        order = sorted(groups)
        order = [order[int(i)] for i in rng.permutation(len(order))]
        order.sort(key=lambda key: len(groups[key]), reverse=True)
        totals = Counter(r["source_class"] for key in order for r in groups[key])
        allocated = {split: Counter() for split in SPLITS}
        group_counts = Counter()
        for index, key in enumerate(order):
            members = groups[key]
            counts = Counter(r["source_class"] for r in members)
            empty = [split for split in SPLITS if group_counts[split] == 0]
            choices = empty if len(order) - index == len(empty) else list(SPLITS)
            scores = {}
            for split in choices:
                # Change in squared allocation error, weighted by target size.
                scores[split] = sum(((allocated[split][source] + n - totals[source] * ratios[split]) ** 2
                                     - (allocated[split][source] - totals[source] * ratios[split]) ** 2)
                                    / max(totals[source] * ratios[split], 1.)
                                    for source, n in counts.items())
            selected = min(choices, key=lambda split: (scores[split], SPLITS.index(split)))
            group_counts[selected] += 1
            allocated[selected].update(counts)
            for row in members:
                row["split"] = selected
    assert_lineage_disjoint({split: [r for r in samples if r["split"] == split] for split in SPLITS})


def assert_lineage_disjoint(splits):
    for key in ("source_id", "source_group"):
        owners = {}
        for split, rows in splits.items():
            for row in rows:
                previous = owners.setdefault(row[key], split)
                if previous != split:
                    raise ValueError("같은 원본 계보가 여러 분할에 있습니다: " + key)
    if any({r["label"] for r in splits[split]} != {0, 1} for split in SPLITS):
        raise ValueError("각 분할에 OK와 NG가 모두 있어야 합니다.")


def _source_summary(inventory, plan):
    records, samples = inventory["records"], plan["samples"]
    return {"schema": SCHEMA, "ready": True, "records": records,
            "source_inventory": records,
            "source_inventory_sha256": inventory["source_copy_manifest_sha256"],
            "source_copy_manifest_sha256": inventory["source_copy_manifest_sha256"],
            "plan_sha256": plan["plan_sha256"], "split_sha256": _split_sha(plan),
            "original_total": len(records),
            "source_counts": dict(Counter(r["source_class"] for r in records)),
            "original_class_counts": _counts(records), "counts": _counts(samples), "total": len(samples),
            "split_counts": {split: _counts([r for r in samples if r["split"] == split]) for split in SPLITS},
            "canonical_counts": {split: _counts([r for r in samples if r["split"] == split and r["canonical"]]) for split in SPLITS},
            "split_unit": "source-image-similarity-lineage", "patient_id_used": False,
            "image_size": inventory["policy"]["image_size"], "policy": inventory["policy"]}


def prepare_source(config, root, progress=None, stop_check=None):
    root = _plain(root, must_exist=True)
    policy = _policy(config)
    notify = _Progress(progress, stop_check)
    folder = _under(root, "work/data")
    folder.mkdir(parents=True, exist_ok=True)
    inventory_path, plan_path = folder / "source_inventory.json", folder / "fixed_plan.json"
    source_root = _plain(config["dataset_root"])
    if root.is_relative_to(source_root) or source_root.is_relative_to(root):
        raise ValueError("원본 데이터와 새 실험 폴더는 서로 포함되지 않는 별도 위치여야 합니다.")
    if inventory_path.exists():
        inventory = _read(inventory_path)
        _verify_seal(inventory, "source_copy_manifest_sha256")
        if inventory.get("policy") != policy or inventory.get("source_dataset_root") != str(source_root):
            raise ValueError("기존 복사 데이터의 생성 정책 또는 원본 경로가 다릅니다.")
        records = inventory["records"]
        for index, row in enumerate(records):
            notify.emit(data_phase="source_verification", done=index, total=len(records), message="복사한 OK/NG 원본의 해시를 확인 중입니다.")
            copied = _under(root, row["copied_path"])
            if not copied.is_file() or file_sha256(copied) != row["byte_sha256"]:
                raise ValueError("복사한 원본 파일이 없거나 변경되었습니다: " + str(copied))
        _check_reference(config, root, records)
    else:
        if not source_root.is_dir():
            raise FileNotFoundError("원본 데이터 폴더가 없습니다: " + str(source_root))
        records = _discover(source_root, policy, notify)
        _check_reference(config, root, records)
        copy_root = folder / "source_copy"
        for index, row in enumerate(records):
            notify.emit(data_phase="source_copy", done=index, total=len(records), message="원본을 보존하고 OK/NG 폴더로 복사 중입니다.")
            suffix = Path(row["relative_path"]).suffix.lower()
            destination = _under(root, copy_root / LABELS[row["label"]] / (row["source_id"] + suffix))
            _copy_one(row["original_path"], destination, row["byte_sha256"])
            row["copied_path"] = str(destination)
        inventory = _sealed({"schema": SCHEMA, "policy": policy, "source_dataset_root": str(source_root),
                             "records": records, "original_total": len(records),
                             "source_counts": dict(Counter(r["source_class"] for r in records)),
                             "original_class_counts": _counts(records)}, "source_copy_manifest_sha256")
        _atomic_json(inventory_path, inventory)
    if plan_path.exists():
        plan = _read(plan_path)
        _verify_seal(plan, "plan_sha256")
        if plan.get("policy") != policy or plan.get("source_copy_manifest_sha256") != inventory["source_copy_manifest_sha256"]:
            raise ValueError("고정 10000장 계획이 원본 복사본/정책과 다릅니다.")
    else:
        samples = _make_plan(records, policy)
        plan = _sealed({"schema": SCHEMA, "policy": policy,
                        "source_copy_manifest_sha256": inventory["source_copy_manifest_sha256"],
                        "samples": samples}, "plan_sha256")
        _atomic_json(plan_path, plan)
    _validate_plan(plan, records, policy)
    summary = _source_summary(inventory, plan)
    _atomic_json(folder / "source_summary.json", summary)
    notify.emit(force=True, data_phase="source_ready", done=len(records), total=len(records),
                data_counts=summary["counts"], data_split_counts=summary["split_counts"],
                message="OK/NG 원본 복사와 고정 생성 계획·원본 계보별 분할 준비 완료")
    _SOURCE_CACHE[str(root)] = (inventory, plan)
    return summary


def _validate_plan(plan, records, policy):
    samples = plan.get("samples")
    if not isinstance(samples, list) or len(samples) != 2 * policy["samples_per_class"]:
        raise ValueError("고정 계획의 전체 생성 수가 다릅니다.")
    if _counts(samples) != {"OK": policy["samples_per_class"], "NG": policy["samples_per_class"], "total": len(samples)}:
        raise ValueError("OK/NG 고정 생성 수가 다릅니다.")
    by_id = {r["source_id"]: r for r in records}
    if len(by_id) != len(records) or len({r["id"] for r in samples}) != len(samples):
        raise ValueError("원본/생성 사진 식별자가 중복됩니다.")
    canonical = Counter()
    for sample in samples:
        source = by_id.get(sample["source_id"])
        if not source or any(sample[k] != source[k] for k in ("label", "source_group", "source_class")) or sample["split"] not in SPLITS:
            raise ValueError("생성 계획의 원본 계보가 다릅니다.")
        if sample["canonical"] != (sample["copy_index"] == 0):
            raise ValueError("원본 대표 사진은 첫 번째 사본이어야 합니다.")
        if sample["canonical"]:
            if sample["augmentation"] != {"flip": False, "contrast": 1., "brightness": 0.}:
                raise ValueError("원본 대표 사진에 증강이 들어 있습니다.")
            canonical[sample["source_id"]] += 1
    if canonical != Counter({key: 1 for key in by_id}):
        raise ValueError("각 원본의 첫 번째 무증강 사본은 정확히 하나여야 합니다.")
    assert_lineage_disjoint({split: [r for r in samples if r["split"] == split] for split in SPLITS})


@lru_cache(maxsize=64)
def _resized_source(path, expected_sha, image_size):
    if file_sha256(path) != expected_sha:
        raise ValueError("복사된 원본이 생성 도중 변경되었습니다: " + path)
    with Image.open(path) as original:
        gray = original.convert("L")
        if gray.size != (image_size, image_size):
            gray = gray.resize((image_size, image_size), Image.Resampling.BILINEAR)
        return np.asarray(gray, dtype=np.uint8).copy()


def sample_pixels(source, sample, image_size):
    """Regenerate the same unblurred, once-augmented sample from the source copy."""
    pixels = _resized_source(str(source["copied_path"]), source["byte_sha256"], image_size).copy()
    aug = sample["augmentation"]
    image = Image.fromarray(pixels)
    if aug["flip"]:
        image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if aug["contrast"] != 1.:
        image = ImageEnhance.Contrast(image).enhance(aug["contrast"])
    values = np.asarray(image, dtype=np.float32) + np.float32(aug["brightness"])
    return np.rint(np.clip(values, 0, 255)).astype(np.uint8)


@lru_cache(maxsize=64)
def _transfer(height, width, sigma):
    yy = np.arange(height, dtype=np.float32) * np.float32(np.pi / height)
    xx = np.arange(width, dtype=np.float32) * np.float32(np.pi / width)
    return np.exp(np.float32(-.5 * sigma ** 2) * (yy[:, None] ** 2 + xx[None, :] ** 2)).astype(np.float32)


def gaussian_blur_pixels(pixels, sigma):
    """DCT-II reflective Gaussian then one PNG8 round/clamp; sigma0 exact identity."""
    array = np.asarray(pixels)
    if array.ndim != 2 or array.dtype != np.uint8 or not math.isfinite(float(sigma)) or sigma < 0:
        raise ValueError("블러 입력은 2차원 uint8 회색조이고 sigma는 유한한 0 이상이어야 합니다.")
    if sigma == 0:
        return array.copy()
    values = array.astype(np.float32) / np.float32(255.)
    coefficients = dctn(values, type=2, norm="ortho", workers=1)
    blurred = idctn(coefficients * _transfer(*array.shape, float(sigma)), type=2, norm="ortho", workers=1)
    return np.rint(np.clip(blurred, 0, 1) * np.float32(255.)).astype(np.uint8)


def _image_path(root, sigma, sample):
    return _under(root, Path("학습데이터") / f"블러_{sigma:03d}" / sample["split"] / LABELS[sample["label"]] / (sample["id"] + ".png"))


def _save_png(path, pixels):
    """Validate an orphan deterministic file, or atomically create a new one."""
    import io
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format="PNG", compress_level=6, optimize=False)
    data = buffer.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    if path.exists():
        if file_sha256(path) != digest:
            raise ValueError("기존 단계 사진이 고정 생성 계획과 다릅니다: " + str(path))
        return digest
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=path.stem + "-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        replace_with_retry(temporary, path, timeout=12.0)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return digest


def _condition_path(root, sigma):
    return _under(root, f"work/data/condition_sigma_{sigma:03d}.json")


def _split_sha(plan):
    return _digest([{k: row[k] for k in ("id", "source_id", "source_group", "split", "canonical")}
                    for row in plan["samples"]])


def _pixel_sha(pixels):
    return hashlib.sha256(np.ascontiguousarray(pixels, dtype=np.uint8).tobytes()).hexdigest()


def _png_files(folder):
    # Per-stage graphs/representatives may also be PNGs, but are never model inputs.
    # Only these six split/class directories define the physical dataset corpus.
    return {str(_plain(path, must_exist=True))
            for split in SPLITS for label in LABELS.values()
            for path in (folder / split / label).rglob("*")
            if path.is_file() and path.suffix.lower() == ".png"}


def _input_audit(rows, sigma):
    changed = sum(row["pixel_sha256"] != row["unblurred_pixel_sha256"] for row in rows)
    if sigma == 0 and changed:
        raise ValueError("블러0 사진에 픽셀 변화가 있습니다.")
    representatives = {}
    for label, name in LABELS.items():
        row = next(row for row in rows if row["label"] == label and row["canonical"])
        with Image.open(row["path"]) as source:
            current = np.asarray(source, dtype=np.float64)
        with Image.open(row["unblurred_path"]) as source:
            raw = np.asarray(source, dtype=np.float64)
        gradient = lambda x: float((np.square(np.diff(x, axis=0)).mean()
                                   + np.square(np.diff(x, axis=1)).mean()) / 2.)
        representatives[name] = {"id": row["id"], "canonical": True,
                                 "raw_to_blur_rmse_8bit": float(np.sqrt(np.square(current - raw).mean())),
                                 "unblurred_gradient_energy_8bit": gradient(raw),
                                 "blurred_gradient_energy_8bit": gradient(current)}
    return {"compared_images": len(rows), "changed_images_vs_sigma0": changed,
            "unchanged_images_vs_sigma0": len(rows) - changed,
            "sigma0_pixel_identity": sigma == 0 and changed == 0,
            "blur_applied_once_before_conv1": True,
            "base_png_used": sigma != 0,
            "base_png_byte_and_pixel_hashes_verified": True,
            "cumulative_blur": False, "representatives": representatives,
            "method": "DCT-II orthonormal; exp(-0.5*sigma^2*((pi*k/H)^2+(pi*l/W)^2)); inverse DCT",
            "boundary": "reflective-Neumann", "quantization": "clip[0,1]*255, nearest-even round, uint8 PNG",
            "sigma_unit": "resized-image-pixels"}


def _binding(inventory, plan, sigma):
    return {"schema": SCHEMA, "sigma": sigma, "plan_sha256": plan["plan_sha256"],
            "split_sha256": _split_sha(plan),
            "source_copy_manifest_sha256": inventory["source_copy_manifest_sha256"],
            "image_size": plan["policy"]["image_size"], "input_format": "grayscale-png8-round-clamp",
            "blur_source": "copied-unblurred-source-pool" if sigma == 0 else "actual-fixed-sigma0-png",
            "base_png_used": sigma != 0, "model_applies_second_blur": False}


def prepare_condition(config, root, sigma, progress=None, stop_check=None):
    if type(sigma) is not int or sigma < 0:
        raise ValueError("블러 강도는 0 이상 정수여야 합니다.")
    root = _plain(root, must_exist=True)
    policy = _policy(config)
    notify = _Progress(progress, stop_check)
    cached = _SOURCE_CACHE.get(str(root))
    if cached is None or cached[0].get("policy") != policy:
        prepare_source(config, root, progress, stop_check)
    inventory, plan = _SOURCE_CACHE[str(root)]
    if sigma != 0 and not _condition_path(root, 0).exists():
        prepare_condition(config, root, 0, progress, stop_check)
    destination = _condition_path(root, sigma)
    if destination.exists():
        return load_condition(root, sigma, stop_check=stop_check, progress=progress)
    baseline = None if sigma == 0 else load_condition(root, 0, stop_check=stop_check, progress=progress)
    base_rows = {} if baseline is None else {r["id"]: r for values in baseline["splits"].values() for r in values}
    binding = _binding(inventory, plan, sigma)
    partial_path = _under(root, f"work/data/progress_sigma_{sigma:03d}.json")
    partial = _read(partial_path) if partial_path.exists() else {**binding, "rows": []}
    if any(partial.get(k) != v for k, v in binding.items()):
        raise ValueError("이전 생성 진행 기록이 현재 원본·계획·블러와 다릅니다.")
    previous = {r["id"]: r for r in partial["rows"]}
    if len(previous) != len(partial["rows"]):
        raise ValueError("생성 진행 기록에 중복 사진이 있습니다.")
    planned = {r["id"]: r for r in plan["samples"]}
    if set(previous) - set(planned):
        raise ValueError("생성 계획에 없는 사진이 진행 기록에 있습니다.")
    stage_folder = _under(root, Path("학습데이터") / f"블러_{sigma:03d}")
    wanted_paths = {str(_image_path(root, sigma, sample)) for sample in plan["samples"]}
    if stage_folder.exists():
        found = _png_files(stage_folder)
        if found - wanted_paths:
            raise ValueError("단계 폴더에 생성 계획 밖의 PNG가 있습니다.")
    remaining = len(plan["samples"]) - len(previous)
    minimum = remaining * (policy["image_size"] ** 2 + 4096) + int(policy["data_generation_reserve_gib"] * 1024 ** 3)
    if shutil.disk_usage(root).free < minimum:
        raise OSError(f"현재 단계 사진 생성의 안전 여유 공간이 부족합니다. 약 {minimum / 2**30:.2f}GiB 필요")
    by_source = {r["source_id"]: r for r in inventory["records"]}
    rows = []
    _resized_source.cache_clear()
    last_flush = time.monotonic()
    try:
        for index, sample in enumerate(plan["samples"]):
            notify.emit(sigma=sigma, data_phase="stage_images", done=index, total=len(plan["samples"]),
                        message=f"블러 σ={sigma}: {'원본 복사본에서 고정 기준' if sigma == 0 else '동일 블러0 기준 PNG에서'} 사진 {index:,}/{len(plan['samples']):,}장 생성·확인 중")
            path = _image_path(root, sigma, sample)
            unblurred = _image_path(root, 0, sample)
            expected = {k: sample[k] for k in ("id", "label", "source_class", "source_id", "source_group", "split", "canonical", "copy_index")}
            expected.update(path=str(path), unblurred_path=str(unblurred))
            if sigma != 0:
                expected.update(unblurred_sha256=base_rows[sample["id"]]["byte_sha256"],
                                unblurred_pixel_sha256=base_rows[sample["id"]]["pixel_sha256"])
            if sample["id"] in previous:
                row = previous[sample["id"]]
                if any(row.get(k) != v for k, v in expected.items()) or not path.is_file() or file_sha256(path) != row.get("byte_sha256"):
                    raise ValueError("이전 생성 사진 또는 진행 기록이 변경되었습니다: " + sample["id"])
                with Image.open(path) as image:
                    if image.mode != "L" or image.format != "PNG" or image.size != (policy["image_size"], policy["image_size"]) or _pixel_sha(np.asarray(image)) != row.get("pixel_sha256"):
                        raise ValueError("이전 생성 사진의 픽셀/형식이 변경되었습니다.")
                if sigma == 0 and (row.get("unblurred_sha256") != row["byte_sha256"] or row.get("unblurred_pixel_sha256") != row["pixel_sha256"]):
                    raise ValueError("블러0 사진의 원본 대응 해시가 다릅니다.")
            else:
                if sigma == 0:
                    raw = sample_pixels(by_source[sample["source_id"]], sample, policy["image_size"])
                else:
                    if file_sha256(unblurred) != expected["unblurred_sha256"]:
                        raise ValueError("블러 입력인 블러0 기준 PNG의 바이트 해시가 달라졌습니다.")
                    with Image.open(unblurred) as image:
                        if image.mode != "L" or image.format != "PNG" or image.size != (policy["image_size"], policy["image_size"]):
                            raise ValueError("블러0 기준 PNG의 형식이 다릅니다.")
                        raw = np.asarray(image, dtype=np.uint8).copy()
                raw_pixel_sha = _pixel_sha(raw)
                if sigma != 0 and raw_pixel_sha != expected["unblurred_pixel_sha256"]:
                    raise ValueError("현재 블러의 입력 사진이 블러0의 동일 생성 계획과 다릅니다.")
                pixels = gaussian_blur_pixels(raw, sigma)
                row = {**expected, "byte_sha256": _save_png(path, pixels), "pixel_sha256": _pixel_sha(pixels)}
                if sigma == 0:
                    row.update(unblurred_sha256=row["byte_sha256"], unblurred_pixel_sha256=raw_pixel_sha)
            rows.append(row)
            if time.monotonic() - last_flush >= 2:
                _atomic_json(partial_path, {**binding, "rows": rows})
                last_flush = time.monotonic()
    finally:
        # Only complete PNGs appear here; a pause resumes from these records.
        if rows:
            _atomic_json(partial_path, {**binding, "rows": rows})
        _resized_source.cache_clear()
    splits = {split: [r for r in rows if r["split"] == split] for split in SPLITS}
    assert_lineage_disjoint(splits)
    manifest = _sealed({**binding, "ready": True, "total": len(rows), "counts": _counts(rows),
                        "split_counts": {split: _counts(values) for split, values in splits.items()},
                        "canonical_counts": {split: _counts([r for r in values if r["canonical"]]) for split, values in splits.items()},
                        "splits": splits, "folder": str(stage_folder),
                        "files_stored": len(rows), "source_original_total": len(inventory["records"]),
                        "input_audit": _input_audit(rows, sigma)}, "manifest_sha256")
    _atomic_json(destination, manifest)
    partial_path.unlink(missing_ok=True)
    result = load_condition(root, sigma, stop_check=stop_check, progress=progress)
    notify.emit(force=True, sigma=sigma, data_phase="stage_ready", done=len(rows), total=len(rows),
                data_counts=result["counts"], data_split_counts=result["split_counts"],
                message=f"블러 σ={sigma}: 실제 PNG {len(rows):,}장 저장·분할·해시 확인 완료")
    return result


def load_condition(root, sigma, *, verify_files=True, stop_check=None, progress=None):
    root = _plain(root, must_exist=True)
    manifest = _read(_condition_path(root, sigma))
    _verify_seal(manifest, "manifest_sha256")
    inventory, plan = _read(_under(root, "work/data/source_inventory.json")), _read(_under(root, "work/data/fixed_plan.json"))
    _verify_seal(inventory, "source_copy_manifest_sha256")
    _verify_seal(plan, "plan_sha256")
    if any(manifest.get(k) != v for k, v in _binding(inventory, plan, sigma).items()) or manifest.get("ready") is not True:
        raise ValueError("단계 생성 명세가 고정 원본·계획과 다릅니다.")
    splits = manifest.get("splits")
    if not isinstance(splits, dict) or set(splits) != set(SPLITS):
        raise ValueError("단계별 학습·검증·시험 명세가 없습니다.")
    rows = [row for split in SPLITS for row in splits[split]]
    if len(rows) != len(plan["samples"]) or manifest.get("total") != len(rows) or manifest.get("counts") != _counts(rows):
        raise ValueError("단계별 사진 수가 고정 계획과 다릅니다.")
    planned = {row["id"]: row for row in plan["samples"]}
    if len({r["id"] for r in rows}) != len(rows) or set(planned) != {r["id"] for r in rows}:
        raise ValueError("단계별 사진 식별자가 고정 계획과 다릅니다.")
    assert_lineage_disjoint(splits)
    if sigma == 0:
        baseline_rows = {row["id"]: row for row in rows}
    else:
        baseline = _read(_condition_path(root, 0))
        _verify_seal(baseline, "manifest_sha256")
        if any(baseline.get(k) != v for k, v in _binding(inventory, plan, 0).items()):
            raise ValueError("블러0 원본 대응 명세가 현재 생성 계획과 다릅니다.")
        baseline_rows = {row["id"]: row for values in baseline["splits"].values() for row in values}
        if set(baseline_rows) != set(planned):
            raise ValueError("블러0 원본 대응 사진 목록이 다릅니다.")
    expected_paths = set()
    notify = _Progress(progress, stop_check)
    processed = 0
    for split in SPLITS:
        if manifest.get("split_counts", {}).get(split) != _counts(splits[split]):
            raise ValueError("분할별 집계가 실제 목록과 다릅니다.")
        for row in splits[split]:
            notify.emit(sigma=sigma, data_phase="stage_verification", done=processed, total=len(rows),
                        message=f"블러 σ={sigma}: 저장 PNG·원본 대응 해시 확인 중")
            processed += 1
            sample = planned[row["id"]]
            if row.get("split") != split or any(row.get(k) != sample.get(k) for k in ("label", "source_id", "source_group", "source_class", "canonical", "copy_index")):
                raise ValueError("단계별 사진의 원본 계보 또는 분할이 다릅니다.")
            path, raw_path = _image_path(root, sigma, sample), _image_path(root, 0, sample)
            if row.get("path") != str(path) or row.get("unblurred_path") != str(raw_path):
                raise ValueError("단계별 사진 경로가 고정 위치와 다릅니다.")
            baseline_row = baseline_rows[row["id"]]
            if row.get("unblurred_sha256") != baseline_row.get("byte_sha256") or row.get("unblurred_pixel_sha256") != baseline_row.get("pixel_sha256"):
                raise ValueError("블러0 대응 사진의 해시 연결이 다릅니다.")
            expected_paths.add(str(path))
            if verify_files:
                if not path.is_file() or file_sha256(path) != row.get("byte_sha256"):
                    raise ValueError("단계별 실제 PNG가 없거나 변경되었습니다: " + str(path))
                with Image.open(path) as image:
                    if image.mode != "L" or image.format != "PNG" or image.size != (manifest["image_size"], manifest["image_size"]):
                        raise ValueError("실제 입력 PNG의 형식/크기가 다릅니다.")
                    if _pixel_sha(np.asarray(image)) != row.get("pixel_sha256"):
                        raise ValueError("실제 입력 PNG의 픽셀 해시가 다릅니다.")
                if not raw_path.is_file() or (sigma != 0 and file_sha256(raw_path) != row["unblurred_sha256"]):
                    raise ValueError("대응하는 블러0 원본 PNG가 없거나 변경되었습니다.")
    if verify_files:
        found = _png_files(_under(root, manifest["folder"]))
        if found != expected_paths:
            raise ValueError("단계 폴더의 실제 PNG 목록과 명세가 다릅니다.")
    return manifest
