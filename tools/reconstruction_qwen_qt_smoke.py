"""Exercise both real preview paths, model switching, Stop and undo history."""
from __future__ import annotations

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import time

import numpy as np

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow


def wait(app, predicate, seconds=120):
    deadline = time.monotonic() + seconds
    while not predicate() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.02)
    app.processEvents()
    if not predicate():
        raise TimeoutError("Qt reconstruction did not finish")


def main() -> None:
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    rng = np.random.default_rng(20260928)
    x = np.linspace(35, 115, 64, dtype=np.float32)[None, :, None]
    image = np.clip(x + rng.normal(0, 18, (64, 64, 3)), 0, 255).astype(np.uint8)
    document = controller.accept_loaded(Path("qwen-qt-smoke.png"), image)
    window._present_document(Path("qwen-qt-smoke.png"), document)
    window._show_page("reconstruction")
    coordinator = window.reconstruction_coordinator
    try:
        window.reconstruction_view.model_selector.setCurrentIndex(1)
        wait(app, lambda: not coordinator.busy)
        assert coordinator.runtime is not None and coordinator.planner is None
        runtime = coordinator.runtime
        original_prompts = ("Remove noise from this photo.", "Brighten this dark photo.")
        original_results = []
        for prompt in original_prompts:
            window.reconstruction_view.prompt.setPlainText(prompt)
            assert coordinator.request("preview", prompt)
            wait(app, lambda: not coordinator.busy)
            original_results.append(window.reconstruction_view._result.copy())
        original_delta = float(np.abs(np.subtract(*original_results, dtype=np.int16)).mean())
        original_input_deltas = [float(np.abs(np.subtract(result, image, dtype=np.int16)).mean())
                                 for result in original_results]
        assert original_delta > 0, "Original mode returned identical previews for different prompts"
        assert all(delta > 1 for delta in original_input_deltas), original_input_deltas

        window.reconstruction_view.model_selector.setCurrentIndex(2)
        wait(app, lambda: not coordinator.busy)
        if coordinator.runtime is not runtime or coordinator.planner is None:
            raise AssertionError(window.reconstruction_view.message.text())
        planner = coordinator.planner
        qwen_results = []
        qwen_plans = []
        for prompt in ("Remove noise from this photo.", "Remove noise and increase the lighting."):
            window.reconstruction_view.prompt.setPlainText(prompt)
            assert coordinator.request("preview", prompt)
            wait(app, lambda: not coordinator.busy)
            assert window.reconstruction_view._result is not None
            qwen_results.append(window.reconstruction_view._result.copy())
            qwen_plans.append([row["action"] for row in window.reconstruction_view._metadata["steps"]])
        assert qwen_plans == [["denoise"], ["denoise", "brighten"]], qwen_plans
        qwen_delta = float(np.abs(np.subtract(*qwen_results, dtype=np.int16)).mean())
        qwen_input_deltas = [float(np.abs(np.subtract(result, image, dtype=np.int16)).mean())
                             for result in qwen_results]
        assert qwen_delta > 0, "Planner mode returned identical previews for changed prompts"
        assert all(delta > 1 for delta in qwen_input_deltas), qwen_input_deltas
        assert planner.process.poll() is None, "Planner did not persist across previews"
        planner_process = planner.process
        prompt = "Remove noise and increase the lighting."
        assert coordinator.request("apply", prompt)
        assert document.state.operation_count == 1
        assert document.current.shape == image.shape
        document.undo()
        np.testing.assert_array_equal(document.current, image)
        document.redo()
        assert coordinator.select_model("instructir-7d")
        assert coordinator.runtime is runtime and coordinator.planner is None
        assert planner_process.poll() is not None, "Switching modes left Qwen running"
        window.reconstruction_view.model_selector.setCurrentIndex(1)
        window.reconstruction_view.model_selector.setCurrentIndex(2)
        wait(app, lambda: not coordinator.busy)
        assert coordinator.planner is not None and coordinator.planner.process.poll() is None
        second_planner_process = coordinator.planner.process
        window.reconstruction_view.model_selector.setCurrentIndex(0)
        assert second_planner_process.poll() is not None, "Inference off left Qwen running"
        assert coordinator.runtime is None and coordinator.planner is None
        window.reconstruction_view.model_selector.setCurrentIndex(1)
        wait(app, lambda: not coordinator.busy)
        assert coordinator.runtime is not None
        window.reconstruction_view.cancel_button.click()
        assert coordinator.runtime is None and coordinator.active_model_id is None
        assert window.reconstruction_view.model_selector.currentIndex() == 0
        assert coordinator.select_model(None)
        print({"original_prompt_delta": original_delta,
               "original_input_deltas": original_input_deltas,
               "planner_prompt_delta": qwen_delta,
               "planner_input_deltas": qwen_input_deltas,
               "planner_plans": qwen_plans,
               "steps": window.reconstruction_view._history_after.shape,
               "history": document.state.operation_count,
               "planner_kept_loaded_during_previews": True,
               "planner_closed_on_switch": planner_process.poll() is not None,
               "planner_closed_on_off": second_planner_process.poll() is not None,
               "stop_unloaded_visual": coordinator.runtime is None})
    finally:
        window.close()
        coordinator.close()


if __name__ == "__main__":
    main()
