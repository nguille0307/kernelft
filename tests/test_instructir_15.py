"""The 1.5 reconstruction path must preserve image state and revision safety."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import gc
import time
import weakref

import numpy as np
import pytest
from PySide6.QtWidgets import QFileDialog

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.instructir import InstructIRFiles, InstructIRRuntime
from kernelft.infrastructure.instructir_wordpiece import BertWordPiece
from kernelft.infrastructure.inference_stop import InferenceStop
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views.reconstruction_view import ReconstructionView


class FakeInstructIR:
    def __init__(self):
        self.calls = []

    def restore(self, image, prompt, *, cancel=None, token_limit=200):
        self.calls.append(prompt)
        assert token_limit in {100, 200, 300, 400}
        assert cancel is None or not cancel.is_set()
        return np.minimum(image.astype(np.uint16) + 10, 255).astype(np.uint8), {
            "text_s": 0.001, "visual_s": 0.1, "network_total_s": 0.101,
        }


def _wait(app, predicate):
    deadline = time.perf_counter() + 5
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(0.005)
    app.processEvents()
    assert predicate()


def test_free_text_preview_reused_on_apply_and_recorded_in_history(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    original = np.full((512, 768, 3), 80, np.uint8)
    path = tmp_path / "original.png"
    document = controller.accept_loaded(path, original)
    window._present_document(path, document)
    window._show_page("reconstruction")
    fake = FakeInstructIR()
    coordinator = window.reconstruction_coordinator
    assert coordinator is not None
    coordinator.runtime = fake
    window.reconstruction_view.set_model_status(True, "TEST MODEL")
    prompt = "Remove the grain, but preserve the warm colors."
    window.reconstruction_view.prompt.setPlainText(prompt)
    assert coordinator.request("preview", prompt)
    _wait(app, lambda: window.reconstruction_view._result is not None)
    assert document.state.operation_count == 0
    np.testing.assert_array_equal(document.current, original)
    assert coordinator.request("preview", prompt)
    assert fake.calls == [prompt]
    assert "no new model run" in window.reconstruction_view.message.text()
    assert coordinator.request("apply", prompt)
    assert fake.calls == [prompt]
    assert document.state.operation_count == 1
    assert document.operations[0].prompt == prompt
    assert not hasattr(document.operations[0], "runtime")
    np.testing.assert_array_equal(document.current, original + 10)
    np.testing.assert_array_equal(document.source, original)
    document.undo()
    np.testing.assert_array_equal(document.current, original)
    document.redo()
    np.testing.assert_array_equal(document.current, original + 10)
    runtime_reference = weakref.ref(fake)
    coordinator.active_model_id = "instructir-7d"
    coordinator.select_model(None)
    del fake
    gc.collect()
    assert runtime_reference() is None
    document.undo()
    document.redo()
    np.testing.assert_array_equal(document.current, original + 10)
    window.close()


def test_changed_image_discards_worker_result(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.zeros((32, 32, 3), np.uint8)
    document = controller.accept_loaded(tmp_path / "a.png", image)
    window._present_document(tmp_path / "a.png", document)
    coordinator = window.reconstruction_coordinator
    assert coordinator is not None
    coordinator.runtime = FakeInstructIR()
    errors = []
    coordinator.failed.connect(errors.append)
    assert coordinator.request("apply", "Remove noise")
    controller.accept_loaded(tmp_path / "b.png", image)
    _wait(app, lambda: not coordinator.busy)
    assert errors and "changed" in errors[0]
    assert document.state.operation_count == 0
    window.close()


def test_ambiguous_and_unsupported_requests_do_not_run_visual_model(tmp_path):
    create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.zeros((32, 32, 3), np.uint8)
    document = controller.accept_loaded(tmp_path / "a.png", image)
    window._present_document(tmp_path / "a.png", document)
    coordinator = window.reconstruction_coordinator
    assert coordinator is not None
    runtime = FakeInstructIR()
    coordinator.runtime = runtime
    messages = []
    coordinator.failed.connect(messages.append)
    for prompt in ("Make it high resolution.", "Denoise the background.",
                   "Denoise the photo and remove the person.",
                   "Add more light and add a dog."):
        assert not coordinator.request("apply", prompt)
    assert len(messages) == 4
    assert runtime.calls == []
    assert document.state.operation_count == 0
    window.close()


def test_original_model_cannot_silently_claim_pixel_upscaling(tmp_path):
    create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.zeros((32, 32, 3), np.uint8)
    document = controller.accept_loaded(tmp_path / "a.png", image)
    window._present_document(tmp_path / "a.png", document)
    coordinator = window.reconstruction_coordinator
    runtime = FakeInstructIR()
    coordinator.runtime = runtime
    errors = []
    coordinator.failed.connect(errors.append)
    assert not coordinator.request("preview", "Remove noise and upscale 2x")
    assert "Qwen3-8B" in errors[-1]
    assert not runtime.calls
    window.close()


def test_repeated_prompts_chain_on_latest_image_and_history_compares_last_step(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.full((32, 32, 3), 40, np.uint8)
    path = tmp_path / "a.png"
    document = controller.accept_loaded(path, image)
    window._present_document(path, document)
    window._show_page("reconstruction")
    runtime = FakeInstructIR()
    coordinator = window.reconstruction_coordinator
    coordinator.runtime = runtime
    window.reconstruction_view.set_model_status(True, "TEST MODEL")
    prompt = "Sharpen this blurry image"
    window.reconstruction_view.prompt.setPlainText(prompt)

    assert coordinator.request("apply", prompt)
    _wait(app, lambda: document.state.operation_count == 1)
    assert window._current_page == "reconstruction"
    np.testing.assert_array_equal(document.current, image + 10)

    assert coordinator.request("apply", prompt)
    _wait(app, lambda: document.state.operation_count == 2)
    assert runtime.calls == [prompt, prompt]
    np.testing.assert_array_equal(document.current, image + 20)
    view = window.reconstruction_view
    np.testing.assert_array_equal(view._history_before, image + 10)
    np.testing.assert_array_equal(view._history_after, image + 20)
    view.history_button.click()
    assert view._history_dialog is not None and view._history_dialog.isVisible()
    assert view._history_before_view.source_size == (32, 32)
    assert view._history_after_view.source_size == (32, 32)
    view._history_dialog.close()

    view.undo_button.click()
    _wait(app, lambda: document.cursor == 1)
    np.testing.assert_array_equal(document.current, image + 10)
    view.redo_button.click()
    _wait(app, lambda: document.cursor == 2)
    np.testing.assert_array_equal(document.current, image + 20)

    second_prompt = "Sharpen this blurry image and reduce noise"
    view.prompt.setPlainText(second_prompt)
    assert coordinator.request("apply", second_prompt)
    _wait(app, lambda: document.state.operation_count == 3)
    assert runtime.calls == [prompt, prompt, second_prompt]
    np.testing.assert_array_equal(document.current, image + 30)
    np.testing.assert_array_equal(view._history_before, image + 20)
    np.testing.assert_array_equal(view._history_after, image + 30)
    window.close()


def test_unrecognized_artifact_is_rejected_before_onnx_load(tmp_path):
    for name in ("instructir-dynamic.onnx", "bge-micro.onnx", "bge-tokenizer.json",
                 "instructir-7d-lm-head.npz"):
        (tmp_path / name).write_bytes(b"not a trusted model")
    with pytest.raises(ValueError, match="Unrecognized model file"):
        InstructIRFiles.from_directory(tmp_path).verify()


def test_bundled_artifacts_and_instruction_limit():
    files = InstructIRFiles.bundled()
    files.verify()
    runtime = InstructIRRuntime.__new__(InstructIRRuntime)
    runtime.tokenizer = BertWordPiece(files.tokenizer)
    assert len(runtime.token_ids("Remove noise", 100)[0]) >= 4
    prompt = "noise " * 199
    assert len(runtime.token_ids(prompt, 300)[0]) == 201  # [CLS] and [SEP] count.
    with pytest.raises(ValueError, match="200 tokens"):
        runtime.token_ids(prompt, 200)
    with pytest.raises(ValueError, match="100, 200, 300 or 400"):
        runtime.token_ids("Remove noise", 500)


def test_real_onnx_sessions_stay_loaded_across_restorations():
    runtime = InstructIRRuntime(InstructIRFiles.bundled(), threads=2)
    assert runtime.visual.get_session_options().enable_cpu_mem_arena is False
    visual, language = runtime.visual, runtime.language
    image = np.random.default_rng(19).integers(0, 256, (32, 32, 3), np.uint8)
    first, _ = runtime.restore(image, "Remove noise")
    second, _ = runtime.restore(image, "Remove noise")
    assert runtime.visual is visual and runtime.language is language
    np.testing.assert_array_equal(first, second)


def test_stop_token_terminates_running_onnx_options():
    stop = InferenceStop()
    options = stop.run_options()
    assert not options.terminate
    stop.set()
    assert options.terminate
    assert stop.run_options() is options


def test_preview_counter_and_difference_show_actual_pixel_change(tmp_path):
    create_application([])
    view = ReconstructionView()
    original = np.zeros((16, 16, 3), np.uint8)
    view.set_document(tmp_path / "original.png", original)
    view.prompt.setPlainText("Remove noise")
    runtime = InstructIRRuntime.__new__(InstructIRRuntime)
    runtime.tokenizer = BertWordPiece(InstructIRFiles.bundled().tokenizer)
    assert f"{len(runtime.token_ids('Remove noise')[0])}/200" in view.token_limit_label.text()
    view.show_preview(np.full_like(original, 10), {"prompt": "Remove noise"})
    assert "mean 10.0/255" in view.comparison_stats.text()
    view.compare.setCurrentIndex(2)
    np.testing.assert_array_equal(view._difference, np.full_like(original, 80))
    view.show_preview(original.copy(), {"prompt": "Remove noise"})
    assert "almost no pixels" in view.message.text()
    np.testing.assert_array_equal(view._difference, np.zeros_like(original))
    view.set_token_limit(100)
    assert "/100" in view.token_limit_label.text()
    assert view._result is None
    assert view.compare.currentIndex() == 0
    view.set_model_status(True, "TEST")
    view.prompt.setPlainText("noise " * 199)
    assert "201/100" in view.token_limit_label.text()
    assert not view.preview_button.isEnabled()
    view.close()


def test_preview_export_cannot_replace_source(tmp_path, monkeypatch):
    create_application([])
    view = ReconstructionView()
    source = tmp_path / "original.png"
    source.write_bytes(b"source must remain unchanged")
    image = np.full((16, 16, 3), 90, np.uint8)
    view.set_document(source, image)
    view.show_preview(image + 1, {"prompt": "Remove noise"})
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args: (str(source), "PNG (*.png)"))
    view._export()
    assert source.read_bytes() == b"source must remain unchanged"
    assert "source image is preserved" in view.message.text()
    view.close()


def test_cancelled_inference_never_enters_history(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.zeros((32, 32, 3), np.uint8)
    document = controller.accept_loaded(tmp_path / "a.png", image)
    window._present_document(tmp_path / "a.png", document)

    class SlowFake(FakeInstructIR):
        def restore(self, image, prompt, *, cancel=None, token_limit=200):
            time.sleep(.05)
            return super().restore(image, prompt, cancel=None, token_limit=token_limit)

    coordinator = window.reconstruction_coordinator
    assert coordinator is not None
    coordinator.runtime = SlowFake()
    assert coordinator.request("apply", "Remove noise")
    coordinator.cancel()
    _wait(app, lambda: not coordinator.busy)
    assert document.state.operation_count == 0
    window.close()


def test_changed_token_limit_discards_running_result(tmp_path):
    app = create_application([])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    image = np.zeros((32, 32, 3), np.uint8)
    document = controller.accept_loaded(tmp_path / "a.png", image)
    window._present_document(tmp_path / "a.png", document)

    class SlowFake(FakeInstructIR):
        def restore(self, image, prompt, *, cancel=None, token_limit=200):
            time.sleep(.05)
            return super().restore(image, prompt, cancel=cancel, token_limit=token_limit)

    coordinator = window.reconstruction_coordinator
    coordinator.runtime = SlowFake()
    assert coordinator.request("apply", "Remove noise")
    coordinator.configure_token_limit(300)
    _wait(app, lambda: not coordinator.busy)
    assert document.state.operation_count == 0
    window.close()
