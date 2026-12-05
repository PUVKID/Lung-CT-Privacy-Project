"""No adaptive pooling autograd ops under strict CUDA determinism."""
from pathlib import Path
import unittest
from unittest import mock
import torch
from torch import nn
from src.model import CloudResNet, deterministic_spatial_summary
from torchvision.models import resnet50

class DeterministicPoolingTests(unittest.TestCase):
    def test_no_adaptive_pooling_called_in_head(self):
        backbone=resnet50(weights=None)
        cloud=CloudResNet(backbone,'conv1')
        self.assertEqual(cloud.head[0].in_features,4096)
        with mock.patch.object(torch.nn.functional,'adaptive_max_pool2d',side_effect=AssertionError('forbidden max pool')), \
             mock.patch.object(torch.nn.functional,'adaptive_avg_pool2d',side_effect=AssertionError('forbidden avg pool')):
            x=torch.randn(2,2048,4,4,requires_grad=True)
            pooled=deterministic_spatial_summary(x)
            self.assertEqual(tuple(pooled.shape),(2,4096))
            out=cloud.head(pooled).sum()
            out.backward()
            self.assertTrue(torch.isfinite(x.grad).all())
    def test_source_excludes_adaptive_pool_autograd_and_preserves_strict_mode(self):
        source=(Path(__file__).resolve().parents[1]/'src/model.py').read_text('utf-8')
        self.assertNotIn('torch.nn.functional.adaptive_max_pool2d(x, 1)',source)
        self.assertNotIn('self.avgpool(x).flatten(1)',source)
        config=(Path(__file__).resolve().parents[1]/'src/training.py').read_text('utf-8')
        self.assertIn('torch.use_deterministic_algorithms(True)',config)

if __name__=='__main__':unittest.main()


def test_decoder_backward_both_exposures_cpu_smoke():
    """The CUDA preflight's decoder loss graph is CPU-testable too."""
    from tools.preflight_cuda import _verify_decoder_backward
    torch.set_num_threads(2)
    images = torch.rand(2, 3, 64, 64)
    packet = torch.rand(2, 64, 32, 32)
    # Avoid CUDA requirement solely for this CPU shape/gradient unit test.
    with mock.patch.object(nn.Module, 'cuda', lambda self: self):
        _verify_decoder_backward(images, images, 'blurred_image', image_size=64)
        _verify_decoder_backward(packet, images, 'split_feature', image_size=64)


def test_preflight_uses_actual_training_size_and_tests_both_reconstruction_paths():
    source = (Path(__file__).resolve().parents[1]/'tools/preflight_cuda.py').read_text('utf-8')
    assert "image_size = int(cfg['image_size'])" in source
    assert 'image_size != 512 or microbatch != 2' in source
    assert "'blurred_image'" in source and "'split_feature'" in source
    assert 'test_image_size' in source
    assert '96, 96' not in source


def test_monolithic_and_split_streams_have_same_4096d_head_input():
    from src.model import SplitResNet50
    torch.set_num_threads(2)
    for boundary in ('conv1', 'stem', 'layer1'):
        model = SplitResNet50(pretrained=False, sigma=0, regime='full_finetune', split_boundary=boundary).eval()
        imgs = torch.rand(2,3,64,64)
        with torch.no_grad():
            continuous = model.forward(imgs)
            reference = model.monolithic_forward(imgs)
        assert continuous.shape == reference.shape == (2,)
        assert torch.allclose(continuous, reference, rtol=1e-6, atol=1e-6)
