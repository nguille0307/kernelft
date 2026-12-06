"""Immutable mathematical baseline captured before the Qt frontend was added."""

from hashlib import sha256

import numpy as np

from kernelft.domain.filters import FILTER_SPEC_BY_NAME
from kernelft.domain.operations import (
    FilterOperation,
    KernelOperation,
    MaskFilterOperation,
    ToneOperation,
    ZoneFilterOperation,
    freeze_filter_parameters,
)
from kernelft.domain.selections import PackedMask
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


def _digest(image: np.ndarray) -> str:
    return sha256(image.tobytes()).hexdigest()


def test_pre_qt_processing_hashes_remain_exact():
    processor = OpenCVImageProcessor()
    y, x = np.indices((37, 53))
    source = np.stack(
        ((x * 11 + y * 3) % 256, (x * 5 + y * 17) % 256, (x * 23 + y * 7) % 256),
        axis=2,
    ).astype(np.uint8)

    blur = FilterOperation(
        "Blur", freeze_filter_parameters(FILTER_SPEC_BY_NAME["Blur"].defaults)
    ).apply(source, source, processor)
    tone = ToneOperation(
        red=1.15, green=0.85, blue=1.05, brightness=12.0, contrast=1.1
    ).apply(source, source, processor)
    sharpen = KernelOperation(
        ((0.0, -1.0, 0.0), (-1.0, 5.0, -1.0), (0.0, -1.0, 0.0)),
        0.7, 1.1, 0.9, 1.0, 5.0, 1.05,
    ).apply(source, source, processor)
    zone = ZoneFilterOperation(
        "Scharr", frozenset({(0, 0), (1, 2), (2, 1)}), 3,
        freeze_filter_parameters(FILTER_SPEC_BY_NAME["Scharr"].defaults),
    ).apply(source, source, processor)
    mask = np.zeros(source.shape[:2], dtype=bool)
    mask[4:29, 7:41] = (x[4:29, 7:41] + y[4:29, 7:41]) % 3 == 0
    masked = MaskFilterOperation(
        "Median Blur", PackedMask.from_array(mask),
        freeze_filter_parameters(FILTER_SPEC_BY_NAME["Median Blur"].defaults),
    ).apply(source, source, processor)

    assert source.shape == (37, 53, 3)
    assert source.dtype == np.uint8
    assert _digest(source) == "6b1c87bb33af55d0e0887951c7256f84868c3317ec472bece9c15f0df5054d0d"
    assert _digest(blur) == "559c00f30d7beaaeb6edbb33212643c429b28fb3cb337aaff07197f9f370c0e9"
    assert _digest(tone) == "d97549b76a76208e4c423c1d1e2fbf46dbbf5b3dff1fadb8eb60c99df18fe237"
    assert _digest(sharpen) == "673cd3b6d104749785ffe3df2ec07733ccacb9f56aa68d8d19d16fd521ab229d"
    assert _digest(zone) == "4ba998c4e6b90258a7dc498e90f393036e4a784ef20ada2a157426083e5bf203"
    assert _digest(masked) == "e8cc937908c666c42e5b0ca62371686935935102509bb41c02bfbaa8a67e2bec"
