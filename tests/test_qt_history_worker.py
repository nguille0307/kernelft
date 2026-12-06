import os
from pathlib import Path
from threading import Event, get_ident
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtCore import QTimer
from PySide6.QtTest import QSignalSpy

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import FilterOperation, ToneOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController, QtEditCoordinator


def until(app, predicate):
    deadline = time.perf_counter() + 3
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.001)
    assert predicate()


class GateOperation:
    label = "gate"

    def __init__(self, fail=False):
        self.entered = Event()
        self.release = Event()
        self.fail = fail
        self.thread = None

    def apply(self, image, source, processor):
        self.thread = get_ident()
        self.entered.set()
        if not self.release.wait(3):
            raise TimeoutError("test did not release worker")
        if self.fail:
            raise ValueError("replay failed")
        return np.full_like(image, 41)


@pytest.fixture
def history_case():
    app = create_application(["history-worker-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.zeros((17, 23, 3), np.uint8)
    doc = controller.accept_loaded(Path("history.png"), source)
    gate = GateOperation()
    doc.commit_precomputed(gate, np.full_like(source, 41))
    doc.commit_precomputed(ToneOperation(brightness=1), np.full_like(source, 42))
    coordinator = QtEditCoordinator(controller)
    yield app, controller, doc, gate, coordinator
    gate.release.set()
    coordinator.close()
    assert coordinator.wait_for_done(3000)
    app.processEvents()


def test_history_worker_leaves_ui_responsive_and_accepts_atomically(history_case):
    app, controller, doc, gate, coordinator = history_case
    state = doc.state
    ready = QSignalSpy(coordinator.history_succeeded)
    assert coordinator.request_history("undo")
    until(app, gate.entered.is_set)
    assert gate.thread != get_ident()
    ticks = []
    QTimer.singleShot(0, lambda: ticks.append(True))
    until(app, lambda: bool(ticks))
    assert not gate.release.is_set()
    assert doc.state == state
    assert np.all(doc.current == 42)
    assert not coordinator.request_history("undo")
    assert not coordinator.request_commit(ToneOperation())
    assert not coordinator.schedule_preview(ToneOperation())
    gate.release.set()
    until(app, lambda: ready.count() == 1)
    assert doc.cursor == 1 and doc.revision == state.revision + 1
    assert np.all(doc.current == 41)
    assert not coordinator.busy


@pytest.mark.parametrize("replacement", [False, True])
def test_stale_history_cannot_replace_a_new_revision_or_document(history_case, replacement):
    app, controller, doc, gate, coordinator = history_case
    ready = QSignalSpy(coordinator.history_succeeded)
    assert coordinator.request_history("undo")
    until(app, gate.entered.is_set)
    if replacement:
        active = controller.accept_loaded(Path("new.png"), np.full_like(doc.current, 77))
    else:
        active = doc
        doc.commit_precomputed(ToneOperation(brightness=35), np.full_like(doc.current, 77))
    expected = active.state
    gate.release.set()
    until(app, lambda: not coordinator.busy)
    assert active.state == expected
    assert np.all(active.current == 77)
    assert ready.count() == 0


def test_failed_history_preserves_state_and_can_be_retried(history_case):
    app, controller, doc, gate, coordinator = history_case
    gate.fail = True
    gate.release.set()
    state = doc.state
    errors = QSignalSpy(coordinator.history_failed)
    assert coordinator.request_history("undo")
    until(app, lambda: errors.count() == 1)
    assert "replay failed" in errors.at(0)[0]
    assert doc.state == state and np.all(doc.current == 42)
    gate.fail = False
    ready = QSignalSpy(coordinator.history_succeeded)
    assert coordinator.request_history("undo")
    until(app, lambda: ready.count() == 1)
    assert doc.cursor == 1


def test_cancelled_history_skips_remaining_operations_and_releases_tasks(history_case):
    app, controller, doc, gate, coordinator = history_case
    calls = []

    class LaterOperation:
        label = "later"

        def apply(self, image, source, processor):
            calls.append(True)
            return image.copy()

    doc.operations[1] = LaterOperation()
    doc.commit_precomputed(ToneOperation(), doc.current)
    state = doc.state
    ready = QSignalSpy(coordinator.history_succeeded)
    assert coordinator.request_history("undo")
    until(app, gate.entered.is_set)
    coordinator.cancel_all()
    gate.release.set()
    assert coordinator.wait_for_done(3000)
    app.processEvents()
    assert calls == [] and ready.count() == 0
    assert doc.state == state
    assert coordinator._tasks == {}


def test_close_after_completed_history_before_signal_delivery_drops_result(history_case):
    app, controller, doc, gate, coordinator = history_case
    gate.release.set()
    state = doc.state
    ready = QSignalSpy(coordinator.history_succeeded)
    assert coordinator.request_history("undo")
    assert coordinator.wait_for_done(3000)
    coordinator.close()
    app.processEvents()
    assert doc.state == state and ready.count() == 0
    assert coordinator._tasks == {}


def test_forced_checkpoint_redo_does_not_repeat_expensive_operation():
    source = np.zeros((11, 17, 3), np.uint8)
    doc = ImageDocument(source, OpenCVImageProcessor())

    class MustNotReplay:
        label = "cached expensive operation"

        def apply(self, image, source, processor):
            raise AssertionError("checkpoint was ignored")

    expected = np.full_like(source, 61)
    doc.commit_precomputed(MustNotReplay(), expected, force_checkpoint=True)
    for target in (0, 1):
        plan = doc.prepare_history_render(target)
        assert plan.operations == ()
        result = plan.render(doc.processor, Event())
        assert doc.accept_history_render(plan, result)
    np.testing.assert_array_equal(doc.current, expected)


@pytest.mark.parametrize("budget_frames", [0, 2])
def test_worker_history_matches_sync_replay_after_checkpoint_eviction(budget_frames):
    processor = OpenCVImageProcessor()
    source = np.random.default_rng(11).integers(0, 256, (19, 27, 3), np.uint8)
    docs = [ImageDocument(source, processor, checkpoint_interval=3,
                          checkpoint_bytes=source.nbytes * budget_frames) for _ in range(2)]
    async_doc, sync_doc = docs
    for i in range(19):
        operation = FilterOperation("Blur") if i % 2 else ToneOperation(brightness=1)
        for doc in docs:
            doc.commit(operation)
    for direction in (-1, 1):
        for _ in range(19):
            plan = async_doc.prepare_history_render(async_doc.cursor + direction)
            state = async_doc.state
            result = plan.render(processor, Event())
            assert async_doc.state == state
            assert async_doc.accept_history_render(plan, result)
            expected = sync_doc.undo() if direction < 0 else sync_doc.redo()
            np.testing.assert_array_equal(async_doc.current, expected)
            np.testing.assert_array_equal(async_doc.source, source)
            assert async_doc.state == sync_doc.state
            assert async_doc._checkpoints.currsize <= async_doc._checkpoints.maxsize
