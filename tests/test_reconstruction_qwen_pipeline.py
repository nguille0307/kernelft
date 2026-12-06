"""The local planner must never bypass review or mutate the document on failure."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
import time
from kernelft.infrastructure.instructir import ReconstructionCancelled

from kernelft.application.reconstruction_pipeline import execute_plan
from kernelft.infrastructure.reconstruction_planner import QwenPlanner, SYSTEM
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


class FakeVisual:
    def __init__(self):
        self.prompts = []

    def restore(self, image, prompt, *, cancel=None, token_limit=200):
        self.prompts.append(prompt)
        return np.minimum(image.astype(np.uint16) + 5, 255).astype(np.uint8), {
            "network_total_s": .01,
        }


def test_persistent_planner_protocol_matches_evaluated_system_prompt():
    from pathlib import Path
    lab = Path(".tmp-model-lab-language/system4.txt")
    if lab.is_file():
        assert SYSTEM == lab.read_text(encoding="utf-8-sig").strip()


def test_rejected_plan_never_calls_visual_model():
    planner = QwenPlanner.__new__(QwenPlanner)
    planner.start = lambda cancel=None: None
    planner._complete = lambda prompt, cancel: {
        "actions": ["enhance"], "scope": "whole", "scale": 1, "status": "ready",
    }
    with pytest.raises(ValueError, match="no image change"):
        planner.plan("Remove noise, then sharpen the blur.")


def test_ordered_passes_use_each_previous_output():
    visual = FakeVisual()
    original = np.full((16, 16, 3), 40, np.uint8)
    result, records = execute_plan(visual, original, {
        "actions": ["denoise", "deblur"], "scope": "whole", "scale": 1,
        "status": "ready",
    })
    assert len(visual.prompts) == 2
    np.testing.assert_array_equal(result, original + 10)
    np.testing.assert_array_equal(original, np.full_like(original, 40))
    assert [row["action"] for row in records] == ["denoise", "deblur"]


def test_x2_preview_has_real_dimensions_and_is_not_applied(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    original = np.full((32, 32, 3), 40, np.uint8)
    document = controller.accept_loaded(tmp_path / "source.png", original)
    window._present_document(tmp_path / "source.png", document)
    window._show_page("reconstruction")
    coordinator = window.reconstruction_coordinator
    visual = FakeVisual()

    class FakePlanner:
        def plan(self, request, *, cancel=None):
            return {"actions": ["denoise"], "scope": "whole", "scale": 2,
                    "status": "ready"}, .01

        def close(self):
            pass

    coordinator.runtime = visual
    coordinator.planner = FakePlanner()
    coordinator.active_model_id = "instructir-7d-qwen8"
    window.reconstruction_view.set_model_status(True, "TEST")
    prompt = "Remove noise and upscale 2x"
    assert coordinator.request("apply", prompt)
    deadline = time.perf_counter() + 5
    while window.reconstruction_view._result is None and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.005)
    app.processEvents()
    assert window.reconstruction_view._result is not None
    assert window.reconstruction_view._result.shape == (64, 64, 3)
    assert not window.reconstruction_view.apply_button.isEnabled()
    assert document.state.operation_count == 0
    np.testing.assert_array_equal(document.current, original)
    assert [row["action"] for row in window.reconstruction_view._metadata["steps"]] == [
        "denoise", "bicubic_x2", "super_resolution"]
    window.close()


def test_guard_checks_scale_against_request():
    from kernelft.application.reconstruction_plan_guard import review_candidate
    assert not review_candidate("Remove noise.", {
        "actions": ["denoise"], "scope": "whole", "scale": 2, "status": "ready",
    }).executable
    assert not review_candidate("Remove noise and upscale 2x.", {
        "actions": ["denoise"], "scope": "whole", "scale": 1, "status": "ready",
    }).executable


def test_stop_planner_discards_pending_change(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.full((32, 32, 3), 40, np.uint8)
    document = controller.accept_loaded(tmp_path / "source.png", image)
    window._present_document(tmp_path / "source.png", document)
    coordinator = window.reconstruction_coordinator

    class WaitingPlanner:
        closed = False

        def plan(self, request, *, cancel=None):
            while not cancel.is_set():
                time.sleep(.005)
            raise ReconstructionCancelled()

        def close(self):
            self.closed = True

    planner = WaitingPlanner()
    coordinator.runtime = FakeVisual()
    coordinator.planner = planner
    coordinator.active_model_id = "instructir-7d-qwen8"
    assert coordinator.request("apply", "Remove noise")
    coordinator.cancel()
    deadline = time.perf_counter() + 5
    while coordinator.busy and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.005)
    app.processEvents()
    assert not coordinator.busy
    assert planner.closed
    assert coordinator.runtime is None
    assert coordinator.planner is None
    assert coordinator.active_model_id is None
    assert window.reconstruction_view.model_selector.currentIndex() == 0
    assert document.state.operation_count == 0
    window.close()


def test_stop_and_off_unload_idle_models_without_reloading(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.full((32, 32, 3), 40, np.uint8)
    document = controller.accept_loaded(tmp_path / "source.png", image)
    window._present_document(tmp_path / "source.png", document)
    coordinator = window.reconstruction_coordinator

    class FakePlanner:
        closed = False

        def close(self):
            self.closed = True

    first_runtime = FakeVisual()
    first_planner = FakePlanner()
    coordinator.runtime = first_runtime
    coordinator.planner = first_planner
    coordinator.active_model_id = "instructir-7d-qwen8"
    window.reconstruction_view.model_selector.setCurrentIndex(2)
    window.reconstruction_view.set_model_status(True, "TEST")
    window.reconstruction_view.model_selector.setCurrentIndex(1)
    app.processEvents()
    assert first_planner.closed
    assert coordinator.runtime is first_runtime
    assert coordinator.planner is None
    assert coordinator.active_model_id == "instructir-7d"
    coordinator.cancel()  # Stop is enabled even while idle.
    assert coordinator.runtime is None
    assert coordinator.active_model_id is None
    assert window.reconstruction_view.model_selector.currentIndex() == 0
    assert not window.reconstruction_view.cancel_button.isEnabled()

    second_runtime = FakeVisual()
    coordinator.runtime = second_runtime
    coordinator.active_model_id = "instructir-7d"
    assert coordinator.select_model(None)
    assert coordinator.runtime is None
    assert coordinator.active_model_id is None
    window.close()


def test_run_preview_corrects_enhace_before_either_text_path(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.full((32, 32, 3), 40, np.uint8)
    document = controller.accept_loaded(tmp_path / "source.png", image)
    window._present_document(tmp_path / "source.png", document)
    window._show_page("reconstruction")
    coordinator = window.reconstruction_coordinator
    view = window.reconstruction_view
    visual = FakeVisual()
    coordinator.runtime = visual
    coordinator.active_model_id = "instructir-7d"
    view.model_selector.setCurrentIndex(1)
    view.set_model_status(True, "TEST")
    raw = "can you enhace the photo, take care of the image."
    corrected = "can you enhance the photo, take care of the image."
    view.prompt.setPlainText(raw)
    assert view.preview_button.isEnabled()
    view.preview_button.click()
    deadline = time.perf_counter() + 5
    while coordinator.busy and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.005)
    app.processEvents()
    assert visual.prompts == [corrected]
    assert view.compare.currentText() == "Preview"
    assert view._metadata["interpreted_prompt"] == corrected
    assert "Interpreted as:" in view.message.text()
    np.testing.assert_array_equal(view._result, image + 5)

    class FakePlanner:
        request = None

        def plan(self, request, *, cancel=None):
            self.request = request
            return {"actions": ["enhance"], "scope": "whole", "scale": 1,
                    "status": "ready"}, .01

        def close(self):
            pass

    planner = FakePlanner()
    coordinator.planner = planner
    coordinator.active_model_id = "instructir-7d-qwen8"
    coordinator._preview = None
    view.model_selector.setCurrentIndex(2)
    view.set_model_status(True, "TEST")
    assert view.preview_button.isEnabled()
    view.preview_button.click()
    deadline = time.perf_counter() + 5
    while coordinator.busy and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.005)
    app.processEvents()
    assert planner.request == corrected
    assert view._metadata["steps"][0]["action"] == "enhance"
    assert view.compare.currentText() == "Preview"
    np.testing.assert_array_equal(view._result, image + 5)
    window.close()
