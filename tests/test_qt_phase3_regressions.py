import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtTest import QSignalSpy

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.widgets import AsciiNumericControl


def _wait_for_signal(application, spy: QSignalSpy, timeout: float = 1.5) -> bool:
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


def test_odd_filter_sliders_keep_every_valid_step():
    application = create_application(["qt-odd-filter-step-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    assert window.editor_inspector is not None
    selector = window.editor_inspector.filter_controls.selector

    selector.setCurrentIndex(selector.findData("Bilateral Filter"))
    application.processEvents()
    diameter = window.editor_inspector.filter_controls.parameter_controls[
        "diameter"
    ]
    assert isinstance(diameter, AsciiNumericControl)
    diameter.slider.setValue(1)
    assert diameter.value == 3

    selector.setCurrentIndex(selector.findData("Gabor"))
    application.processEvents()
    kernel = window.editor_inspector.filter_controls.parameter_controls[
        "kernel_size"
    ]
    assert isinstance(kernel, AsciiNumericControl)
    kernel.slider.setValue(1)
    assert kernel.value == 5
    window.close()


def test_filter_draft_reappears_after_tone_commit_and_discard():
    application = create_application(["qt-draft-precedence-test"])
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    source = np.random.default_rng(77).integers(
        0,
        256,
        (48, 64, 3),
        dtype=np.uint8,
    )
    document = controller.accept_loaded(Path("draft.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("draft.png"), document)
    window.show()
    application.processEvents()
    assert window.editor_inspector is not None
    assert window.edit_coordinator is not None

    selector = window.editor_inspector.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Sharpen"))
    tone_preview = QSignalSpy(window.edit_coordinator.preview_ready)
    window.editor_inspector.tone_controls.controls["Brightness"].spin.setValue(9)
    assert _wait_for_signal(application, tone_preview)
    assert tone_preview.at(0)[0].label == "Filter: Sharpen + RGB and tone"

    filter_after_discard = QSignalSpy(window.edit_coordinator.preview_ready)
    window.editor_inspector.discard_tone_button.click()
    assert _wait_for_signal(application, filter_after_discard)
    assert filter_after_discard.at(0)[0].label == "Filter: Sharpen"
    assert document.state.operation_count == 0

    tone_preview = QSignalSpy(window.edit_coordinator.preview_ready)
    window.editor_inspector.tone_controls.controls["Contrast"].spin.setValue(1.2)
    assert _wait_for_signal(application, tone_preview)
    committed = QSignalSpy(window.edit_coordinator.commit_succeeded)
    filter_after_commit = QSignalSpy(window.edit_coordinator.preview_ready)
    window.editor_inspector.apply_tone_button.click()
    assert _wait_for_signal(application, committed)
    assert _wait_for_signal(application, filter_after_commit)
    assert filter_after_commit.at(0)[0].label == "Filter: Sharpen"
    assert document.state.operation_count == 1
    assert controller.main_filter_dirty is True
    window.close()
