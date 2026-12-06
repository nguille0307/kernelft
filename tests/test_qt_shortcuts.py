import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest, QSignalSpy
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.main_window import MainWindow


def test_contextual_help_and_neural_apply_keys():
    app = create_application(["shortcut-context"])
    window = MainWindow()
    window.show()
    window.activateWindow()
    try:
        for page in ("gallery", "docs", "settings", "neural_edge"):
            window._show_page(page)
            app.processEvents()
            text = window.status_bar.shortcuts_label.text()
            assert "Undo" not in text and "Redo" not in text and "Save" not in text
            assert ("Apply" in text) == (page in {"settings", "neural_edge"})
            assert window.status_bar.undo_button.isHidden()
        button = window.neural_edge_view.apply_button
        received = QSignalSpy(window.neural_edge_view.apply_requested)
        button.setEnabled(True)
        button.setFocus()
        app.processEvents()
        for key in (Qt.Key_Return, Qt.Key_Enter):
            QTest.keyClick(button, key, Qt.ControlModifier)
            app.processEvents()
        assert received.count() == 2
        button.setEnabled(False)
        window.apply_action.trigger()
        assert received.count() == 2
        window._show_page("editor")
        assert "Undo" in window.status_bar.shortcuts_label.text()
    finally:
        window.close()


def test_navigation_letters_remain_text_in_gallery_search():
    app = create_application(["shortcut-typing"])
    window = MainWindow()
    window.show()
    window.activateWindow()
    try:
        window._show_page("gallery")
        edit = window.gallery_view.search_edit
        edit.setFocus()
        app.processEvents()
        QTest.keyClicks(edit, "qegd")
        app.processEvents()
        assert edit.text() == "qegd"
        assert window._current_page == "gallery"
        assert window.isVisible()
    finally:
        window.close()


def test_settings_apply_from_focused_spinbox():
    app = create_application(["shortcut-settings-input"])
    window = MainWindow()
    window.show()
    window.activateWindow()
    try:
        window._show_page("settings")
        view = window.settings_view
        view.set_category("zones")
        view.zone_default.setValue(12)
        view.zone_default.setFocus()
        app.processEvents()
        assert view.has_pending_changes
        QTest.keyClick(view.zone_default, Qt.Key_Return, Qt.ControlModifier)
        app.processEvents()
        assert window.settings_service.current.zones.custom_grid_default == 12
        assert not view.has_pending_changes
    finally:
        window.close()
