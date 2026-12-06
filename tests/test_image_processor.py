import numpy as np
import pytest

from kernelft.infrastructure.image_processor import OpenCVImageProcessor


def test_all_filters_keep_bgr_shape_and_uint8():
    processor = OpenCVImageProcessor()
    image = np.random.default_rng(4).integers(0, 256, (31, 29, 3), dtype=np.uint8)
    for name in processor.filter_names:
        before = image.copy()
        result = processor.apply_filter(image, name)
        assert result.shape == image.shape
        assert result.dtype == np.uint8
        np.testing.assert_array_equal(image, before)
    assert {"Gabor", "Scharr"} <= set(processor.filter_names)


def test_all_filter_defaults_validate_and_parameters_change_results():
    processor = OpenCVImageProcessor()
    image = np.random.default_rng(9).integers(0, 256, (65, 63, 3), dtype=np.uint8)
    for spec in processor.filter_specs:
        assert spec.normalize() == dict(spec.defaults)
    subtle = processor.apply_filter(image, "Blur", {"radius": 1})
    aggressive = processor.apply_filter(image, "Blur", {"radius": 12, "sigma_x": 10, "sigma_y": 10})
    assert not np.array_equal(subtle, aggressive)
    horizontal = processor.apply_filter(image, "Gabor", {"theta": 0})
    vertical = processor.apply_filter(image, "Gabor", {"theta": 90})
    assert not np.array_equal(horizontal, vertical)


@pytest.mark.parametrize(
    ("name", "parameters"),
    [
        ("Blur", {"radius": 0}),
        ("Blur", {"sigma_x": float("nan")}),
        ("Bilateral Filter", {"diameter": 2}),
        ("Edge Detection", {"low_threshold": 100, "high_threshold": 50}),
        ("Grayscale", {"red": 0, "green": 0, "blue": 0}),
        ("Gabor", {"kernel_size": 20}),
        ("Scharr", {"direction": "Diagonal"}),
    ],
)
def test_filter_parameters_reject_unsafe_values(name, parameters):
    image = np.zeros((31, 31, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        OpenCVImageProcessor().apply_filter(image, name, parameters)


def test_tone_lut_matches_previous_float_formula_within_one_level():
    processor = OpenCVImageProcessor()
    image = np.random.default_rng(12).integers(0, 256, (80, 70, 3), dtype=np.uint8)
    red, green, blue, brightness, contrast = 1.27, 0.73, 1.61, -18.5, 1.32
    work = image.astype(np.float32).copy()
    work[:, :, 0] *= blue
    work[:, :, 1] *= green
    work[:, :, 2] *= red
    expected = np.clip(work * contrast + brightness, 0, 255).astype(np.uint8)
    actual = processor.apply_tone(image, red, green, blue, brightness, contrast)
    assert np.max(np.abs(actual.astype(np.int16) - expected.astype(np.int16))) <= 1


def test_zone_filter_and_kernel_are_safe_on_small_images():
    processor = OpenCVImageProcessor()
    image = np.full((9, 7, 3), 100, dtype=np.uint8)
    zoned = processor.apply_filter_to_cells(image, frozenset({(0, 0), (2, 2)}), 3, "Blur")
    kernel = processor.apply_kernel(
        zoned, ((0, -1, 0), (-1, 5, -1), (0, -1, 0)), 0.8,
        1.0, 1.0, 1.0, 0.0, 1.0,
    )
    assert kernel.shape == image.shape
    assert kernel.dtype == np.uint8


def test_zone_filter_uses_the_selected_filter_parameters():
    processor = OpenCVImageProcessor()
    image = np.random.default_rng(33).integers(0, 256, (90, 90, 3), dtype=np.uint8)
    light = processor.apply_filter_to_cells(
        image, frozenset({(1, 1)}), 3, "Blur", {"radius": 1}
    )
    heavy = processor.apply_filter_to_cells(
        image, frozenset({(1, 1)}), 3, "Blur", {"radius": 15, "sigma_x": 12, "sigma_y": 12}
    )
    assert not np.array_equal(light, heavy)
