import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtTest import QSignalSpy

from kernelft.domain.adjustments import AdjustmentSpec, TONE_SPECS
from kernelft.domain.operations import CompositeOperation, FilterOperation, ToneOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController, QtEditCoordinator
from kernelft.domain.adjustments import AdjustmentSpec as ParameterSpec


def _wait_for_signal(application, spy: QSignalSpy, timeout: float = 1.5) -> bool:
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


def _source() -> np.ndarray:
    y, x = np.indices((37, 53))
    return np.stack(
        (
            (x * 11 + y * 3) % 256,
            (x * 5 + y * 17) % 256,
            (x * 23 + y * 7) % 256,
        ),
        axis=2,
    ).astype(np.uint8)


def test_tone_control_contract_is_shared_with_the_domain_model():
    assert ParameterSpec is AdjustmentSpec
    assert TONE_SPECS


def test_qt_document_controller_builds_existing_operations_and_validates_values():
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    source = _source()
    document = controller.accept_loaded(Path("source.png"), source)

    controller.set_filter("Sharpen")
    controller.set_filter_parameter("amount", 1.65)
    operation = controller.filter_operation()
    assert operation == FilterOperation("Sharpen", (("amount", 1.65),))
    expected_filter = processor.apply_filter(source, "Sharpen", {"amount": 1.65})
    assert np.array_equal(
        operation.apply(document.current, document.source, processor),
        expected_filter,
    )

    controller.set_tone_value("Red", 1.15)
    controller.set_tone_value("Green", 0.85)
    controller.set_tone_value("Blue", 1.05)
    controller.set_tone_value("Brightness", 12)
    controller.set_tone_value("Contrast", 1.1)
    tone = controller.tone_operation()
    assert tone == ToneOperation(1.15, 0.85, 1.05, 12.0, 1.1)
    assert controller.pending_preview_operation() == CompositeOperation(
        (operation, tone)
    )
    with pytest.raises(ValueError, match="Apply or discard"):
        controller.filter_commit_operation()
    with pytest.raises(ValueError, match="from -100 to 100"):
        controller.set_tone_value("Brightness", 101)


class DelayedOperation:
    def __init__(self, label: str, value: int, delay: float) -> None:
        self.label = label
        self.value = value
        self.delay = delay

    def apply(self, image, source, processor):
        del source, processor
        time.sleep(self.delay)
        return np.full_like(image, self.value)


def test_qt_edit_preview_is_non_mutating_and_latest_result_wins():
    application = create_application(["qt-edit-preview-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    document = controller.accept_loaded(Path("preview.png"), source)
    coordinator = QtEditCoordinator(controller)
    ready = QSignalSpy(coordinator.preview_ready)

    slow = DelayedOperation("slow", 10, 0.2)
    latest = DelayedOperation("latest", 230, 0.01)
    assert coordinator.schedule_preview(slow, delay_ms=0)
    application.processEvents()
    assert coordinator.schedule_preview(latest, delay_ms=0)
    assert _wait_for_signal(application, ready)
    assert coordinator.wait_for_done(1000)
    application.processEvents()

    assert ready.count() == 1
    assert ready.at(0)[0] is latest
    assert np.all(ready.at(0)[1] == 230)
    assert document.state.cursor == 0
    assert document.state.operation_count == 0
    assert np.array_equal(document.current, source)
    coordinator.close()


def test_qt_edit_commit_uses_shared_document_and_resets_only_matching_draft():
    application = create_application(["qt-edit-commit-test"])
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    source = _source()
    document = controller.accept_loaded(Path("commit.png"), source)
    controller.set_filter("Blur")
    controller.set_filter_parameter("radius", 2)
    operation = controller.filter_commit_operation()
    expected = operation.apply(source, source, processor)

    coordinator = QtEditCoordinator(controller)
    committed = QSignalSpy(coordinator.commit_succeeded)
    assert coordinator.request_commit(operation)
    assert _wait_for_signal(application, committed)

    assert committed.count() == 1
    assert controller.document is document
    assert document.state.cursor == 1
    assert document.state.operation_count == 1
    assert np.array_equal(document.current, expected)
    assert controller.main_filter_dirty is False

    controller.set_tone_value("Brightness", 12)
    tone = controller.tone_commit_operation()
    expected_tone = tone.apply(expected, source, processor)
    assert coordinator.request_commit(tone)
    assert _wait_for_signal(application, QSignalSpy(coordinator.commit_succeeded))
    assert document.state.cursor == 2
    assert np.array_equal(document.current, expected_tone)
    assert controller.tone_dirty is False
    assert controller.tone_values["Brightness"] == 0.0
    coordinator.close()


def test_edit_coordinator_closes_after_worker_finishes_before_signal_delivery():
    application = create_application(["qt-edit-close-race-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    controller.accept_loaded(Path("close-race.png"), _source())
    coordinator = QtEditCoordinator(controller)

    assert coordinator.schedule_preview(
        DelayedOperation("instant", 17, 0.0), delay_ms=0
    )
    application.processEvents()
    assert coordinator.wait_for_done(1000)

    # The worker is complete, but its queued completion slot has not necessarily
    # removed the runnable from the registry yet. Closing must remain safe.
    coordinator.close()
    application.processEvents()
    assert coordinator._tasks == {}
