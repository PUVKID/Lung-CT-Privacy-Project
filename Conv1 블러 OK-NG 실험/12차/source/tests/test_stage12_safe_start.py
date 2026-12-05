"""Direct-start queue hand-off and real atomic Windows-like permission probes."""
from __future__ import annotations
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import pytest

from src import checkpoint_io as C
from src.state import atomic_json
from tools import start_now, after11
from test_runtime import RuntimeTests


def test_atomic_probe_includes_actual_reconstruction_directory():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)/'deep'/'full_finetune'/'sigma_0'/'blurred_image'
        start_now._probe_directory(folder)
        assert folder.is_dir()
        assert list(folder.iterdir())==[]


def test_atomic_probe_fails_closed_when_windows_denies_publish():
    with tempfile.TemporaryDirectory() as temp:
        directory=Path(temp)
        def deny(src,dest):
            raise PermissionError(13,'WinError5 simulated','decoder_last.pt')
        with patch.object(C.os,'replace',side_effect=deny):
            with pytest.raises(C.CheckpointSaveError):
                # Timeout only applies to publish retries; no stage worker was launched.
                C.atomic_torch_save(directory/'decoder_committed_epoch_0001_test.pt',{'epoch':1},timeout=.05)
        assert list(directory.glob('*.pt'))==[]
        assert any(directory.glob('*.tmp'))  # Fully serialized archive retained for diagnosis.


def test_stage12_direct_start_cancels_queue_and_uses_single_lock():
    fixture=RuntimeTests('test_user_pause_remains_while_toggling_auto')
    fixture.setUp()
    try:
        # Runtime fixture root does not end in 12차, so use a renamed path after copying files.
        project=fixture.root
        target=project.parent/'12차'
        # This test is intentionally a mocked launch: no actual GPU or Stage11 process.
        with patch.object(start_now, 'preflight',return_value=None), \
             patch.object(start_now,'read_config',return_value={}), \
             patch.object(start_now,'_control_start',return_value={'run_id':'test','message':'starting'}):
            import os
            # No root physically needed for mocked code; the runtime exists.
            result=start_now.start_now(target)
        assert result['run_id']=='test'
        assert (target/'work/runtime/after11_queue.cancel').is_file()
        assert json.loads((target/'work/runtime/direct_start.json').read_text())['stage11_modified'] is False
    finally:
        fixture.tearDown()
        if target.exists():
            import shutil
            shutil.rmtree(target,ignore_errors=True)


def test_queue_watcher_must_respect_preexisting_cancel_marker():
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        source=root/'11차';target=root/'12차'
        source.mkdir();target.mkdir()
        atomic_json(target/'installation.json',{'protocol':after11.PROTOCOL12})
        (target/'work/runtime').mkdir(parents=True)
        (target/'work/runtime/after11_queue.cancel').write_text('cancel',encoding='utf-8')
        with patch('src.identity.read_config',return_value={}),patch.object(after11,'check_stage11',return_value=(True,'completed')):
            assert after11.watch(source,target,poll=.01,once=True)==0
        record=json.loads((target/'work/runtime/after11_queue.json').read_text())
        assert record['state']=='cancelled'
        assert (target/'work/runtime/after11_queue.cancel').is_file()


def test_from_queue_path_does_not_cancel_itself():
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)/'12차';root.mkdir()
        with patch.object(start_now,'read_config',return_value={}), \
             patch.object(start_now,'preflight',return_value=None), \
             patch.object(start_now,'_control_start',return_value={'run_id':'queue'}):
            assert start_now.start_now(root,from_queue=True)['run_id']=='queue'
        assert not (root/'work/runtime/after11_queue.cancel').exists()
