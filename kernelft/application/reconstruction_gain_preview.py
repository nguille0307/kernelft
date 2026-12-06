"""Pixel-exact composition for the experimental MIRAGE photometric preview.

The suggestion is a UI starting point, never a hidden mandatory correction.
RGB values are stored-image values, not physical RAW exposure values.
"""
from __future__ import annotations

from enum import Enum
from math import isfinite

import numpy as np


MAX_GAIN_EV = 2.1


class PhotometricTask(str, Enum):
    KEEP = "keep"
    DENOISE = "denoise"
    BRIGHTEN = "brighten"
    BOTH = "both"


def gain_from_ev(ev: float) -> float:
    if isinstance(ev, bool) or not isfinite(ev) or not 0 <= ev <= MAX_GAIN_EV:
        raise ValueError("RGB gain must be between 0 and 2.1 EV")
    return 2.0 ** ev


def compose_photometric_preview(
    original: np.ndarray,
    denoised: np.ndarray,
    task: PhotometricTask,
    gain_ev: float,
) -> np.ndarray:
    """Return a new RGB uint8 raster; preserve the source and model output."""
    if not isinstance(task, PhotometricTask):
        raise ValueError("unsupported photometric task")
    gain = gain_from_ev(gain_ev)
    if original.dtype != np.uint8 or original.ndim != 3 or original.shape[2] != 3 or not original.size:
        raise ValueError("original must be nonempty uint8 RGB")
    if denoised.shape != original.shape or not np.issubdtype(denoised.dtype, np.floating):
        raise ValueError("denoised must be float RGB at original dimensions")
    if not np.isfinite(denoised).all():
        raise ValueError("denoised contains nonfinite pixels")
    if task == PhotometricTask.KEEP:
        return original.copy()
    base = original.astype(np.float32) / 255 if task == PhotometricTask.BRIGHTEN else denoised
    if task in (PhotometricTask.BRIGHTEN, PhotometricTask.BOTH):
        base = base * gain
    return np.rint(np.clip(base, 0, 1) * 255).astype(np.uint8)
