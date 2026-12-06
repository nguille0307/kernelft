"""Research planner contracts; authored examples are not an independent benchmark."""
from __future__ import annotations

from threading import Event

import numpy as np
import pytest

from tools.reconstruction_phase0_execute import execute_plan
from tools.reconstruction_phase0_planner import plan_instruction


@pytest.mark.parametrize("prompt,status,tasks,scale", [
    ("remove noise", "ready", ("denoise",), 1),
    ("remove the noise from this photo", "ready", ("denoise",), 1),
    ("denoise this image", "ready", ("denoise",), 1),
    ("clean the grain", "ready", ("denoise",), 1),
    ("quita el ruido", "ready", ("denoise",), 1),
    ("elimina el grano de esta foto", "ready", ("denoise",), 1),
    ("unblur it", "ready", ("deblur",), 1),
    ("sharpen this blurry photo", "ready", ("deblur",), 1),
    ("remove the blur", "ready", ("deblur",), 1),
    ("quita el desenfoque", "ready", ("deblur",), 1),
    ("enfoca esta imagen", "ready", ("deblur",), 1),
    ("remove fog", "ready", ("dehaze",), 1),
    ("quita la niebla", "ready", ("dehaze",), 1),
    ("remove rain", "ready", ("derain",), 1),
    ("elimina la lluvia", "ready", ("derain",), 1),
    ("brighten this image", "ready", ("brighten",), 1),
    ("aclara esta foto", "ready", ("brighten",), 1),
    ("put more light", "ready", ("brighten",), 1),
    ("enhance the image", "ready", ("enhance",), 1),
    ("enhance the colors", "ready", ("enhance",), 1),
    ("remove noise and blur", "ready", ("denoise", "deblur"), 1),
    ("remove the noise and blur from this photo", "ready", ("denoise", "deblur"), 1),
    ("unblur it and reduce the noise", "ready", ("deblur", "denoise"), 1),
    ("denoise and enhance the image", "ready", ("denoise", "enhance"), 1),
    ("quita el ruido y lo borroso", "ready", ("denoise", "deblur"), 1),
    ("quita el desenfoque y luego quita el ruido", "ready", ("deblur", "denoise"), 1),
    ("remove haze, then brighten", "ready", ("dehaze", "brighten"), 1),
    ("clean the noise and blur to improve resolution", "ready", ("denoise", "deblur", "bicubic_x2", "super_resolution"), 2),
    ("mejora la resolucion quitando el ruido y el desenfoque", "ready", ("denoise", "deblur", "bicubic_x2", "super_resolution"), 2),
    ("remove the noise and export at 2x", "ready", ("denoise", "bicubic_x2", "super_resolution"), 2),
    ("sharpen this blurry photo and upscale 2x", "ready", ("deblur", "bicubic_x2", "super_resolution"), 2),
    ("make it high resolution", "needs_detail", ("bicubic_x2", "super_resolution"), 2),
    ("upgrade it high to resolution", "needs_detail", ("bicubic_x2", "super_resolution"), 2),
    ("improve the resolution", "needs_detail", ("bicubic_x2", "super_resolution"), 2),
    ("denoise the background", "needs_selection", ("denoise",), 1),
    ("remove blur from the background", "needs_selection", ("deblur",), 1),
    ("quita ruido del fondo", "needs_selection", ("denoise",), 1),
    ("remove the noise from this selection", "needs_selection", ("denoise",), 1),
    ("remove noise but preserve blur", "ambiguous", (), 1),
    ("do not denoise; only sharpen this photo", "ambiguous", (), 1),
    ("no quites ruido", "ambiguous", (), 1),
    ("make this photo 2K", "ambiguous", (), 1),
    ("remove the object from this image", "unsupported", (), 1),
    ("delete the person", "unsupported", (), 1),
    ("run python and denoise", "unsupported", (), 1),
    ("denoise https://example.com/photo", "unsupported", (), 1),
    ("upscale 4x", "unsupported", (), 4),
    ("make it nicer", "ambiguous", (), 1),
    ("remove noise from background and upscale 2x", "ambiguous", (), 2),
])
def test_plan_contract(prompt, status, tasks, scale):
    plan = plan_instruction(prompt)
    assert plan.status == status, prompt
    assert tuple(step.task for step in plan.steps) == tasks, prompt
    assert plan.output_scale == scale, prompt


class _FakeRuntime:
    def __init__(self):
        self.calls: list[str] = []

    def restore(self, image, prompt, *, cancel=None):
        self.calls.append(prompt)
        return np.clip(image.astype(np.int16) + 3, 0, 255).astype(np.uint8), {"network_total_s": .01}


def test_ordered_execution_preserves_input_and_uses_one_runtime():
    image = np.full((16, 20, 3), 10, dtype=np.uint8)
    runtime = _FakeRuntime()
    plan = plan_instruction("remove noise and blur")
    result, records = execute_plan(runtime, image, plan)
    assert len(runtime.calls) == 2
    assert [row["task"] for row in records] == ["denoise", "deblur"]
    assert np.all(result == 16) and np.all(image == 10)


def test_x2_execution_increases_pixels_then_refines():
    image = np.full((16, 20, 3), 10, dtype=np.uint8)
    plan = plan_instruction("remove noise and upscale 2x")
    result, records = execute_plan(_FakeRuntime(), image, plan)
    assert result.shape == (32, 40, 3)
    assert [row["task"] for row in records] == ["denoise", "bicubic_x2", "super_resolution"]
    assert np.all(result == 16) and np.all(image == 10)


def test_region_preserves_every_pixel_outside_selection():
    image = np.full((16, 20, 3), 10, dtype=np.uint8)
    mask = np.zeros(image.shape[:2], dtype=np.bool_)
    mask[4:8, 5:9] = True
    plan = plan_instruction("denoise the background", has_selection=True)
    result, _ = execute_plan(_FakeRuntime(), image, plan, selection=mask)
    assert np.all(result[mask] == 13)
    assert np.array_equal(result[~mask], image[~mask])


def test_ambiguous_or_cancelled_plan_never_returns_partial_result():
    image = np.full((16, 20, 3), 10, dtype=np.uint8)
    with pytest.raises(ValueError):
        execute_plan(_FakeRuntime(), image, plan_instruction("make it high resolution"))
    cancel = Event()
    cancel.set()
    with pytest.raises(RuntimeError, match="cancelled"):
        execute_plan(_FakeRuntime(), image, plan_instruction("remove noise and blur"), cancel=cancel)
    assert np.all(image == 10)
