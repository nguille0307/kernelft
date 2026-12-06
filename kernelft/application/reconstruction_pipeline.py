"""Execute a reviewed 8B plan with the existing warm InstructIR sessions."""
from __future__ import annotations

import time
from threading import Event

import cv2
import numpy as np

from kernelft.infrastructure.instructir import MAX_PIXELS, ReconstructionCancelled


MODEL_PROMPTS = {
    "denoise": "Remove the noise from this photo.",
    "deblur": "Sharpen this blurry photo.",
    "dehaze": "Remove the haze from this photo.",
    "derain": "Remove the rain streaks from this photo.",
    "brighten": "Increase the illumination of this dark photo.",
    "enhance": "Enhance the colors and contrast of this photo.",
    "super_resolution": "Improve the resolution and details of this image.",
}


def execute_plan(runtime, image_bgr: np.ndarray, plan: dict, *,
                 cancel: Event | None = None, token_limit: int = 200
                 ) -> tuple[np.ndarray, list[dict]]:
    """Return a new raster and step records; never mutate the document image."""
    if plan.get("status") != "ready" or plan.get("scope") != "whole":
        raise ValueError("This instruction needs a whole-image restoration plan")
    actions = plan.get("actions")
    if not isinstance(actions, list) or not actions or len(actions) > 4:
        raise ValueError("No executable restoration actions")
    if plan.get("scale") not in {1, 2}:
        raise ValueError("Only original size or explicit 2× export is supported")
    if image_bgr.dtype != np.uint8 or image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
        raise ValueError("Input must be a uint8 BGR image")
    h, w = image_bgr.shape[:2]
    if plan["scale"] == 2 and h * w * 4 > MAX_PIXELS:
        raise ValueError("2× output exceeds the current 2 MP model limit")
    current = image_bgr.copy()
    records: list[dict] = []
    for action in actions + (["bicubic_x2", "super_resolution"] if plan["scale"] == 2 else []):
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        before = current
        if action == "bicubic_x2":
            started = time.perf_counter()
            current = cv2.resize(before, (before.shape[1] * 2, before.shape[0] * 2),
                                 interpolation=cv2.INTER_CUBIC)
            duration = time.perf_counter() - started
        else:
            if action not in MODEL_PROMPTS:
                raise ValueError("Unsupported restoration action")
            current, timing = runtime.restore(before, MODEL_PROMPTS[action],
                                              cancel=cancel, token_limit=token_limit)
            if current.shape != before.shape:
                raise ValueError("InstructIR unexpectedly changed image dimensions")
            duration = float(timing["network_total_s"])
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        records.append({"action": action, "seconds": round(duration, 3),
                        "width": int(current.shape[1]), "height": int(current.shape[0])})
    return current, records
