"""Regression tests for 11차 WinError 5 while writing decoder_last.pt."""
from __future__ import annotations
import os
from pathlib import Path
import tempfile
import warnings
from unittest.mock import patch

import torch
from src import checkpoint_io as C
from src import reconstruction as R
from test_reconstruction_evidence import TinyConvPacket, make_pairs


def test_unique_temp_and_bounded_retry():
    with tempfile.TemporaryDirectory() as t:
        path = Path(t) / 'decoder_last.pt'
        C.atomic_torch_save(path, {'epoch': 1, 'n': torch.tensor([7])})
        original_replace = os.replace
        attempts = []
        def briefly_locked(source, dest):
            attempts.append(Path(dest).name)
            if Path(dest) == path and len(attempts) <= 3:
                raise PermissionError(13, 'simulated Windows access denied', str(dest))
            return original_replace(source, dest)
        with patch.object(C.os, 'replace', side_effect=briefly_locked):
            C.atomic_torch_save(path, {'epoch': 2, 'n': torch.tensor([9])}, timeout=2.)
        assert torch.load(path, weights_only=True)['epoch'] == 2
        assert len(attempts) == 4
        assert not list(path.parent.glob('*.tmp'))


def test_persistent_locked_alias_keeps_immutable_snapshot_and_original_alias():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        alias = root/'decoder_last.pt'
        C.atomic_torch_save(alias, {'epoch': 1})
        snapshot = C.committed_snapshot_path(root, 2)
        C.atomic_torch_save(snapshot, {'epoch': 2})
        original_replace = os.replace
        def permanently_locked(source, dest):
            if Path(dest) == alias:
                raise PermissionError(13, 'simulated Windows access denied', str(dest))
            return original_replace(source, dest)
        with warnings.catch_warnings(record=True) as notes, patch.object(C.os, 'replace', side_effect=permanently_locked):
            warnings.simplefilter('always')
            success = C.best_effort_alias(snapshot, alias, timeout=.09)
        assert success is False
        assert torch.load(alias, weights_only=True)['epoch'] == 1
        assert torch.load(snapshot, weights_only=True)['epoch'] == 2
        assert any('정상 재개' in str(item.message) for item in notes)


def test_real_decoder_resume_after_locked_alias_for_every_epoch():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        model = TinyConvPacket(2)
        splits = make_pairs(root, 2, size=32)
        datasets = {split:R.PairedPNGs(root, [row for row in rows if row['canonical']], 32)
                    for split,rows in splits.items() if split in ('train','validation')}
        budget = {**R.DEFAULT_BUDGET, 'decoder_epochs': 3, 'decoder_min_epochs': 3,
                  'decoder_patience': 100, 'batch_size': 2, 'seed': 20261122}
        binding = {'test': 'windows-access-denied', 'seed': budget['seed']}
        baseline_dir = root/'baseline'
        interrupted_dir = root/'locked'
        baseline_dir.mkdir()
        interrupted_dir.mkdir()
        torch.set_num_threads(2)
        with R.preserve_classifier(model), patch.object(R, 'check_stop_requested', return_value=None):
            baseline, baseline_info = R.fit_decoder(model, datasets['train'], datasets['validation'],
                            'blurred_image', budget, root, baseline_dir, binding)
            baseline_weights = R.tensor_digest(baseline.state_dict())
            alias = interrupted_dir/'decoder_last.pt'
            # First epoch publishes the legacy alias normally.
            R.fit_decoder(model, datasets['train'], datasets['validation'], 'blurred_image',
                          {**budget, 'decoder_epochs':1}, root, interrupted_dir, binding)
            assert torch.load(alias, weights_only=True)['epoch'] == 1
            original_replace = os.replace
            def lock_alias(source, dest):
                if Path(dest) == alias:
                    raise PermissionError(13, 'simulated WinError 5', str(dest))
                return original_replace(source, dest)
            short_alias = lambda s, a, **kw: C.best_effort_alias(s, a, timeout=.04)
            with patch.object(C.os,'replace',side_effect=lock_alias), patch.object(R,'best_effort_alias',side_effect=short_alias):
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore', RuntimeWarning)
                    # Persistent WinError 5 on epoch 2 leaves legacy alias stale.
                    R.fit_decoder(model, datasets['train'], datasets['validation'], 'blurred_image',
                                  {**budget, 'decoder_epochs':2}, root, interrupted_dir, binding)
            assert torch.load(alias, weights_only=True)['epoch'] == 1
            committed = C.committed_snapshots(interrupted_dir)
            assert len(committed) == 2
            assert R._resume_decoder(interrupted_dir, alias, binding, root, torch.device('cpu'))['epoch'] == 2
            replayed, replay_info = R.fit_decoder(model, datasets['train'], datasets['validation'],
                         'blurred_image', budget, root, interrupted_dir, binding)
            assert replay_info['epochs_ran'] == baseline_info['epochs_ran'] == 3
            assert R.tensor_digest(replayed.state_dict()) == baseline_weights
            assert torch.load(alias, weights_only=True)['epoch'] == 3
            assert len(C.committed_snapshots(interrupted_dir)) == 3


def test_unique_temp_prevents_stale_fixed_tmp_collision():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        stale=root/'decoder_last.pt.tmp'
        stale.write_bytes(b'old junk; must not be touched')
        path=root/'decoder_last.pt'
        C.atomic_torch_save(path, {'epoch': 4})
        assert stale.read_bytes() == b'old junk; must not be touched'
        assert torch.load(path, weights_only=True)['epoch'] == 4


def test_classifier_recovers_after_permanently_locked_last_alias():
    """True training, then resume without an accessible last.pt alias."""
    # Name is the actual test class in current fixture; reuse its data generator.
    import importlib
    T = importlib.import_module('src.training')
    from src import checkpoint_io as C
    import test_fixed_training as tests
    fixture_cls = next(v for v in vars(tests).values()
                       if isinstance(v,type) and hasattr(v,'fit') and hasattr(v,'fresh_model')
                       and hasattr(v,'setUp'))
    fixture=fixture_cls('test_actual_three_epochs_and_final_prediction_counts')
    fixture.setUp()
    try:
        base=fixture.fit(fixture.fresh_model(),fixture.root/'clean_model')
        expected=torch.load(fixture.root/'clean_model/last.pt',weights_only=True)
        orig_replace=os.replace
        def lock_last(src,dst):
            if Path(dst).name=='last.pt':
                raise PermissionError(13,'WinError5 simulated: last.pt locked',str(dst))
            return orig_replace(src,dst)
        short_alias=lambda src,alias,**kw:C.best_effort_alias(src,alias,timeout=.035)
        with patch.object(C.os,'replace',side_effect=lock_last),patch.object(T,'best_effort_alias',side_effect=short_alias):
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',RuntimeWarning)
                produced=fixture.fit(fixture.fresh_model(),fixture.root/'locked_model')
        assert produced['epochs_ran']==base['epochs_ran']
        commits=C.classifier_snapshots(fixture.root/'locked_model')
        assert len(commits)==3
        assert not (fixture.root/'locked_model/last.pt').exists()
        assert torch.load(commits[0],weights_only=True)['epoch']==3
        final_model=fixture.fresh_model()
        resumed=fixture.fit(final_model,fixture.root/'locked_model')
        assert resumed['epochs_ran']==3
        assert T.tensor_state_digest(final_model.state_dict())==T.tensor_state_digest(expected['best_model'])
    finally:
        fixture.tearDown()


def test_classifier_locked_best_alias_has_unique_valid_recovery():
    """Permanent best.pt access refusal never discards the committed model."""
    import importlib
    T=importlib.import_module('src.training')
    import test_fixed_training as tests
    fixture_cls=next(v for v in vars(tests).values() if isinstance(v,type)
                     and hasattr(v,'fit') and hasattr(v,'fresh_model') and hasattr(v,'setUp'))
    fixture=fixture_cls('test_actual_three_epochs_and_final_prediction_counts')
    fixture.setUp()
    try:
        original=T._atomic_torch
        def deny_alias_only(path,value):
            if Path(path).name=='best.pt':
                raise C.CheckpointSaveError('simulated NTFS denial')
            return original(path,value)
        with patch.object(T,'_atomic_torch',side_effect=deny_alias_only):
            saved=fixture.fit(fixture.fresh_model(),fixture.root/'locked_best')
        assert saved['best_path'].is_file()
        assert saved['best_path'].name.startswith('best_recovery_epoch_')
        assert torch.load(saved['best_path'],weights_only=True)['epoch']==saved['best_epoch']
        with patch.object(T,'_atomic_torch',side_effect=deny_alias_only):
            resumed=fixture.fit(fixture.fresh_model(),fixture.root/'locked_best')
        assert resumed['best_path'].is_file()
        assert resumed['best_epoch']==saved['best_epoch']
    finally:
        fixture.tearDown()
