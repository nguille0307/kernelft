import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage
from PySide6.QtTest import QSignalSpy, QTest

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.widgets import bgr_to_qimage


def _wait(application, spy, timeout=1.5):
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


def _history(application, window, action):
    completed = QSignalSpy(window.edit_coordinator.history_succeeded)
    action()
    assert _wait(application, completed)


def _window():
    application = create_application(["qt-undo-redo-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.random.default_rng(31).integers(0, 256, (36, 52, 3), dtype=np.uint8)
    document = controller.accept_loaded(Path("history.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("history.png"), document)
    window.show()
    application.processEvents()
    return application, controller, window, source


def _commit_filter(application, window, name):
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    target = inspector.filter_controls.selector.findData(name)
    if target == inspector.filter_controls.selector.currentIndex():
        target = (target + 1) % inspector.filter_controls.selector.count()
        inspector.filter_controls.selector.setCurrentIndex(target)
    inspector.filter_controls.selector.setCurrentIndex(
        inspector.filter_controls.selector.findData(name)
    )
    preview = QSignalSpy(coordinator.preview_ready)
    assert _wait(application, preview)
    committed = QSignalSpy(coordinator.commit_succeeded)
    inspector.apply_filter_button.click()
    assert _wait(application, committed)


def _displayed_image(window):
    return window.preview_view.pixmap_item.pixmap().toImage().convertToFormat(
        QImage.Format.Format_RGB888
    )


def test_qt_history_actions_reflect_document_and_restore_exact_frames():
    application, controller, window, source = _window()
    assert not window.undo_action.isEnabled()
    assert not window.redo_action.isEnabled()

    _commit_filter(application, window, "Sharpen")
    document = controller.document
    first = document.current.copy()
    assert document.state.cursor == 1
    assert window.undo_action.isEnabled()
    assert not window.redo_action.isEnabled()

    _history(application, window, window.status_bar.undo_button.click)
    application.processEvents()
    assert document.state.cursor == 0
    assert np.array_equal(document.current, source)
    assert not window.undo_action.isEnabled()
    assert window.redo_action.isEnabled()
    assert "Undo" in window.status_context_label.text()

    _history(application, window, window.status_bar.redo_button.click)
    application.processEvents()
    assert document.state.cursor == 1
    assert np.array_equal(document.current, first)
    assert window.undo_action.isEnabled()
    assert not window.redo_action.isEnabled()
    window.close()


def test_qt_shortcuts_use_one_history_and_new_commit_discards_redo():
    application, controller, window, _source = _window()
    _commit_filter(application, window, "Blur")
    first = controller.document.current.copy()
    _history(application, window, window._undo)
    assert controller.document.state.can_redo

    _commit_filter(application, window, "Sharpen")
    assert not controller.document.state.can_redo
    assert not window.redo_action.isEnabled()

    _history(application, window, window._undo)
    assert controller.document.state.can_redo
    _history(application, window, lambda: QTest.keyClick(window, Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier))
    application.processEvents()
    assert controller.document.state.cursor == 1
    assert np.array_equal(controller.document.current, first) is False
    window.close()


def test_ctrl_z_in_matrix_editor_keeps_native_field_undo_with_document_history():
    application, controller, window, _source = _window()
    _commit_filter(application, window, "Blur")
    assert controller.document.state.cursor == 1
    window.editor_inspector.set_mode("kernel")
    cell = window.editor_inspector.kernel_editor.matrix._cells[(1, 1)]
    cell.setFocus()
    cell.selectAll()
    QTest.keyClicks(cell, "12")
    application.processEvents()
    assert cell.text() == "12"
    QTest.keyClick(cell, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    application.processEvents()
    assert cell.text() == "1"
    assert controller.document.state.cursor == 1
    window.close()


def test_undo_redo_cancel_pending_preview_and_show_exact_history_frame():
    application, controller, window, source = _window()
    _commit_filter(application, window, "Blur")
    committed = controller.document.current.copy()

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    selector = window.editor_inspector.filter_controls.selector
    selector.setCurrentIndex(selector.findData("Sharpen"))
    _history(application, window, window._undo)
    QTest.qWait(250)
    application.processEvents()

    assert previewed.count() == 0
    assert controller.main_filter_dirty
    assert controller.document.state.cursor == 0
    assert np.array_equal(controller.document.current, source)
    assert window.editor_preview.fit_label.text() == "[ FIT ]"
    assert _displayed_image(window) == bgr_to_qimage(source)

    _history(application, window, window._redo)
    QTest.qWait(250)
    application.processEvents()
    assert previewed.count() == 0
    assert controller.document.state.cursor == 1
    assert np.array_equal(controller.document.current, committed)
    assert window.editor_preview.fit_label.text() == "[ FIT ]"
    assert _displayed_image(window) == bgr_to_qimage(committed)
    window.close()


def test_history_actions_are_locked_during_commit():
    application, controller, window, _source = _window()
    _commit_filter(application, window, "Blur")
    cursor = controller.document.state.cursor
    operation = controller.filter_operation()
    committed = QSignalSpy(window.edit_coordinator.commit_succeeded)

    assert window.edit_coordinator.request_commit(operation)
    assert window.edit_coordinator.busy
    assert not window.undo_action.isEnabled()
    assert not window.redo_action.isEnabled()
    assert not window.status_bar.undo_button.isEnabled()
    assert not window.status_bar.redo_button.isEnabled()

    window._undo()
    assert controller.document.state.cursor == cursor
    assert _wait(application, committed)
    assert controller.document.state.cursor == cursor + 1
    assert window.undo_action.isEnabled()
    window.close()


def test_filter_tone_kernel_and_zone_share_exact_history_replay():
    application, controller, window, source = _window()
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    frames = [source.copy()]

    _commit_filter(application, window, "Blur")
    frames.append(controller.document.current.copy())

    previewed = QSignalSpy(coordinator.preview_ready)
    inspector.tone_controls.controls["Brightness"].spin.setValue(12)
    assert _wait(application, previewed)
    committed = QSignalSpy(coordinator.commit_succeeded)
    inspector.apply_tone_button.click()
    assert _wait(application, committed)
    frames.append(controller.document.current.copy())

    inspector.set_mode("kernel")
    previewed = QSignalSpy(coordinator.preview_ready)
    kernel = inspector.kernel_editor
    kernel.preset_selector.setCurrentIndex(kernel.preset_selector.findData("Sharpen"))
    assert _wait(application, previewed)
    committed = QSignalSpy(coordinator.commit_succeeded)
    kernel.apply_button.click()
    assert _wait(application, committed)
    frames.append(controller.document.current.copy())

    inspector.set_mode("zone")
    previewed = QSignalSpy(coordinator.preview_ready)
    window._zone_pointer_event("down", (2, 2))
    window._zone_pointer_event("up", None)
    assert _wait(application, previewed)
    selected = frozenset(controller.zone_cells())
    committed = QSignalSpy(coordinator.commit_succeeded)
    inspector.zone_editor.apply_button.click()
    assert _wait(application, committed)
    frames.append(controller.document.current.copy())

    assert controller.document.state.cursor == 4
    assert controller.document.state.operation_count == 4
    for expected in reversed(frames[:-1]):
        _history(application, window, window.status_bar.undo_button.click)
        application.processEvents()
        assert np.array_equal(controller.document.current, expected)
    assert controller.document.state.cursor == 0

    for expected in frames[1:]:
        _history(application, window, window.status_bar.redo_button.click)
        application.processEvents()
        assert np.array_equal(controller.document.current, expected)
    assert controller.document.state.cursor == 4
    assert controller.zone_cells() == set(selected)
    assert window.preview_view.overlay_item._cells == selected
    window.close()


def test_footer_history_actions_keep_full_labels_when_context_grows():
    application, _controller, window, _source = _window()
    window.status_context_label.setText(
        "| MODE KERNEL | IMAGE 720x480 | HISTORY 14/14 | " + "LONG CONTEXT " * 20
    )
    application.processEvents()

    row = window.status_bar.undo_button.parentWidget()
    shortcuts = window.status_bar.findChild(
        type(window.status_label), "footer-shortcuts"
    )
    assert row is not None and shortcuts is not None
    # The wide footer needs one shortcut line. sizeHint() assumes a narrower
    # preferred width and can report a taller wrapped layout than is rendered.
    assert window.status_bar.height() >= window.status_bar.minimumSizeHint().height()
    assert row.geometry().bottom() < shortcuts.geometry().top()
    for button in (window.status_bar.undo_button, window.status_bar.redo_button):
        assert button.width() >= button.sizeHint().width()
        assert button.height() >= button.sizeHint().height()
        assert button.geometry().right() <= row.width()
        assert button.geometry().bottom() <= row.rect().bottom()
    window.close()
