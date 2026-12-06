import hashlib
import os
from pathlib import Path
from threading import Event, get_ident
from types import SimpleNamespace
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtCore import QTimer
from PySide6.QtTest import QSignalSpy

from kernelft.application.settings_service import MemorySettingsRepository, SettingsService
from kernelft.domain.neural_edge import NeuralEdgeParameters
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController, QtNeuralEdgeCoordinator
from kernelft.ui.qt.views.settings_view import SettingsView


def until(app, predicate):
    deadline = time.perf_counter() + 3
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.001)
    assert predicate()


class Runtime:
    def __init__(self):
        self.active_model_sha256 = None
        self.tile_size = 256
        self.prepared = []
        self.prepare_entered = Event()
        self.prepare_release = Event()
        self.prepare_release.set()
        self.process_entered = Event()
        self.process_release = Event()
        self.process_release.set()
        self.fail = False
        self.ui_thread = get_ident()
        self.resolved = []
        self.manager = SimpleNamespace(resolve=self.resolve)

    def resolve(self, digest):
        assert get_ident() != self.ui_thread, "contract/hash resolution ran on GUI"
        self.resolved.append(digest)
        return SimpleNamespace(contract=SimpleNamespace(
            model_id=digest, version="1", recommended_tile=256,
            overlap=64, stride=16, support_threshold=.03))

    def prepare(self, digest, *, threads, tile_size):
        assert get_ident() != self.ui_thread, "preparation ran on GUI"
        self.prepared.append(digest)
        self.prepare_entered.set()
        assert self.prepare_release.wait(3)
        if self.fail:
            raise ValueError("invalid model")
        self.active_model_sha256 = digest
        self.tile_size = tile_size
        return bool(digest), digest or "NO VALIDATED MODEL"

    def status(self):
        raise AssertionError("synchronous status must not be used")

    def process(self, image, parameters, **kwargs):
        assert get_ident() != self.ui_thread
        self.process_entered.set()
        assert self.process_release.wait(3)
        return image.copy()


@pytest.fixture
def case():
    app = create_application(["neural-background-test"])
    runtime = Runtime()
    controller = QtDocumentController(OpenCVImageProcessor())
    controller.accept_loaded(Path("source.png"), np.full((11, 17, 3), 37, np.uint8))
    coordinator = QtNeuralEdgeCoordinator(controller, runtime)
    yield app, runtime, controller, coordinator
    runtime.prepare_release.set()
    runtime.process_release.set()
    coordinator.close()
    app.processEvents()


def configure(coordinator, digest="a", **kwargs):
    coordinator.configure(digest, threads=1, tile_size=256, **kwargs)


def test_preparation_does_not_block_gui_and_identical_config_is_cached(case):
    app, runtime, controller, coordinator = case
    runtime.prepare_release.clear()
    configure(coordinator)
    until(app, runtime.prepare_entered.is_set)
    ticks = []
    QTimer.singleShot(0, lambda: ticks.append(True))
    until(app, lambda: bool(ticks))
    assert coordinator.preparing and not coordinator.model_status[0]
    assert not coordinator.request("apply", NeuralEdgeParameters())
    assert controller.document.cursor == 0
    runtime.prepare_release.set()
    until(app, lambda: coordinator.model_status[0])
    for _ in range(20):
        configure(coordinator)
        assert coordinator.model_status == (True, "a")
    assert runtime.prepared == ["a"]


def test_preparation_keeps_only_latest_pending_model_and_ignores_old_readiness(case):
    app, runtime, controller, coordinator = case
    runtime.prepare_release.clear()
    states = QSignalSpy(coordinator.model_status_changed)
    configure(coordinator, "a")
    until(app, runtime.prepare_entered.is_set)
    configure(coordinator, "b")
    configure(coordinator, "c")
    runtime.prepare_release.set()
    until(app, lambda: not coordinator.preparing)
    assert runtime.prepared == ["a", "c"]
    assert coordinator.model_status == (True, "c")
    assert [states.at(i)[1] for i in range(states.count()) if states.at(i)[0]] == ["c"]


def test_failed_preparation_can_retry_and_disabled_model_cannot_run(case):
    app, runtime, controller, coordinator = case
    runtime.fail = True
    configure(coordinator)
    until(app, lambda: not coordinator.preparing)
    assert not coordinator.model_status[0] and "invalid model" in coordinator.model_status[1]
    runtime.fail = False
    configure(coordinator, force=True)
    until(app, lambda: coordinator.model_status[0])
    configure(coordinator, enabled=False)
    assert not coordinator.model_status[0]
    until(app, lambda: not coordinator.preparing)
    assert coordinator.model_status == (False, "DISABLED IN SETTINGS")
    assert not coordinator.request("preview", NeuralEdgeParameters())


def test_model_switch_during_inference_discards_result_and_serializes_prepare(case):
    app, runtime, controller, coordinator = case
    configure(coordinator)
    until(app, lambda: coordinator.model_status[0])
    runtime.process_release.clear()
    previews = QSignalSpy(coordinator.preview_ready)
    commits = QSignalSpy(coordinator.commit_succeeded)
    assert coordinator.request("apply", NeuralEdgeParameters())
    until(app, runtime.process_entered.is_set)
    configure(coordinator, "b")
    assert runtime.prepared == ["a"]
    runtime.process_release.set()
    until(app, lambda: not coordinator.preparing and not coordinator.busy)
    assert coordinator.model_status == (True, "b")
    assert controller.document.cursor == 0 and commits.count() == 0
    assert coordinator.request("preview", NeuralEdgeParameters())
    until(app, lambda: previews.count() == 1)
    assert coordinator.preview_metadata["model_sha256"] == "b"
    assert coordinator.preview_metadata["source_bgr_sha256"] == hashlib.sha256(
        controller.document.current.tobytes()).hexdigest()
    assert coordinator.preview_metadata["source_shape"] == [11, 17, 3]
    assert coordinator.preview_metadata["preset_id"] == "custom"
    assert coordinator.preview_metadata["preset_version"] == 1
    assert coordinator.preview_metadata["low_ratio"] == .5
    assert runtime.resolved == ["b"]


def test_close_before_preparation_signal_does_not_publish_readiness(case):
    app, runtime, controller, coordinator = case
    states = QSignalSpy(coordinator.model_status_changed)
    configure(coordinator)
    assert coordinator.wait_for_done(3000)
    coordinator.close()
    app.processEvents()
    assert not any(states.at(i)[0] for i in range(states.count()))


def test_discarded_model_install_does_not_restore_settings_draft():
    app = create_application(["model-install-discard-test"])
    entered, release = Event(), Event()
    ui_thread = get_ident()

    class Manager:
        def install(self, *_):
            assert get_ident() != ui_thread
            entered.set()
            assert release.wait(3)
            return SimpleNamespace(sha256="a" * 64, contract=SimpleNamespace(model_id="new"))

    service = SettingsService(MemorySettingsRepository())
    view = SettingsView(service, model_manager=Manager())
    original = service.current
    try:
        assert view.install_neural_edge_model(Path("fake.onnx"))
        until(app, entered.is_set)
        assert not view.install_neural_edge.isEnabled()
        assert view.has_pending_changes
        assert not view.apply_draft()
        assert service.current == original
        view.discard_draft()
        release.set()
        until(app, lambda: not view.model_jobs.busy)
        assert view._draft_model_sha256 == original.ai.model_sha256
        assert service.current == original and not view.has_pending_changes
        assert view.install_neural_edge.isEnabled()
    finally:
        release.set()
        view.close()


def test_missing_managed_model_preserves_existing_settings_selection():
    app = create_application(["missing-managed-model"])
    ui_thread = get_ident()

    class Manager:
        def managed_default_sha256(self):
            assert get_ident() != ui_thread
            return None

    service = SettingsService(MemorySettingsRepository())
    view = SettingsView(service, model_manager=Manager())
    try:
        original = service.current
        view._use_managed_default()
        until(app, lambda: not view.model_jobs.busy)
        assert service.current == original
        assert view._draft_model_sha256 == original.ai.model_sha256
        assert not view.has_pending_changes
        assert "NO MANAGED MODEL" in view.ai_error.text()
        assert view.use_managed_neural_edge.isEnabled()
    finally:
        view.close()


def test_document_replacement_during_neural_preview_rejects_old_pixels(case):
    app, runtime, controller, coordinator = case
    configure(coordinator)
    until(app, lambda: coordinator.model_status[0])
    runtime.process_release.clear()
    previews = QSignalSpy(coordinator.preview_ready)
    assert coordinator.request("preview", NeuralEdgeParameters())
    until(app, runtime.process_entered.is_set)
    new_doc = controller.accept_loaded(Path("new.png"), np.full((7, 9, 3), 81, np.uint8))
    runtime.process_release.set()
    until(app, lambda: not coordinator.busy)
    assert previews.count() == 0
    assert coordinator.preview_metadata == {}
    assert np.all(new_doc.current == 81) and new_doc.cursor == 0
