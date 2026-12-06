from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import cv2
import pytest

from kernelft.application.document import ImageDocument
from kernelft.application.settings_service import MemorySettingsRepository, SettingsService
from kernelft.domain.models import AiSettings, AppSettings
from kernelft.domain.neural_edge import NeuralEdgeOperation, NeuralEdgeParameters
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.neural_edge import (
    POSTPROCESSING_ID,
    PREPROCESSING_ID,
    NeuralEdgeError,
    NeuralEdgeModelManager,
    OnnxNeuralEdgeRuntime,
    build_rgb_guidance,
    compose_rgb_edges,
)
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.visual_system import AsciiPanel
from kernelft.ui.qt.views import SettingsView
from kernelft.ui.qt.controllers import QtDocumentController


def _contract(digest: str) -> dict[str, object]:
    return {
        "format_version": 1,
        "model_id": "kernelft-neural-edge-small",
        "version": "1.0.0",
        "profile": "neural_edge",
        "model_sha256": digest,
        "input_name": "input_rgb_guidance",
        "output_name": "edge_probability",
        "input_channels": [
            "R", "G", "B", "sobel_rgb", "scharr_rgb", "laplacian_rgb"
        ],
        "color": "RGB",
        "layout": "NCHW",
        "range": [0.0, 1.0],
        "stride": 16,
        "training_patch": 256,
        "recommended_tile": 256,
        "overlap": 64,
        "preprocessing_id": PREPROCESSING_ID,
        "postprocessing_id": POSTPROCESSING_ID,
        "defaults": {"detail": 0.5, "threshold": 0.5, "width": 1},
        "support_threshold": 0.03,
        "parameters": 5_000_000,
    }


def _install(tmp_path: Path):
    source = tmp_path / "candidate.onnx"
    source.write_bytes(b"fake-onnx-for-runtime-injection")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    contract = tmp_path / "candidate.json"
    contract.write_text(json.dumps(_contract(digest)), encoding="utf-8")
    manager = NeuralEdgeModelManager(tmp_path / "models", validate_onnx=False)
    return manager, manager.install(source, contract)


def test_parameters_reject_soft_or_unbounded_product_controls() -> None:
    assert NeuralEdgeParameters(0.25, 0.75, 2).width == 2
    with pytest.raises(ValueError):
        NeuralEdgeParameters(detail=1.1)
    with pytest.raises(ValueError):
        NeuralEdgeParameters(width=4)
    with pytest.raises(ValueError):
        NeuralEdgeParameters.refined(weak_ratio=1.0)
    with pytest.raises(ValueError):
        NeuralEdgeParameters.preset("unknown")


def test_versioned_interpretations_keep_balanced_contract() -> None:
    structural = NeuralEdgeParameters.preset("structural")
    balanced = NeuralEdgeParameters.preset("balanced")
    texture = NeuralEdgeParameters.preset("texture")
    assert balanced == NeuralEdgeParameters.refined()
    assert (structural.threshold, structural.weak_ratio) == (0.90, 0.60)
    assert (balanced.threshold, balanced.weak_ratio) == (0.80, 0.50)
    assert (texture.threshold, texture.weak_ratio) == (0.65, 0.50)
    assert {value.preset_version for value in (structural, balanced, texture)} == {1}


def test_rgb_guidance_detects_an_isoluminant_chromatic_boundary() -> None:
    image = np.zeros((32, 40, 3), np.uint8)
    image[:, :20] = (0, 0, 255)  # RGB red, luminance approximately 54
    image[:, 20:] = (0, 76, 0)  # RGB green, luminance approximately 54
    features, support = build_rgb_guidance(image)
    assert features.shape == (1, 6, 32, 40)
    assert features.dtype == np.float32
    assert np.isfinite(features).all()
    assert float(support[:, 19:21].max()) > 0.9
    assert float(support[:, :12].max()) == pytest.approx(0.0)


def test_compositor_copies_only_original_bgr_pixels_bit_for_bit() -> None:
    image = np.random.default_rng(9).integers(0, 256, (12, 14, 3), dtype=np.uint8)
    probability = np.ones((12, 14), np.float32)
    support = np.zeros((12, 14), np.float32)
    support[6, 7] = 1.0
    output = compose_rgb_edges(
        image,
        probability,
        support,
        NeuralEdgeParameters(detail=1.0, threshold=0.5, width=1),
        support_threshold=0.03,
    )
    selected = np.any(output != 0, axis=2)
    assert selected.sum() == 9  # one-pixel support dilation
    np.testing.assert_array_equal(output[selected], image[selected])
    assert not output[~selected].any()


def test_model_manager_installs_immutable_checksum_addressed_artifact(tmp_path: Path) -> None:
    manager, installed = _install(tmp_path)
    assert installed.directory.name == installed.sha256
    assert manager.resolve(installed.sha256).contract.profile == "neural_edge"
    manager.set_managed_default(installed.sha256)
    assert manager.managed_default_sha256() == installed.sha256
    installed.model_path.write_bytes(b"tampered")
    with pytest.raises(NeuralEdgeError, match="checksum"):
        manager.resolve(installed.sha256)


def test_preparation_reuses_session_but_never_bypasses_inference_integrity(tmp_path, monkeypatch):
    manager, installed = _install(tmp_path)
    resolutions, sessions = [], []
    original_resolve = manager.resolve

    def resolve(digest):
        resolutions.append(digest)
        return original_resolve(digest)

    monkeypatch.setattr(manager, "resolve", resolve)

    def session_factory(path, threads):
        sessions.append((path, threads))
        return object()

    runtime = OnnxNeuralEdgeRuntime(manager, session_factory=session_factory)
    assert runtime.prepare(installed.sha256, threads=1, tile_size=256)[0]
    assert len(resolutions) == 1 and len(sessions) == 1
    assert runtime.prepare(installed.sha256, threads=1, tile_size=256)[0]
    assert len(resolutions) == 2 and len(sessions) == 1
    installed.model_path.write_bytes(b"tampered after readiness")
    with pytest.raises(NeuralEdgeError, match="checksum"):
        runtime.process(np.zeros((9, 13, 3), np.uint8), NeuralEdgeParameters())


def test_tiled_runtime_uses_probability_cache_and_preserves_rgb(tmp_path: Path) -> None:
    manager, installed = _install(tmp_path)

    class Session:
        calls = 0

        def run(self, output_names, feeds):
            assert output_names == ["edge_probability"]
            Session.calls += 1
            batch = feeds["input_rgb_guidance"]
            return [batch[:, 3:6].max(axis=1, keepdims=True)]

    runtime = OnnxNeuralEdgeRuntime(
        manager,
        model_sha256=installed.sha256,
        session_factory=lambda _path, _threads: Session(),
    )
    image = np.zeros((300, 310, 3), np.uint8)
    image[:, 155:] = (50, 120, 230)
    parameters = NeuralEdgeParameters(detail=0.5, threshold=0.25, width=1)
    first = runtime.process(image, parameters)
    calls = Session.calls
    second = runtime.process(image, parameters)
    assert calls > 1  # more than one overlapping tile
    assert Session.calls == calls
    np.testing.assert_array_equal(second, first)
    selected = np.any(first != 0, axis=2)
    np.testing.assert_array_equal(first[selected], image[selected])
    assert not first[~selected].any()


def test_neural_cache_byte_budget_and_session_lru(tmp_path):
    from dataclasses import replace

    manager, installed = _install(tmp_path)
    calls = []
    class Session:
        def run(self, output_names, feeds):
            calls.append(1)
            return [feeds["input_rgb_guidance"][:, 3:6].max(axis=1, keepdims=True)]

    runtime = OnnxNeuralEdgeRuntime(
        manager, model_sha256=installed.sha256,
        session_factory=lambda *_: Session(), cache_bytes=0, session_entries=2,
    )
    image = np.zeros((16, 16, 3), np.uint8)
    first = runtime.probability(image)
    runtime.probability(image)
    assert len(calls) == 2 and not runtime._cache
    runtime._cache_bytes = first[0].nbytes + first[1].nbytes
    runtime.probability(image)
    runtime.probability(image)
    assert len(calls) == 3
    other = image.copy()
    other[:, 8:] = 255
    runtime.probability(other)
    assert len(runtime._cache) == 1
    assert sum(p.nbytes + s.nbytes for p, s in runtime._cache.values()) <= runtime._cache_bytes
    runtime.probability(image)
    assert len(calls) == 5
    original = runtime._session(installed)
    runtime._session(replace(installed, sha256="b" * 64))
    assert runtime._session(installed) is original
    runtime._session(replace(installed, sha256="c" * 64))
    assert list(runtime._sessions) == [installed.sha256, "c" * 64]


def test_forced_neural_checkpoint_makes_redo_independent_of_runtime() -> None:
    source = np.full((8, 9, 3), 77, np.uint8)

    class Runtime:
        active_model_sha256 = "a" * 64
        fail = False

        def process(self, image, parameters, **kwargs):
            if self.fail:
                raise RuntimeError("runtime must not be called by checkpointed redo")
            result = np.zeros_like(image)
            result[:, 4] = image[:, 4]
            return result

    runtime = Runtime()
    operation = NeuralEdgeOperation(
        runtime, "a" * 64, NeuralEdgeParameters(), PREPROCESSING_ID
    )
    document = ImageDocument(source, OpenCVImageProcessor(), checkpoint_interval=10)
    expected = operation.apply(source, source, document.processor)
    document.commit_precomputed(operation, expected, force_checkpoint=True)
    document.undo()
    runtime.fail = True
    document.redo()
    np.testing.assert_array_equal(document.current, expected)


def test_neural_edge_is_an_independent_page_below_shortcuts() -> None:
    application = create_application(["neural-edge-page-test"])
    window = MainWindow()
    window.show()
    application.processEvents()
    navigation = window.findChild(AsciiPanel, "navigation-menu")
    neural_panel = window.findChild(AsciiPanel, "neural-edge-navigation-panel")
    assert navigation is not None and neural_panel is not None
    layout = window.navigation_panel.layout()
    assert layout.indexOf(neural_panel) == layout.indexOf(navigation) + 1
    window.neural_edge_navigation_button.click()
    assert window._current_page == "neural_edge"
    assert window.page_stack.currentWidget() is window.neural_edge_view
    assert not window.neural_edge_view.preview_button.isEnabled()
    window.close()


def test_settings_imports_custom_model_as_draft_and_persists_sha(tmp_path: Path) -> None:
    application = create_application(["neural-edge-settings-model-test"])
    manager, installed = _install(tmp_path)
    repository = MemorySettingsRepository()
    service = SettingsService(repository)
    view = SettingsView(service, model_manager=manager)
    source_model = tmp_path / "candidate.onnx"
    source_contract = tmp_path / "candidate.json"
    assert view.install_neural_edge_model(source_model, source_contract)
    assert view.model_jobs.wait_for_done(10_000)
    application.processEvents()
    assert view.has_pending_changes
    assert view._value_for("ai").model_source == "custom"
    assert view._value_for("ai").model_sha256 == installed.sha256
    assert view.apply_draft()
    assert repository.settings.ai.model_sha256 == installed.sha256
    assert repository.settings.ai.inference_enabled
    view.close()
    application.processEvents()


def test_qt_neural_edge_apply_commits_full_resolution_result(tmp_path: Path) -> None:
    application = create_application(["neural-edge-apply-test"])
    manager, installed = _install(tmp_path)

    class Session:
        def run(self, output_names, feeds):
            batch = feeds["input_rgb_guidance"]
            return [batch[:, 3:6].max(axis=1, keepdims=True)]

    runtime = OnnxNeuralEdgeRuntime(
        manager,
        model_sha256=installed.sha256,
        session_factory=lambda _path, _threads: Session(),
    )
    settings = AppSettings(ai=AiSettings(
        inference_enabled=True,
        preferred_model_id=installed.contract.model_id,
        model_source="custom",
        model_sha256=installed.sha256,
    ))
    service = SettingsService(MemorySettingsRepository(settings))
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.zeros((80, 96, 3), np.uint8)
    source[:, 48:] = (33, 122, 241)
    document = controller.accept_loaded(Path("edge-source.png"), source)
    window = MainWindow(
        controller,
        settings_service=service,
        neural_edge_runtime=runtime,
        neural_edge_model_manager=manager,
    )
    window._present_document(Path("edge-source.png"), document)
    window._show_page("neural_edge")
    assert window.neural_edge_coordinator.wait_for_done(10_000)
    application.processEvents()
    assert window.neural_edge_view.apply_button.isEnabled()
    window._neural_apply_requested(NeuralEdgeParameters(0.5, 0.25, 1))
    assert window.neural_edge_coordinator.wait_for_done(10_000)
    application.processEvents()
    application.processEvents()
    assert document.cursor == 1
    assert window._current_page == "editor"
    selected = np.any(document.current != 0, axis=2)
    np.testing.assert_array_equal(document.current[selected], source[selected])
    assert not document.current[~selected].any()
    window.close()


def test_refined_compositor_matches_approved_study_and_preserves_rgb():
    from tools.neural_edge_refinement_study import thin_response, mask_from
    image = np.random.default_rng(78).integers(0, 256, (71, 83, 3), dtype=np.uint8)
    probability = np.random.default_rng(91).random((71, 83), dtype=np.float32)
    _, base = build_rgb_guidance(image)
    support = cv2.dilate((base >= .03).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    thin = mask_from(thin_response(image, probability) * support, .8, min_length=1)
    for width in (1, 3, 5):
        mask = cv2.dilate(thin.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width, width))) > 0
        expected = np.zeros_like(image)
        expected[mask] = image[mask]
        actual = compose_rgb_edges(image, probability, base,
                                   NeuralEdgeParameters.refined(width=width), support_threshold=.03)
        np.testing.assert_array_equal(actual, expected)
    blank = compose_rgb_edges(image, np.zeros_like(probability), base,
                              NeuralEdgeParameters.refined(threshold=0), support_threshold=.03)
    assert not blank.any()


def test_balanced_is_pixel_identical_to_original_thin_v2_values():
    image = np.random.default_rng(240).integers(0, 256, (67, 79, 3), dtype=np.uint8)
    probability = np.random.default_rng(241).random((67, 79), dtype=np.float32)
    _, support = build_rgb_guidance(image)
    previous = NeuralEdgeParameters(0.0, 0.8, 1, "thin-v2")
    np.testing.assert_array_equal(
        compose_rgb_edges(image, probability, support, previous, support_threshold=.03),
        compose_rgb_edges(
            image, probability, support, NeuralEdgeParameters.preset("balanced"),
            support_threshold=.03,
        ),
    )


def test_refined_preview_apply_share_512_cache_and_honor_cached_cancellation(tmp_path):
    from threading import Event
    from kernelft.infrastructure.neural_edge import NeuralEdgeCancelled
    manager, installed = _install(tmp_path)
    calls = []
    class Session:
        def run(self, outputs, feeds):
            batch = feeds["input_rgb_guidance"]
            calls.append(batch.shape)
            return [batch[:, 3:6].max(axis=1, keepdims=True)]
    runtime = OnnxNeuralEdgeRuntime(manager, model_sha256=installed.sha256,
                                   tile_size=256, session_factory=lambda *_: Session())
    source = np.random.default_rng(13).integers(0, 256, (520, 600, 3), dtype=np.uint8)
    preview = runtime.process(source, NeuralEdgeParameters.refined(), preview=True)
    count = len(calls)
    applied = runtime.process(source, NeuralEdgeParameters.refined())
    np.testing.assert_array_equal(preview, applied)
    runtime.process(source, NeuralEdgeParameters.preset("structural"))
    runtime.process(source, NeuralEdgeParameters.preset("texture"))
    assert len(calls) == count
    assert all(shape == (1, 6, 512, 512) for shape in calls)
    event = Event()
    event.set()
    with pytest.raises(NeuralEdgeCancelled):
        runtime.process(source, NeuralEdgeParameters.refined(), cancel_event=event)


def test_refined_ui_export_embeds_configuration_and_exact_rgb(tmp_path, monkeypatch):
    from PySide6.QtGui import QImage
    from PySide6.QtWidgets import QFileDialog
    from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView
    app = create_application(["refined-export"])
    view = NeuralEdgeView()
    assert view.parameters() == NeuralEdgeParameters.refined()
    source = np.random.default_rng(37).integers(0, 256, (42, 58, 3), dtype=np.uint8)
    view.set_document(None, source)
    metadata = {"model_sha256": "a" * 64, "parameters": {"refinement": "thin-v2"}}
    view.show_preview(source, metadata)
    path = tmp_path / "result.png"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *_: (str(path), "PNG"))
    view._export_png()
    np.testing.assert_array_equal(cv2.imread(str(path)), source)
    assert json.loads(QImage(str(path)).text("KernelFT.NeuralEdge")) == metadata
    view._toggle_zoom()
    view.resize(900, 700)
    view.show()
    app.processEvents()
    assert view.image_view.transform().m11() == 1
    view.compare.setCurrentIndex(0)
    assert view.image_view.transform().m11() == 1
    view.threshold.setValue(30)
    assert not view.export_button.isEnabled()
    view.close()


def test_interpretation_switch_refreshes_ready_preview_and_tracks_values():
    from PySide6.QtTest import QSignalSpy
    from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView
    app = create_application(["neural-interpretations"])
    view = NeuralEdgeView()
    source = np.full((24, 32, 3), 90, np.uint8)
    view.set_document(None, source)
    view.set_model_status(True, "READY")
    view.show_preview(source, {"model_sha256": "a" * 64})
    requests = QSignalSpy(view.preview_requested)
    view.interpretation.setCurrentIndex(view.interpretation.findData("structural"))
    app.processEvents()
    assert requests.count() == 1
    assert requests.at(0)[0] == NeuralEdgeParameters.preset("structural")
    assert view.parameters() == NeuralEdgeParameters.preset("structural")
    assert not view.export_button.isEnabled()
    assert "Main contours" in view.preset_description.text()
    view.close()


def test_interpretation_rollback_restores_original_balanced_controls():
    from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView
    app = create_application(["neural-interpretations-rollback"])
    view = NeuralEdgeView(interpretations_enabled=False)
    assert view.parameters() == NeuralEdgeParameters.refined()
    assert view.interpretation.parent() is None
    assert view.preset_button.text() == "[ RESET APPROVED PRESET ]"
    view.close()
