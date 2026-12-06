from hashlib import sha256
import inspect
import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
from PySide6.QtCore import QPoint
from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QFrame, QWidget

from kernelft.domain.adjustments import TONE_SPECS
from kernelft.domain.operations import CompositeOperation, FilterOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views import EditorInspectorPane
from kernelft.ui.qt.widgets import (
    AsciiBooleanControl,
    AsciiChoiceControl,
    AsciiFilterControls,
    AsciiNumericControl,
    AsciiSectionLabel,
    AsciiToneControls,
)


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


def _window_with_source(tmp_path: Path, name: str = "phase-3.png"):
    application = create_application(["qt-editor-controls-test"])
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    window = MainWindow(controller)
    path = tmp_path / name
    source = _source()
    assert cv2.imwrite(str(path), source)
    assert window.load_path(path)
    window.resize(1080, 680)
    window.show()
    application.processEvents()
    return application, processor, controller, window, source


def test_phase_3_controls_use_qwidget_grammar_and_only_a_frameless_scroll_area():
    for component in (
        EditorInspectorPane,
        AsciiSectionLabel,
        AsciiNumericControl,
        AsciiChoiceControl,
        AsciiBooleanControl,
        AsciiFilterControls,
        AsciiToneControls,
    ):
        assert issubclass(component, QWidget)
        assert not issubclass(component, QFrame)

    assert "QFrame" not in inspect.getsource(EditorInspectorPane)
    application = create_application(["qt-inspector-grammar-test"])
    pane = EditorInspectorPane(
        QtDocumentController(OpenCVImageProcessor())
    )
    pane.show()
    application.processEvents()
    assert pane.scroll.frameShape() == QFrame.Shape.NoFrame
    assert pane.filter_controls.selector.count() == 16
    assert tuple(pane.tone_controls.controls) == tuple(
        spec.key for spec in TONE_SPECS
    )
    pane.close()


def test_filter_rows_keep_one_spaced_control_column_for_choice_and_numeric_filters():
    application = create_application(["qt-filter-row-spacing-test"])
    pane = EditorInspectorPane(QtDocumentController(OpenCVImageProcessor()))
    pane.resize(500, 760)
    pane.show()

    selector = pane.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Morphology"))
    application.processEvents()
    selector_x = selector.mapTo(pane, QPoint(0, 0)).x()

    for key in ("operation", "shape"):
        control = pane.filter_controls.parameter_controls[key]
        assert isinstance(control, AsciiChoiceControl)
        assert control.combo.mapTo(pane, QPoint(0, 0)).x() == selector_x
        assert control.height() >= control.combo.height() + 4

    for key in ("radius", "iterations"):
        control = pane.filter_controls.parameter_controls[key]
        assert isinstance(control, AsciiNumericControl)
        assert control.slider.mapTo(pane, QPoint(0, 0)).x() == selector_x
        assert control.height() >= control.slider.height() + 4

    selector.setCurrentIndex(selector.findData("Sharpen"))
    application.processEvents()
    amount = pane.filter_controls.parameter_controls["amount"]
    assert isinstance(amount, AsciiNumericControl)
    assert amount.slider.mapTo(pane, QPoint(0, 0)).x() == selector_x
    assert amount.height() >= amount.slider.height() + 4
    pane.close()


def test_filter_controls_preview_and_commit_the_existing_operation(tmp_path):
    application, processor, controller, window, source = _window_with_source(
        tmp_path,
        "filter-source.png",
    )
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    assert inspector is not None and coordinator is not None

    previewed = QSignalSpy(coordinator.preview_ready)
    selector = inspector.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Sharpen"))
    assert _wait_for_signal(application, previewed)

    defaults = controller.filter_values["Sharpen"]
    expected_preview = processor.apply_filter(source, "Sharpen", defaults)
    assert np.array_equal(previewed.at(0)[1], expected_preview)
    assert controller.document is not None
    assert controller.document.state.operation_count == 0
    assert np.array_equal(controller.document.current, source)
    assert window.editor_preview.fit_label.text() == "[ PREVIEW ]"

    amount = inspector.filter_controls.parameter_controls["amount"]
    assert isinstance(amount, AsciiNumericControl)
    changed_preview = QSignalSpy(coordinator.preview_ready)
    amount.spin.setValue(1.65)
    assert _wait_for_signal(application, changed_preview)
    expected_changed = processor.apply_filter(
        source,
        "Sharpen",
        {"amount": 1.65},
    )
    assert np.array_equal(changed_preview.at(0)[1], expected_changed)

    committed = QSignalSpy(coordinator.commit_succeeded)
    inspector.apply_filter_button.click()
    assert _wait_for_signal(application, committed)
    document = controller.document
    assert document is not None
    assert document.state.cursor == 1
    assert document.state.operation_count == 1
    assert np.array_equal(document.current, expected_changed)
    assert controller.main_filter_dirty is False
    assert window.editor_preview.fit_label.text() == "[ FIT ]"
    assert "HISTORY 1/1" in window.status_context_label.text()
    window.close()


def test_rgb_brightness_contrast_preview_one_by_one_then_commit(tmp_path):
    application, processor, controller, window, source = _window_with_source(
        tmp_path,
        "tone-source.png",
    )
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    assert inspector is not None and coordinator is not None

    values = {
        "Red": 1.15,
        "Green": 0.85,
        "Blue": 1.05,
        "Brightness": 12.0,
        "Contrast": 1.1,
    }
    for key, value in values.items():
        previewed = QSignalSpy(coordinator.preview_ready)
        inspector.tone_controls.controls[key].spin.setValue(value)
        assert _wait_for_signal(application, previewed)
        operation = controller.tone_operation()
        expected = operation.apply(source, source, processor)
        assert np.array_equal(previewed.at(0)[1], expected)
        assert controller.document is not None
        assert controller.document.state.operation_count == 0

    expected_commit = controller.tone_operation().apply(source, source, processor)
    committed = QSignalSpy(coordinator.commit_succeeded)
    inspector.apply_tone_button.click()
    assert _wait_for_signal(application, committed)

    document = controller.document
    assert document is not None
    assert document.state.cursor == 1
    assert np.array_equal(document.current, expected_commit)
    assert controller.tone_dirty is False
    for spec in TONE_SPECS:
        assert controller.tone_values[spec.key] == spec.default
        assert inspector.tone_controls.controls[spec.key].value == spec.default
    window.close()


def test_pending_tone_blocks_filter_and_discard_restores_committed_preview(tmp_path):
    application, _processor, controller, window, source = _window_with_source(
        tmp_path,
        "discard-source.png",
    )
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    assert inspector is not None and coordinator is not None

    previewed = QSignalSpy(coordinator.preview_ready)
    inspector.tone_controls.controls["Brightness"].spin.setValue(20)
    assert _wait_for_signal(application, previewed)
    assert controller.tone_dirty
    inspector.apply_filter_button.click()
    application.processEvents()
    assert window.status_label.text() == "[ WARN  ]"
    assert controller.document is not None
    assert controller.document.state.operation_count == 0

    inspector.discard_tone_button.click()
    application.processEvents()
    assert controller.tone_dirty is False
    assert controller.tone_values["Brightness"] == 0.0
    assert np.array_equal(controller.document.current, source)
    assert window.editor_preview.fit_label.text() == "[ FIT ]"
    window.close()


def test_filter_combination_validation_resynchronizes_the_native_control(tmp_path):
    application, _processor, controller, window, _source_image = (
        _window_with_source(tmp_path, "validation-source.png")
    )
    inspector = window.editor_inspector
    assert inspector is not None
    selector = inspector.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Edge Detection"))
    application.processEvents()

    low = inspector.filter_controls.parameter_controls["low_threshold"]
    assert isinstance(low, AsciiNumericControl)
    low.spin.setValue(100)
    application.processEvents()

    assert controller.filter_values["Edge Detection"]["low_threshold"] == 50
    assert low.value == 50
    assert "lower than high" in inspector.filter_controls.error_label.text()
    assert window.status_label.text() == "[ ERROR ]"
    window.close()


def test_qt_actions_reproduce_the_pre_qt_blur_and_tone_hashes(tmp_path):
    application, _processor, controller, window, _source_image = (
        _window_with_source(tmp_path, "hash-filter.png")
    )
    assert window.edit_coordinator is not None
    filter_commit = QSignalSpy(window.edit_coordinator.commit_succeeded)
    assert window.editor_inspector is not None
    window.editor_inspector.apply_filter_button.click()
    assert _wait_for_signal(application, filter_commit)
    assert controller.document is not None
    assert sha256(controller.document.current.tobytes()).hexdigest() == (
        "559c00f30d7beaaeb6edbb33212643c429b28fb3cb337aaff07197f9f370c0e9"
    )
    window.close()

    application, _processor, controller, window, _source_image = (
        _window_with_source(tmp_path, "hash-tone.png")
    )
    assert window.editor_inspector is not None
    assert window.edit_coordinator is not None
    for key, value in (
        ("Red", 1.15),
        ("Green", 0.85),
        ("Blue", 1.05),
        ("Brightness", 12),
        ("Contrast", 1.1),
    ):
        window.editor_inspector.tone_controls.controls[key].spin.setValue(value)
    tone_commit = QSignalSpy(window.edit_coordinator.commit_succeeded)
    window.editor_inspector.apply_tone_button.click()
    assert _wait_for_signal(application, tone_commit)
    assert controller.document is not None
    assert sha256(controller.document.current.tobytes()).hexdigest() == (
        "d97549b76a76208e4c423c1d1e2fbf46dbbf5b3dff1fadb8eb60c99df18fe237"
    )
    window.close()


def test_identity_filter_is_explicit_and_keeps_the_source_unchanged(tmp_path):
    application, processor, _controller, window, source = _window_with_source(
        tmp_path, "identity-source.png"
    )
    inspector = window.editor_inspector
    assert inspector is not None
    assert inspector.filter_controls.selector.findData("Identity") >= 0

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    inspector.filter_controls.selector.setCurrentIndex(
        inspector.filter_controls.selector.findData("Identity")
    )
    assert _wait_for_signal(application, previewed)
    operation = previewed.at(0)[0]
    assert isinstance(operation, FilterOperation)
    assert operation.name == "Identity"
    assert np.array_equal(previewed.at(0)[1], source)
    assert np.array_equal(processor.apply_filter(source, "Identity"), source)
    window.close()


def test_filter_and_rgb_drafts_are_previewed_together_on_the_selected_filter(tmp_path):
    application, processor, controller, window, source = _window_with_source(
        tmp_path, "filter-tone-source.png"
    )
    inspector = window.editor_inspector
    assert inspector is not None

    selector = inspector.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Sharpen"))
    first_preview = QSignalSpy(window.edit_coordinator.preview_ready)
    amount = inspector.filter_controls.parameter_controls["amount"]
    amount.spin.setValue(1.65)
    assert _wait_for_signal(application, first_preview)

    combined_preview = QSignalSpy(window.edit_coordinator.preview_ready)
    inspector.tone_controls.controls["Red"].spin.setValue(1.2)
    assert _wait_for_signal(application, combined_preview)

    operation = combined_preview.at(0)[0]
    assert isinstance(operation, CompositeOperation)
    assert controller.selected_filter == "Sharpen"
    expected_filter = processor.apply_filter(
        source, "Sharpen", {"amount": 1.65}
    )
    expected = processor.apply_tone(
        expected_filter, 1.2, 1.0, 1.0, 0.0, 1.0
    )
    assert np.array_equal(combined_preview.at(0)[1], expected)
    window.close()


def test_keep_rgb_tone_parameters_retains_controls_after_commit(tmp_path):
    application, _processor, controller, window, _source_image = (
        _window_with_source(tmp_path, "retain-tone-source.png")
    )
    inspector = window.editor_inspector
    assert inspector is not None
    inspector.keep_tone_button.click()
    assert inspector.keep_tone_parameters is True

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    inspector.tone_controls.controls["Brightness"].spin.setValue(12)
    assert _wait_for_signal(application, previewed)

    committed = QSignalSpy(window.edit_coordinator.commit_succeeded)
    inspector.apply_tone_button.click()
    assert _wait_for_signal(application, committed)
    assert controller.tone_dirty is False
    assert inspector.tone_controls.controls["Brightness"].value == 12.0
    assert controller.tone_values["Brightness"] == 0.0

    next_preview = QSignalSpy(window.edit_coordinator.preview_ready)
    inspector.tone_controls.controls["Red"].spin.setValue(1.2)
    assert _wait_for_signal(application, next_preview)
    assert controller.tone_values["Brightness"] == 12.0

    inspector.keep_tone_button.click()
    assert inspector.keep_tone_parameters is False
    inspector.discard_tone_button.click()
    assert inspector.tone_controls.controls["Brightness"].value == 0.0
    window.close()


def test_undo_and_redo_are_disabled_on_gallery_and_docs_then_restore_in_editor():
    application = create_application(["qt-history-page-scope-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    document = controller.accept_loaded(Path("history-pages.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("history-pages.png"), document)
    document.commit(FilterOperation("Identity"))
    window._sync_history_actions()
    assert window.undo_action.isEnabled()

    window._show_page("gallery")
    assert window.undo_action.isEnabled() is False
    assert window.redo_action.isEnabled() is False
    assert window.status_bar.undo_button.isEnabled() is False
    assert window.status_bar.redo_button.isEnabled() is False
    window._undo()
    assert document.cursor == 1

    window._show_page("docs")
    assert window.undo_action.isEnabled() is False
    window._redo()
    assert document.cursor == 1

    window._show_page("editor")
    assert window.undo_action.isEnabled()
    history_done = QSignalSpy(window.edit_coordinator.history_succeeded)
    window._undo()
    assert _wait_for_signal(application, history_done)
    assert document.cursor == 0
    assert window.redo_action.isEnabled()
    window.close()
