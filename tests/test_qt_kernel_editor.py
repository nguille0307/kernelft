import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtTest import QSignalSpy, QTest

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views import SaveGalleryDialog


def _wait(application, spy, timeout=1.5):
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


def _window():
    application = create_application(["qt-kernel-editor-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.random.default_rng(23).integers(0, 256, (40, 52, 3), dtype=np.uint8)
    document = controller.accept_loaded(Path("kernel.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("kernel.png"), document)
    window.editor_inspector.set_mode("kernel")
    application.processEvents()
    return application, controller, window, source


def test_kernel_preset_preview_sizes_navigation_and_commit():
    application, controller, window, source = _window()
    inspector = window.editor_inspector
    assert inspector is not None and window.edit_coordinator is not None
    kernel = inspector.kernel_editor

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    kernel.preset_selector.setCurrentIndex(kernel.preset_selector.findData("Sharpen"))
    assert _wait(application, previewed)
    expected = controller.kernel_operation().apply(source, source, controller.processor)
    assert np.array_equal(previewed.at(0)[1], expected)
    assert controller.document is not None
    assert controller.document.state.operation_count == 0
    assert controller.kernel_dirty[3]

    kernel.size_buttons[7].click()
    application.processEvents()
    assert controller.kernel_size == 7
    assert kernel.matrix.size == 7
    assert kernel.matrix.selected_cell == (3, 3)

    kernel.matrix.focus_cell(0, 0)
    QTest.keyClick(kernel.matrix._cells[(0, 0)], Qt.Key.Key_Up)
    application.processEvents()
    assert kernel.matrix.selected_cell == (6, 0)
    kernel.matrix._cells[(6, 0)].setText("2.5")
    kernel.matrix._cells[(6, 0)]._finish_edit()
    application.processEvents()
    assert controller.kernel_drafts.matrix(7)[6][0] == 2.5

    committed = QSignalSpy(window.edit_coordinator.commit_succeeded)
    kernel.apply_button.click()
    assert _wait(application, committed)
    assert controller.document.state.operation_count == 1
    assert controller.kernel_dirty[7] is False
    window.close()


def test_apply_save_visibility_tracks_gallery_service():
    application = create_application(["qt-kernel-save-visibility-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    window_without = MainWindow(controller)
    assert not window_without.editor_inspector.kernel_editor.apply_save_button.isEnabled()
    window_without.close()

    window_with = MainWindow(controller, gallery_service=object())
    document = controller.accept_loaded(Path("kernel-save.png"), np.zeros((8, 9, 3), np.uint8))
    window_with._present_document(Path("kernel-save.png"), document)
    window_with.editor_inspector.set_mode("kernel")
    application.processEvents()
    assert window_with.editor_inspector.kernel_editor.apply_save_button.isEnabled()
    window_with.close()


def test_save_gallery_dialog_returns_existing_request_contract():
    application = create_application(["qt-save-dialog-test"])
    dialog = SaveGalleryDialog()
    dialog.name_edit.setText("  kernel   result ")
    dialog.date_edit.setText("2026-08-25 12:34:56")
    dialog._accept_request()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert dialog.save_request is not None
    assert dialog.save_request.display_name == "kernel result"
    assert dialog.save_request.image_format.value == "PNG"
    dialog.close()

def test_kernel_preset_renders_scharr_horizontal_and_matrix_is_centered():
    application, controller, window, _source = _window()
    inspector = window.editor_inspector
    assert inspector is not None
    kernel = inspector.kernel_editor
    kernel.preset_selector.setCurrentIndex(
        kernel.preset_selector.findData("Scharr Horizontal")
    )
    application.processEvents()

    expected = ((3.0, 0.0, -3.0), (10.0, 0.0, -10.0), (3.0, 0.0, -3.0))
    assert controller.kernel_matrix() == expected
    assert tuple(
        tuple(float(kernel.matrix._cells[(row, column)].text()) for column in range(3))
        for row in range(3)
    ) == expected

    panel = window.findChild(type(window.workspace_panel), "kernel-matrix-panel")
    assert panel is not None
    application.processEvents()
    matrix_center = kernel.matrix.geometry().center().x()
    body_center = panel.body.rect().center().x()
    assert abs(matrix_center - body_center) <= 3
    window.close()


def test_kernel_and_zone_navigation_buttons_share_inspector_modes():
    application, controller, window, _source = _window()
    inspector = window.editor_inspector
    assert inspector is not None
    inspector.set_mode("kernel")
    inspector.kernel_editor.zone_button.click()
    application.processEvents()
    assert inspector.mode == "zone"
    assert controller.active_mode == "zone"

    inspector.zone_editor.kernel_button.click()
    application.processEvents()
    assert inspector.mode == "kernel"
    assert controller.active_mode == "kernel"
    window.close()


def test_kernel_parameter_slider_uses_editor_slider_palette():
    application, _controller, window, _source = _window()
    inspector = window.editor_inspector
    assert inspector is not None
    application.processEvents()

    editor_slider = inspector.tone_controls.controls["Red"].slider
    kernel_slider = inspector.kernel_editor.parameter_controls["Intensity"].slider
    assert kernel_slider.palette().color(editor_slider.backgroundRole()).name() == (
        editor_slider.palette().color(editor_slider.backgroundRole()).name()
    )
    assert kernel_slider.palette().color(kernel_slider.foregroundRole()).name() == (
        editor_slider.palette().color(editor_slider.foregroundRole()).name()
    )
    window.close()


def test_7x7_matrix_and_parameter_values_clear_reserved_scrollbar_gutter():
    application, controller, window, _source = _window()
    window.resize(970, 606)
    inspector = window.editor_inspector
    inspector.set_mode("kernel")
    inspector.kernel_editor.size_buttons[7].click()
    window.show()
    application.processEvents()

    scroll = inspector.kernel_scroll
    viewport = scroll.viewport()
    matrix = inspector.kernel_editor.matrix
    last_cell = matrix._cells[(6, 6)]
    cell_right = last_cell.mapTo(viewport, last_cell.rect().bottomRight()).x()
    assert cell_right <= viewport.rect().right() - 8
    assert not scroll.horizontalScrollBar().isVisible()

    for control in inspector.kernel_editor.parameter_controls.values():
        value_right = control.spin.mapTo(
            viewport, control.spin.rect().bottomRight()
        ).x()
        assert value_right <= viewport.rect().right()
    assert scroll.verticalScrollBar().isVisible()
    window.close()


def test_kernel_scrollbar_appears_only_when_content_needs_scrolling():
    application, _controller, window, _source = _window()
    scroll = window.editor_inspector.kernel_scroll
    window.resize(1760, 1055)
    window.show()
    application.processEvents()
    assert scroll.verticalScrollBar().maximum() == 0
    assert not scroll.verticalScrollBar().isVisible()

    window.resize(900, 600)
    application.processEvents()
    assert scroll.verticalScrollBar().maximum() > 0
    assert scroll.verticalScrollBar().isVisible()
    window.close()
