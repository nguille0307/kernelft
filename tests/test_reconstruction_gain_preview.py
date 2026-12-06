import numpy as np
import pytest

from kernelft.application.reconstruction_gain_preview import (
    PhotometricTask,
    compose_photometric_preview,
    gain_from_ev,
)


def test_one_inference_can_supply_distinct_manual_gain_previews_without_mutation():
    original = np.array([[[32, 64, 96], [100, 200, 255]]], dtype=np.uint8)
    denoised = np.array([[[0.125, 0.25, 0.375], [0.4, 0.8, 1.0]]], dtype=np.float32)
    original_before, denoised_before = original.copy(), denoised.copy()
    low = compose_photometric_preview(original, denoised, PhotometricTask.BOTH, 0.0)
    high = compose_photometric_preview(original, denoised, PhotometricTask.BOTH, 1.0)
    assert np.array_equal(low[0, 0], [32, 64, 96])
    assert np.array_equal(high[0, 0], [64, 128, 191])
    assert np.array_equal(high[0, 1], [204, 255, 255])
    assert np.array_equal(original, original_before)
    assert np.array_equal(denoised, denoised_before)


def test_keep_is_bit_exact_and_brighten_preserves_noise_source():
    original = np.array([[[1, 9, 251]]], dtype=np.uint8)
    denoised = np.zeros((1, 1, 3), dtype=np.float32)
    kept = compose_photometric_preview(original, denoised, PhotometricTask.KEEP, 2.1)
    bright = compose_photometric_preview(original, denoised, PhotometricTask.BRIGHTEN, 1.0)
    assert np.array_equal(kept, original) and not np.shares_memory(kept, original)
    assert np.array_equal(bright, [[[2, 18, 255]]])


@pytest.mark.parametrize("ev", [-0.01, 2.11, float("nan"), float("inf"), True])
def test_invalid_manual_gain_rejected(ev):
    with pytest.raises(ValueError):
        gain_from_ev(ev)


def test_invalid_model_output_rejected():
    original = np.zeros((1, 1, 3), dtype=np.uint8)
    denoised = np.full((1, 1, 3), np.nan, dtype=np.float32)
    with pytest.raises(ValueError):
        compose_photometric_preview(original, denoised, PhotometricTask.BOTH, 1.0)
