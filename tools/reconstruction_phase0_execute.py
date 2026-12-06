"""Offline executor for a reviewed Phase-0 plan; not used by the application."""
from __future__ import annotations

from threading import Event

import cv2
import numpy as np

from tools.reconstruction_phase0_planner import Plan


def execute_plan(runtime, image_bgr: np.ndarray, plan: Plan, *,
                 selection: np.ndarray | None = None,
                 cancel: Event | None = None) -> tuple[np.ndarray, list[dict]]:
    """Run ordered passes with one warm runtime and no mutation of the input.

    A regional selection applies to restoration steps only. Pixel dimensions
    change only at the explicit bicubic step, followed by the model's learned
    super-resolution refinement. All intermediate results stay local until the
    complete plan succeeds.
    """
    if plan.status != "ready" or not plan.steps:
        raise ValueError("The plan is not executable")
    if image_bgr.dtype != np.uint8 or image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
        raise ValueError("Input must be a uint8 BGR image")
    if plan.scope != "whole_image":
        if (selection is None or selection.dtype != np.bool_
                or selection.shape != image_bgr.shape[:2] or not selection.any()):
            raise ValueError("A nonempty selection matching the input is required")
        if plan.output_scale != 1:
            raise ValueError("Regional upscaling is not defined")
    elif selection is not None:
        raise ValueError("Selection supplied to a whole-image plan")
    current = image_bgr.copy()
    records: list[dict] = []
    for index, step in enumerate(plan.steps, 1):
        if cancel is not None and cancel.is_set():
            raise RuntimeError("Plan cancelled before step")
        before = current
        if step.task == "bicubic_x2":
            h, w = before.shape[:2]
            current = cv2.resize(before, (2 * w, 2 * h), interpolation=cv2.INTER_CUBIC)
            timing = {"network_total_s": 0.0}
        else:
            restored, timing = runtime.restore(before, step.model_prompt, cancel=cancel)
            if restored.shape != before.shape:
                raise ValueError("InstructIR changed dimensions unexpectedly")
            if selection is None:
                current = restored
            else:
                current = before.copy()
                current[selection] = restored[selection]
        if cancel is not None and cancel.is_set():
            raise RuntimeError("Plan cancelled after step")
        records.append({
            "step": index, "task": step.task,
            "input_dimensions": [before.shape[1], before.shape[0]],
            "output_dimensions": [current.shape[1], current.shape[0]],
            "model_s": float(timing["network_total_s"]),
        })
    return current, records
