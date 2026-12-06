import os
from pathlib import Path
from threading import Event
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtGui import QImage
from PySide6.QtTest import QSignalSpy

from kernelft.domain.operations import FilterOperation
from tools.scharr_candidate import CandidateScharrProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.widgets import bgr_to_qimage
from tools.scharr_reference import LegacyScharrProcessor


def until(app, predicate, seconds=5):
    deadline = time.perf_counter() + seconds
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.001)
    assert predicate(), "Qt action did not complete"
    app.processEvents()


def shown(window):
    return window.preview_view.pixmap_item.pixmap().toImage().convertToFormat(QImage.Format.Format_RGB888)


@pytest.mark.parametrize("direction", ["X", "Y", "Magnitude"])
def test_scharr_ui_tone_zones_kernel_and_history_match_legacy(direction):
    app = create_application(["scharr-ui-test"])
    controller = QtDocumentController(CandidateScharrProcessor())
    source = np.random.default_rng(81).integers(0, 256, (67, 101, 3), np.uint8)
    doc = controller.accept_loaded(Path("scharr.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("scharr.png"), doc)
    window.show()
    app.processEvents()
    inspector = window.editor_inspector
    coordinator = window.edit_coordinator
    legacy = LegacyScharrProcessor()
    frames = [source.copy()]

    def preview(action):
        spy = QSignalSpy(coordinator.preview_ready)
        action()
        until(app, lambda: spy.count() > 0)
        expected = controller.pending_preview_operation().apply(doc.current, doc.source, legacy)
        np.testing.assert_array_equal(spy.at(spy.count() - 1)[1], expected)
        assert shown(window) == bgr_to_qimage(expected)
        assert window.preview_view.transform() == zoom

    def commit(action):
        expected = controller.pending_preview_operation().apply(doc.current, doc.source, legacy)
        spy = QSignalSpy(coordinator.commit_succeeded)
        action()
        until(app, lambda: spy.count() > 0)
        frames.append(expected)
        np.testing.assert_array_equal(doc.current, expected)
        assert shown(window) == bgr_to_qimage(expected)
        assert window.preview_view.transform() == zoom

    try:
        window.preview_view.scale(1.25, 1.25)
        zoom = window.preview_view.transform()
        selector = inspector.filter_controls.selector
        preview(lambda: selector.setCurrentIndex(selector.findData("Scharr")))
        combo = inspector.filter_controls.parameter_controls["direction"].combo
        if combo.currentData() != direction:
            preview(lambda: combo.setCurrentIndex(combo.findData(direction)))
        # A burst must present the final slider state without changing committed pixels.
        spin = inspector.filter_controls.parameter_controls["scale"].spin
        def burst():
            for value in (.2, .7, 1.2, .3):
                spin.setValue(value)
        preview(burst)
        np.testing.assert_array_equal(doc.current, source)
        commit(inspector.apply_filter_button.click)

        preview(lambda: inspector.tone_controls.controls["Red"].spin.setValue(1.1))
        preview(lambda: inspector.tone_controls.controls["Brightness"].spin.setValue(4))
        commit(inspector.apply_tone_button.click)

        inspector.set_mode("zone")
        app.processEvents()
        preview(lambda: (window._zone_pointer_event("down", (50, 30)),
                         window._zone_pointer_event("up", None)))
        assert window.preview_view.overlay_item.isVisible()
        commit(inspector.zone_editor.apply_button.click)

        inspector.set_mode("kernel")
        preset = inspector.kernel_editor.preset_selector
        preview(lambda: preset.setCurrentIndex(preset.findData("Sharpen")))
        commit(inspector.kernel_editor.apply_button.click)

        for target in list(range(len(frames) - 2, -1, -1)) + list(range(1, len(frames))):
            action = window._undo if target < doc.cursor else window._redo
            spy = QSignalSpy(coordinator.history_succeeded)
            action()
            until(app, lambda: spy.count() > 0)
            np.testing.assert_array_equal(doc.current, frames[target])
            assert shown(window) == bgr_to_qimage(frames[target])
            assert window.preview_view.transform() == zoom
        np.testing.assert_array_equal(doc.source, source)
    finally:
        window.close()
        assert coordinator.wait_for_done(5000)
        app.processEvents()


@pytest.mark.parametrize("close_window", [False, True])
def test_inflight_scharr_cannot_replace_new_document_or_survive_close(close_window):
    entered, release = Event(), Event()
    class PausedScharr(CandidateScharrProcessor):
        def apply_filter(self, image, name, parameters=None):
            if name == "Scharr":
                entered.set()
                if not release.wait(5):
                    raise TimeoutError("Scharr test gate was not released")
            return super().apply_filter(image, name, parameters)

    app = create_application(["scharr-stale-test"])
    controller = QtDocumentController(PausedScharr())
    source = np.zeros((37, 51, 3), np.uint8)
    old_doc = controller.accept_loaded(Path("old.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("old.png"), old_doc)
    coordinator = window.edit_coordinator
    spy = QSignalSpy(coordinator.preview_ready)
    try:
        coordinator.schedule_preview(FilterOperation("Scharr"), delay_ms=0)
        until(app, entered.is_set)
        if close_window:
            window.close()
        else:
            new_doc = controller.accept_loaded(Path("new.png"), np.full_like(source, 77))
            window._present_document(Path("new.png"), new_doc)
        release.set()
        assert coordinator.wait_for_done(5000)
        app.processEvents()
        assert spy.count() == 0
        if not close_window:
            assert controller.document is new_doc
            np.testing.assert_array_equal(new_doc.current, np.full_like(source, 77))
            assert shown(window) == bgr_to_qimage(new_doc.current)
    finally:
        release.set()
        window.close()
        assert coordinator.wait_for_done(5000)
        app.processEvents()
