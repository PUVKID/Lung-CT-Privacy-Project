"""Windows-safe atomic PyTorch checkpoint commits.

A unique staged file is fully closed before atomic replacement. Retry only
transient sharing/permission failures. Never delete the last committed file
or switch to non-atomic in-place writes on an open destination.
"""
from __future__ import annotations
import os
from pathlib import Path
import secrets
import shutil
import tempfile
import time
import warnings

_TRANSIENT_WINERRORS = {5, 32, 33}  # ACCESS_DENIED, SHARING_VIOLATION, LOCK_VIOLATION


class CheckpointSaveError(OSError):
    """A fully serialized checkpoint could not be published atomically."""


def _transient(exc):
    if isinstance(exc, PermissionError):
        return True
    return os.name == "nt" and getattr(exc, "winerror", None) in _TRANSIENT_WINERRORS


def replace_with_retry(source, destination, *, timeout=12.0, sleep=time.sleep, replace=None):
    """Atomically replace; retry temporary Windows file locks with bounded backoff."""
    source, destination = Path(source), Path(destination)
    replace = os.replace if replace is None else replace
    started = time.monotonic()
    attempt = 0
    while True:
        try:
            replace(source, destination)
            return attempt
        except OSError as exc:
            if not _transient(exc) or time.monotonic() - started >= timeout:
                raise
            delay = min(0.08 * (1.5 ** min(attempt, 8)), 0.65,
                        max(0.0, timeout - (time.monotonic() - started)))
            if delay <= 0:
                raise
            sleep(delay)
            attempt += 1


def _unique_stage(destination):
    """Same filesystem/directory guarantees os.replace is atomic."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix="." + destination.stem + "-",
                                      suffix="-" + secrets.token_hex(5) + ".tmp",
                                      dir=destination.parent)
    os.close(descriptor)
    return Path(name)


def atomic_torch_save(destination, value, *, timeout=12.0):
    """Serialize, close, then replace. Failed *publish* leaves recoverable staged bytes."""
    import torch
    destination = Path(destination)
    temporary = _unique_stage(destination)
    serialized = False
    try:
        with temporary.open("wb") as output:
            torch.save(value, output)
            output.flush()
            os.fsync(output.fileno())
        # Output handle is now closed, including on Windows.
        serialized = True
        replace_with_retry(temporary, destination, timeout=timeout)
    except BaseException as exc:
        if not serialized:
            temporary.unlink(missing_ok=True)  # Incomplete archive must never be used.
        if isinstance(exc, OSError) and serialized:
            raise CheckpointSaveError(
                f"체크포인트 원자적 교체 실패: {destination}; "
                f"완전히 저장된 임시 파일 보존: {temporary}; "
                f"원인: {exc}. 폴더 권한/Windows 백신·파일 점유를 확인하세요."
            ) from exc
        raise
    return destination


def best_effort_alias(snapshot, alias, *, timeout=3.0):
    """Mirror an immutable committed snapshot to the legacy name.

    Alias failure does NOT invalidate an already durable committed snapshot.
    Reader always prefers the latest valid immutable snapshot on restart.
    """
    snapshot, alias = Path(snapshot), Path(alias)
    temporary = _unique_stage(alias)
    try:
        # Same-volume hard links avoid copying a large ResNet50 checkpoint
        # twice every epoch. On FAT/network shares, fall back to a byte copy.
        temporary.unlink()
        try:
            os.link(snapshot, temporary)
        except OSError:
            with snapshot.open("rb") as source, temporary.open("wb") as output:
                shutil.copyfileobj(source, output, length=8 * 1024 * 1024)
                output.flush()
                os.fsync(output.fileno())
        replace_with_retry(temporary, alias, timeout=timeout)
        return True
    except OSError as exc:
        warnings.warn(
            f"Windows가 호환용 파일 {alias} 갱신을 막았습니다 ({exc}). "
            f"학습은 보존된 스냅샷 {snapshot.name}에서 정상 재개할 수 있습니다.",
            RuntimeWarning, stacklevel=2,
        )
        return False
    finally:
        # Even with a locked alias we have an independent, fully committed snapshot.
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def committed_snapshot_path(directory, epoch):
    directory = Path(directory)
    return directory / f"decoder_committed_epoch_{int(epoch):04d}_{secrets.token_hex(6)}.pt"


def committed_snapshots(directory):
    """Newest epochs first; never accept temp or incomplete files as commits."""
    return sorted(Path(directory).glob("decoder_committed_epoch_????_*.pt"),
                  key=lambda p: (int(p.name[24:28]), p.stat().st_mtime_ns), reverse=True)


def prune_committed_snapshots(directory, *, keep=3):
    """Keep 3 recent immutable commits; failure to prune is non-fatal."""
    if keep < 2:
        raise ValueError("최소 2개 스냅샷을 보존해야 합니다.")
    for old in committed_snapshots(directory)[keep:]:
        try:
            old.unlink()
        except OSError:
            # Open files on Windows can remain locked for antivirus/reader scans.
            pass


def classifier_snapshot_path(directory, epoch):
    return Path(directory) / f"classifier_committed_epoch_{int(epoch):04d}_{secrets.token_hex(6)}.pt"


def classifier_snapshots(directory):
    prefix = "classifier_committed_epoch_"
    files = Path(directory).glob("classifier_committed_epoch_????_*.pt")
    return sorted(files, key=lambda p: (int(p.name[len(prefix):len(prefix)+4]), p.stat().st_mtime_ns), reverse=True)


def prune_classifier_snapshots(directory, *, keep=3):
    if keep < 2:
        raise ValueError("마지막 두 classifier 커밋은 반드시 보존합니다.")
    for path in classifier_snapshots(directory)[keep:]:
        try:
            path.unlink()
        except OSError:
            pass
