import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtTest import QTest

from kernelft.domain.models import AppSettings, AppearanceSettings
from kernelft.domain.operations import FilterOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import apply_stylesheet, create_application, load_stylesheet
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views import SaveGalleryDialog
from kernelft.ui.themes import THEMES, ThemeManager
from kernelft.infrastructure.settings import JsonSettingsRepository


def test_theme_selector_reuses_shared_palette_and_persists_choice(tmp_path):
    application = create_application(["qt-theme-test"])
    manager = ThemeManager(JsonSettingsRepository(tmp_path / "settings.json"))
    window = MainWindow(theme_manager=manager)
    window.show()
    window._select_recent_theme("terminal_dark")
    application.processEvents()

    assert manager.current.key == "terminal_dark"
    assert JsonSettingsRepository(tmp_path / "settings.json").load().theme == "terminal_dark"
    assert "#050505" in window.styleSheet()
    window.close()


def test_navigation_shortcuts_respect_text_entry_focus():
    application = create_application(["qt-shortcut-focus-test"])
    window = MainWindow()
    window.show()
    window._show_page("gallery")
    search = window.gallery_view.search_edit
    search.setFocus()
    application.processEvents()

    # Exercise real key events: command letters and Q/Esc remain native text input.
    QTest.keyClicks(search, "qegd")
    QTest.keyClick(search, Qt.Key.Key_Escape)
    application.processEvents()
    assert search.text() == "qegd"
    assert window._current_page == "gallery"
    assert window.isVisible()

    search.clearFocus()
    window.setFocus()
    QTest.keyClick(window, Qt.Key.Key_D)
    application.processEvents()
    assert window._current_page == "docs"
    QTest.keyClick(window, Qt.Key.Key_E)
    application.processEvents()
    assert window._current_page == "editor"
    window.close()


def test_escape_back_action_returns_from_docs_and_kernel_mode():
    application = create_application(["qt-shortcut-back-test"])
    window = MainWindow()
    window.show()
    window._show_page("docs")
    application.processEvents()
    focused = window.docs_view._topic_buttons[window.docs_view.active_topic]
    assert application.focusWidget() is focused
    QTest.keyClick(focused, Qt.Key.Key_Escape)
    application.processEvents()
    assert window._current_page == "editor"
    window.close()


def test_every_shared_theme_renders_complete_qss():
    for key, palette in THEMES.items():
        stylesheet = load_stylesheet(key)
        assert "@" not in stylesheet
        assert palette.background in stylesheet
        assert palette.accent in stylesheet
        assert palette.text in stylesheet


def test_cached_theme_application_skips_an_identical_window_repolish():
    application = create_application(["qt-theme-cache-test"])
    window = MainWindow()
    window.show()
    application.processEvents()

    assert apply_stylesheet(window, "terminal_dark") is True
    stylesheet = window.styleSheet()
    assert apply_stylesheet(window, "terminal_dark") is False
    assert window.styleSheet() == stylesheet
    assert application.property("asciiPopupBackground") == THEMES["terminal_dark"].panel_alt
    dialog = SaveGalleryDialog(window)
    dialog.show()
    application.processEvents()
    assert dialog.palette().color(QPalette.ColorRole.Window).name().upper() == "#050505"
    assert dialog.palette().color(QPalette.ColorRole.WindowText).name().upper() == "#F5F5F5"
    dialog.close()
    window.close()


def test_theme_preview_coalesces_updates_to_the_latest_choice():
    application = create_application(["qt-theme-coalescing-test"])
    window = MainWindow()
    applied = []
    window._apply_theme = applied.append

    window._preview_theme("terminal_dark")
    window._preview_theme("nord")
    window._preview_theme("dracula")
    application.processEvents()

    assert applied == ["dracula"]
    window.close()


def test_theme_change_preserves_document_history_and_pixels(tmp_path):
    application = create_application(["qt-theme-history-test"])
    manager = ThemeManager(JsonSettingsRepository(tmp_path / "settings.json"))
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.random.default_rng(47).integers(0, 256, (18, 26, 3), dtype=np.uint8)
    document = controller.accept_loaded(Path("theme-history.png"), source)
    document.commit(FilterOperation("Blur"))
    confirmed = document.current.copy()
    window = MainWindow(controller, theme_manager=manager)
    window._present_document(Path("theme-history.png"), document)
    window.show()

    window._select_recent_theme("terminal_dark")
    application.processEvents()

    assert document.state.cursor == 1
    assert document.state.operation_count == 1
    np.testing.assert_array_equal(document.current, confirmed)
    assert "MODE EDITOR" in window.status_context_label.text()
    assert "IMAGE 26x18" in window.status_context_label.text()
    assert "HISTORY 1/1" in window.status_context_label.text()
    assert "SETTINGS SAVED" in window.status_context_label.text()
    window.close()


class _FailingSettingsRepository:
    def load(self):
        return AppSettings(appearance=AppearanceSettings(theme="blue_amber"))

    def save(self, _settings):
        raise OSError("settings are read-only")


def test_failed_theme_persistence_rolls_back_manager_selector_and_qss():
    application = create_application(["qt-theme-rollback-test"])
    manager = ThemeManager(_FailingSettingsRepository())
    window = MainWindow(theme_manager=manager)
    window.show()
    original_application_stylesheet = application.styleSheet()
    original_window_stylesheet = window.styleSheet()

    window._select_recent_theme("terminal_dark")
    application.processEvents()

    assert manager.current.key == "blue_amber"
    assert window.settings_view.appearance_theme.currentData() == "blue_amber"
    assert window._applied_theme_key == "blue_amber"
    assert application.styleSheet() == original_application_stylesheet
    assert window.styleSheet() == original_window_stylesheet
    assert "ERROR" in window.status_label.text()
    assert "settings are read-only" in window.status_context_label.text()
    window.close()


def test_save_and_apply_shortcuts_are_global_but_do_not_steal_editor_input(monkeypatch):
    application = create_application(["qt-save-apply-shortcut-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.full((12, 16, 3), 80, dtype=np.uint8)
    document = controller.accept_loaded(Path("shortcut.png"), source)
    window = MainWindow(controller)
    window._present_document(Path("shortcut.png"), document)
    window.show()
    application.processEvents()
    window._mode_changed("kernel")
    application.processEvents()
    calls = []
    monkeypatch.setattr(window, "_open_save_dialog", lambda _image: calls.append("save"))
    monkeypatch.setattr(window, "_apply_kernel", lambda: calls.append("apply"))

    cell = window.editor_inspector.kernel_editor.matrix._cells[(1, 1)]
    cell.setFocus()
    application.processEvents()
    assert application.focusWidget() is cell
    QTest.keyClick(cell, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier)
    QTest.keyClick(cell, Qt.Key.Key_Enter, Qt.KeyboardModifier.ControlModifier)
    application.processEvents()
    assert calls == []

    cell.clearFocus()
    window.setFocus()
    QTest.keyClick(window, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier)
    QTest.keyClick(window, Qt.Key.Key_Enter, Qt.KeyboardModifier.ControlModifier)
    application.processEvents()
    assert calls == ["save", "apply"]
    window.close()
