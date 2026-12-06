import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QSignalSpy, QTest

from kernelft.domain.operations import MaskFilterOperation, ZoneFilterOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow


def _wait(application, spy, timeout=1.5):
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


def _source() -> np.ndarray:
    y, x = np.indices((48, 72))
    return np.stack(((x * 7 + y) % 256, (x * 3 + y * 5) % 256, (x + y * 11) % 256), axis=2).astype(np.uint8)


def test_zone_controller_preserves_modes_drafts_and_existing_operations():
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    controller.accept_loaded(Path("zone-controller.png"), source)
    controller.set_active_mode("zone")

    assert controller.handle_zone_pointer("down", (4, 4))
    controller.handle_zone_pointer("up", None)
    assert controller.zone_cells() == {(0, 0)}
    operation = controller.zone_operation()
    assert isinstance(operation, ZoneFilterOperation)
    assert operation.grid_size == 3
    assert operation.cells == frozenset({(0, 0)})

    controller.set_zone_mode("custom")
    controller.set_custom_grid_size(11)
    assert controller.zone_mode == "custom"
    assert controller._zone_size() == 11
    controller.set_custom_grid_size(48)
    assert controller._zone_size() == 48
    with pytest.raises(ValueError, match="2 to 48"):
        controller.set_custom_grid_size(49)
    assert controller.zone_cells() == set()
    controller.select_all_zones()
    assert controller.zone_selection_count() == 48 * 48
    controller.invert_zone_selection()
    assert controller.zone_selection_count() == 0

    controller.set_zone_mode("pixel")
    controller.handle_zone_pointer("down", (10, 12))
    controller.handle_zone_pointer("up", None)
    pixel_operation = controller.zone_operation()
    assert isinstance(pixel_operation, MaskFilterOperation)
    assert pixel_operation.mask.to_array().sum() == 1


def test_zone_preview_overlay_and_commit_use_image_coordinates(tmp_path, monkeypatch):
    application = create_application(["qt-zone-selection-test"])
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    source = _source()
    document = controller.accept_loaded(Path("zone-ui.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("zone-ui.png"), document)
    window.resize(1080, 680)
    window.show()
    window.editor_inspector.set_mode("zone")
    application.processEvents()

    view = window.preview_view
    assert view.selection_enabled
    assert view.source_size == (72, 48)
    center = view.image_point_at(view.viewport().rect().center())
    assert center is not None
    assert 0 <= center.x() < 72 and 0 <= center.y() < 48

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    overlay_updates = []
    update_overlay = window._update_zone_overlay

    def record_overlay():
        overlay_updates.append(True)
        update_overlay()

    monkeypatch.setattr(window, "_update_zone_overlay", record_overlay)
    window._zone_pointer_event("down", (71, 47))
    assert len(overlay_updates) == 1
    window._zone_pointer_event("up", None)
    assert _wait(application, previewed)
    assert isinstance(previewed.at(0)[0], ZoneFilterOperation)
    assert controller.zone_cells() == {(2, 2)}
    assert view.overlay_item.isVisible()
    assert view.overlay_item.source_size == (72, 48)
    expected = controller.zone_operation().apply(source, source, processor)
    assert np.array_equal(previewed.at(0)[1], expected)
    assert np.array_equal(document.current, source)

    committed = QSignalSpy(window.edit_coordinator.commit_succeeded)
    window.editor_inspector.zone_editor.apply_button.click()
    assert _wait(application, committed)
    assert document.state.operation_count == 1
    assert controller.zone_dirty["grid:3"] is False
    window.close()


def test_zone_mode_actions_match_textual_clear_all_invert():
    application = create_application(["qt-zone-actions-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    document = controller.accept_loaded(Path("zone-actions.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("zone-actions.png"), document)
    window.editor_inspector.set_mode("zone")
    application.processEvents()
    pane = window.editor_inspector.zone_editor

    pane.all_button.click()
    assert controller.zone_selection_count() == 9
    pane.invert_button.click()
    assert controller.zone_selection_count() == 0
    pane.all_button.click()
    pane.clear_button.click()
    assert controller.zone_selection_count() == 0
    window.close()


def test_zone_grid_modes_preserve_drafts_and_drag_can_erase():
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    controller.accept_loaded(Path("zone-grid-modes.png"), source)
    controller.set_active_mode("zone")

    snapshots: dict[str, frozenset[tuple[int, int]]] = {}
    for mode in ("3", "5", "7", "9"):
        controller.set_zone_mode(mode)
        assert controller.handle_zone_pointer("down", (0, 0))
        assert controller.handle_zone_pointer("move", (71, 47))
        controller.handle_zone_pointer("up", None)
        cells = frozenset(controller.zone_cells())
        size = int(mode)
        assert (0, 0) in cells
        assert (size - 1, size - 1) in cells
        assert len(cells) >= size
        operation = controller.zone_operation()
        assert isinstance(operation, ZoneFilterOperation)
        assert operation.grid_size == size
        assert operation.cells == cells
        snapshots[mode] = cells

    for mode, cells in snapshots.items():
        controller.set_zone_mode(mode)
        assert frozenset(controller.zone_cells()) == cells

    controller.set_zone_mode("7")
    assert controller.handle_zone_pointer("down", (0, 0))
    assert controller.handle_zone_pointer("move", (71, 47))
    controller.handle_zone_pointer("up", None)
    assert controller.zone_cells() == set()

    controller.set_zone_mode("pixel")
    assert controller.handle_zone_pointer("down", (1, 8))
    assert controller.handle_zone_pointer("move", (20, 8))
    controller.handle_zone_pointer("up", None)
    assert controller.zone_selection_count() == 20
    assert isinstance(controller.zone_operation(), MaskFilterOperation)

    assert controller.handle_zone_pointer("down", (1, 8))
    assert controller.handle_zone_pointer("move", (20, 8))
    controller.handle_zone_pointer("up", None)
    assert controller.zone_selection_count() == 0


def test_zone_controls_match_editor_palette_and_real_viewport_pointer():
    application = create_application(["qt-zone-viewport-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    document = controller.accept_loaded(Path("zone-viewport.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("zone-viewport.png"), document)
    window.resize(900, 600)
    window.show()
    window.editor_inspector.set_mode("zone")
    application.processEvents()

    pane = window.editor_inspector.zone_editor
    assert set(pane.mode_buttons) == {"3", "5", "7", "9", "custom"}
    assert pane.custom_grid.maximum() == 48
    assert pane.width() <= window.editor_inspector.zone_scroll.viewport().width()
    pane.mode_buttons["5"].click()
    application.processEvents()
    assert controller.zone_mode == "5"
    assert pane.mode_buttons["5"].property("active") is True
    assert window.preview_view.overlay_item._grid_size == 5

    zone_slider = next(iter(pane.filter_controls.parameter_controls.values())).slider
    editor_slider = window.editor_inspector.tone_controls.controls["Red"].slider
    assert zone_slider.palette().color(zone_slider.backgroundRole()).name() == (
        editor_slider.palette().color(editor_slider.backgroundRole()).name()
    )

    pane.filter_controls.selector.setCurrentIndex(
        pane.filter_controls.selector.findData("Scharr")
    )
    application.processEvents()
    direction = pane.filter_controls.parameter_controls["direction"]
    direction.combo.setCurrentIndex(direction.combo.findData("X"))
    application.processEvents()
    assert controller.selected_filter == "Scharr"
    assert controller.filter_values["Scharr"]["direction"] == "X"

    previewed = QSignalSpy(window.edit_coordinator.preview_ready)
    display = window.preview_view.display_rect()
    target = QPoint(
        display.left() + int(display.width() * 0.9),
        display.top() + int(display.height() * 0.9),
    )
    QTest.mouseClick(
        window.preview_view.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        target,
    )
    assert _wait(application, previewed)
    operation = previewed.at(0)[0]
    assert isinstance(operation, ZoneFilterOperation)
    assert operation.name == "Scharr"
    assert dict(operation.parameters)["direction"] == "X"
    assert controller.zone_cells() == {(4, 4)}
    assert window.preview_view.overlay_item._cells == frozenset({(4, 4)})
    expected = operation.apply(source, source, controller.processor)
    assert np.array_equal(previewed.at(0)[1], expected)

    pane.custom_grid.setValue(48)
    pane.set_custom_button.click()
    application.processEvents()
    assert controller.zone_mode == "custom"
    assert controller.zone_grid_size == 48
    assert pane.mode_buttons["custom"].property("active") is True
    assert window.preview_view.overlay_item._grid_size == 48
    window.close()


def test_zone_rectangle_selects_and_erases_grid_cells_and_pixels():
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    controller.accept_loaded(Path("zone-rectangle.png"), source)
    controller.set_active_mode("zone")
    controller.set_zone_mode("5")

    assert controller.handle_zone_rectangle((0, 0), (60, 35))
    assert controller.zone_cells() == {
        (row, column)
        for row in range(4)
        for column in range(5)
    }
    assert controller.handle_zone_rectangle((0, 0), (60, 35))
    assert controller.zone_cells() == set()

    controller.set_zone_mode("pixel")
    assert controller.handle_zone_rectangle((1, 2), (5, 4))
    assert controller.zone_selection_count() == 15
    assert controller.handle_zone_rectangle((1, 2), (5, 4))
    assert controller.zone_selection_count() == 0


def test_zone_grid_toggle_and_right_drag_rectangle_use_the_native_view():
    application = create_application(["qt-zone-rectangle-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = _source()
    document = controller.accept_loaded(Path("zone-rectangle-ui.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("zone-rectangle-ui.png"), document)
    window.resize(900, 600)
    window.show()
    window.editor_inspector.set_mode("zone")
    application.processEvents()

    pane = window.editor_inspector.zone_editor
    view = window.preview_view
    pane.grid_button.click()
    application.processEvents()
    assert pane.grid_visible is False
    assert view.overlay_item.isVisible() is False
    pane.grid_button.click()
    application.processEvents()
    assert pane.grid_visible is True

    pane.mode_buttons["5"].click()
    application.processEvents()
    display = view.display_rect()
    start = QPoint(
        display.left() + int(display.width() * 0.05),
        display.top() + int(display.height() * 0.05),
    )
    end = QPoint(
        display.left() + int(display.width() * 0.85),
        display.top() + int(display.height() * 0.75),
    )
    QTest.mousePress(
        view.viewport(), Qt.MouseButton.RightButton,
        Qt.KeyboardModifier.NoModifier, start,
    )
    QTest.mouseMove(view.viewport(), end)
    QTest.mouseRelease(
        view.viewport(), Qt.MouseButton.RightButton,
        Qt.KeyboardModifier.NoModifier, end,
    )
    application.processEvents()

    assert controller.zone_cells()
    assert view.overlay_item.isVisible()
    assert view.overlay_item._selection_rect is None
    window.close()
