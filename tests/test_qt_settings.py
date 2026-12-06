import json
import inspect
import os
from dataclasses import replace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from kernelft.application.settings_service import SettingsService
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QDialog, QLabel, QMessageBox, QPushButton, QSpinBox

from kernelft.domain.models import (
    AppSettings,
    AppearanceSettings,
    GeneralSettings,
    ZoneSettings,
)
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.settings import JsonSettingsRepository
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views.settings_view import SettingsDecisionDialog, SettingsView
from kernelft.ui.themes import ThemeManager


class CountingSettingsRepository:
    def __init__(self, settings=None, *, fail=False):
        self.settings = settings or AppSettings()
        self.fail = fail
        self.save_count = 0

    def load(self):
        return self.settings

    def save(self, settings):
        self.save_count += 1
        if self.fail:
            raise OSError("settings are read-only")
        self.settings = settings


def test_schema_v1_is_migrated_without_losing_internal_state(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({
        "theme": "terminal_dark",
        "legacy_import_complete": True,
        "extra": {"kept": "yes"},
    }), encoding="utf-8")

    loaded = JsonSettingsRepository(path).load()

    assert loaded.schema_version == 4
    assert loaded.appearance.theme == "terminal_dark"
    assert loaded.legacy_import_complete is True
    assert loaded.extra == {"kept": "yes"}
    assert loaded.zones.custom_grid_maximum == 48


def test_reconstruction_token_limit_defaults_and_persists(tmp_path):
    repository = JsonSettingsRepository(tmp_path / "settings.json")
    assert repository.load().ai.text_token_limit == 200
    original = repository.load()
    repository.save(replace(original, ai=replace(original.ai, text_token_limit=400)))
    assert repository.load().ai.text_token_limit == 400
    payload = json.loads(repository.path.read_text(encoding="utf-8"))
    payload["ai"]["text_token_limit"] = 999
    repository.path.write_text(json.dumps(payload), encoding="utf-8")
    assert repository.load().ai.text_token_limit == 200


def test_reconstruction_token_limit_ui_updates_runtime(tmp_path):
    create_application(["qt-settings-reconstruction-tokens"])
    service = SettingsService(JsonSettingsRepository(tmp_path / "settings.json"))
    window = MainWindow(QtDocumentController(OpenCVImageProcessor()), settings_service=service)
    page = window.settings_view
    page.set_category("ai")
    assert [page.text_token_limit.itemData(index) for index in range(page.text_token_limit.count())] == [100, 200, 300, 400]
    page.text_token_limit.setCurrentIndex(page.text_token_limit.findData(300))
    page._apply("ai")
    assert service.current.ai.text_token_limit == 300
    assert window.reconstruction_coordinator.token_limit == 300
    assert "0/300" in window.reconstruction_view.token_limit_label.text()
    window.close()


def test_settings_apply_is_scoped_and_reset_preserves_user_state(tmp_path):
    service = SettingsService(JsonSettingsRepository(tmp_path / "settings.json"))
    service.current = service.apply_category(
        "appearance", AppearanceSettings(theme="nord")
    )
    original_general = service.current.general
    service.apply_category(
        "zones", ZoneSettings(custom_grid_default=12, custom_grid_maximum=99)
    )

    assert service.current.appearance.theme == "nord"
    assert service.current.general == original_general
    assert service.current.zones.custom_grid_maximum == 99

    reset = service.reset_all()
    assert reset.zones.custom_grid_maximum == 48
    assert reset.appearance.theme == "blue_amber"


def test_settings_page_applies_zone_policy_without_clipping_active_draft(tmp_path):
    application = create_application(["qt-settings-zone-test"])
    repository = JsonSettingsRepository(tmp_path / "settings.json")
    service = SettingsService(repository)
    service.apply_category(
        "zones", ZoneSettings(custom_grid_default=10, custom_grid_maximum=99)
    )
    controller = QtDocumentController(OpenCVImageProcessor(), custom_grid_maximum=99)
    controller.set_custom_grid_size(80)
    manager = ThemeManager(repository)
    window = MainWindow(controller, theme_manager=manager, settings_service=service)
    window.show()
    window._show_page("settings")
    page = window.settings_view
    page.set_category("zones")
    page.zone_default.setValue(10)
    page.zone_maximum.setValue(48)
    page.zone_grid_visible.setChecked(False)
    page._apply("zones")
    application.processEvents()

    assert controller.custom_grid_size == 80
    assert controller.custom_grid_maximum == 48
    assert window._zone_grid_visible is False
    assert window.editor_inspector.zone_editor.custom_grid.maximum() == 80
    with pytest.raises(ValueError, match="2 to 48"):
        controller.set_custom_grid_size(49)
    controller.set_custom_grid_size(40)
    window.editor_inspector.zone_editor.sync_from_controller(controller)
    window.editor_inspector.zone_editor.settle_custom_grid_policy(48)
    assert window.editor_inspector.zone_editor.custom_grid.maximum() == 48
    window.close()


def test_appearance_cancel_restores_committed_theme(tmp_path):
    application = create_application(["qt-settings-theme-cancel-test"])
    repository = JsonSettingsRepository(tmp_path / "settings.json")
    service = SettingsService(repository)
    manager = ThemeManager(repository)
    window = MainWindow(theme_manager=manager, settings_service=service)
    window.show()
    view = window.settings_view
    view.set_category("appearance")
    view.appearance_theme.setCurrentIndex(
        view.appearance_theme.findData("tokyo_night")
    )
    application.processEvents()
    assert "#1A1B26" in window.styleSheet()

    view._cancel("appearance")
    application.processEvents()
    assert view.appearance_theme.currentData() == "blue_amber"
    assert repository.load().appearance.theme == "blue_amber"
    window.close()


def test_settings_categories_and_reserved_pages_remain_available():
    application = create_application(["qt-settings-categories-test"])
    window = MainWindow()
    window.show()
    window._show_page("settings")
    view = window.settings_view
    reserved = (
        view.ai_threads.currentData(),
        view.ai_tile_size.currentData(),
        view.ai_enabled.isChecked(),
        view.preferred_model.text(),
        view.ai_provider.currentData(),
        view.hide_cpu_warning.isChecked(),
        view.hide_fidelity_warning.isChecked(),
    )

    assert tuple(view._category_buttons) == (
        "general", "appearance", "zones", "filters", "performance", "ai", "warnings", "reset"
    )
    for key, _label in view.CATEGORIES:
        view.set_category(key)
        application.processEvents()
        assert view.stack.currentWidget() is view._pages[key]

    view.set_category("general")
    view.startup_page.setCurrentIndex(view.startup_page.findData("docs"))
    assert view._apply("general") is True
    assert reserved == (
        view.ai_threads.currentData(),
        view.ai_tile_size.currentData(),
        view.ai_enabled.isChecked(),
        view.preferred_model.text(),
        view.ai_provider.currentData(),
        view.hide_cpu_warning.isChecked(),
        view.hide_fidelity_warning.isChecked(),
    )
    window.close()


def test_settings_theme_preview_and_apply_writes_once():
    application = create_application(["qt-settings-theme-sync-test"])
    repository = CountingSettingsRepository()
    service = SettingsService(repository)
    manager = ThemeManager(repository)
    window = MainWindow(theme_manager=manager, settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    view.set_category("appearance")

    view.appearance_theme.setCurrentIndex(view.appearance_theme.findData("tokyo_night"))
    application.processEvents()
    assert view.appearance_theme.currentData() == "tokyo_night"
    assert repository.save_count == 0
    assert repository.settings.appearance.theme == "blue_amber"
    assert "#1A1B26" in window.styleSheet()

    view.appearance_theme.setCurrentIndex(view.appearance_theme.findData("nord"))
    application.processEvents()
    assert view.appearance_theme.currentData() == "nord"
    assert repository.save_count == 0
    assert view._apply("appearance") is True
    assert repository.save_count == 1
    assert repository.settings.appearance.theme == "nord"
    assert view.has_pending_changes is False
    assert view._apply("appearance") is True
    assert repository.save_count == 1
    window.close()


def test_pending_controls_cancel_and_page_restore_use_one_global_draft():
    application = create_application(["qt-settings-global-draft-test"])
    repository = CountingSettingsRepository()
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    general_apply = view._action_buttons["general"][2]
    general_cancel = view._action_buttons["general"][1]
    assert general_apply.isEnabled() is False
    assert general_cancel.isEnabled() is False

    view.startup_page.setCurrentIndex(view.startup_page.findData("docs"))
    view.appearance_theme.setCurrentIndex(view.appearance_theme.findData("dracula"))
    application.processEvents()
    assert view.has_pending_changes is True
    assert view._pending_count == 2
    assert general_apply.isEnabled() is True
    assert general_cancel.isEnabled() is True
    view.set_category("zones")
    assert view.appearance_theme.currentData() == "dracula"

    view._restore_draft("general")
    assert view.startup_page.currentData() == "editor"
    assert view.appearance_theme.currentData() == "dracula"
    assert repository.save_count == 0
    view._cancel("zones")
    application.processEvents()
    assert view.appearance_theme.currentData() == "blue_amber"
    assert view.appearance_theme.currentData() == "blue_amber"
    assert view.has_pending_changes is False
    assert "CHANGES DISCARDED" in window.status_context_label.text()
    window.close()


def test_invalid_grid_is_explained_and_cannot_be_applied():
    application = create_application(["qt-settings-grid-validation-test"])
    repository = CountingSettingsRepository()
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    view.set_category("zones")
    view.zone_default.setValue(60)
    view.zone_maximum.setValue(48)
    application.processEvents()

    assert view.zone_default.text() == "60 × 60"
    assert view.zone_maximum.text() == "48 × 48"
    assert view.draft_is_valid is False
    assert view.zones_error.text() == "DEFAULT GRID CANNOT EXCEED MAXIMUM GRID"
    assert view._action_buttons["zones"][2].isEnabled() is False
    assert view._apply("zones") is False
    assert repository.save_count == 0
    window.close()


def test_back_confirmation_can_remain_discard_or_apply(monkeypatch):
    application = create_application(["qt-settings-back-confirmation-test"])
    repository = CountingSettingsRepository()
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    view.startup_page.setCurrentIndex(view.startup_page.findData("docs"))

    monkeypatch.setattr(view, "ask_pending_exit", lambda: "remain")
    window._request_page("editor")
    assert window._current_page == "settings"
    assert view.has_pending_changes is True

    monkeypatch.setattr(view, "ask_pending_exit", lambda: "discard")
    window._request_page("editor")
    assert window._current_page == "editor"
    assert repository.save_count == 0

    window._show_page("settings")
    view.startup_page.setCurrentIndex(view.startup_page.findData("gallery"))
    monkeypatch.setattr(view, "ask_pending_exit", lambda: "apply")
    window._request_page("editor")
    assert window._current_page == "editor"
    assert repository.save_count == 1
    assert repository.settings.general.startup_page == "gallery"
    window.close()


def test_save_failure_keeps_draft_and_settings_open():
    application = create_application(["qt-settings-save-failure-test"])
    repository = CountingSettingsRepository(fail=True)
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    view.startup_page.setCurrentIndex(view.startup_page.findData("docs"))

    assert view._apply("general") is False
    application.processEvents()
    assert window._current_page == "settings"
    assert view.startup_page.currentData() == "docs"
    assert view.has_pending_changes is True
    assert service.current.general.startup_page == "editor"
    assert "SETTINGS COULD NOT BE SAVED" in window.status_context_label.text()
    window.close()


def test_unknown_top_level_and_nested_settings_survive_save(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({
        "schema_version": 2,
        "general": {"startup_page": "editor", "future_general": {"keep": True}},
        "future_root": ["keep", 7],
    }), encoding="utf-8")
    repository = JsonSettingsRepository(path)
    service = SettingsService(repository)

    service.apply_category(
        "general",
        GeneralSettings(
            startup_page="docs",
            default_gallery_format=service.current.general.default_gallery_format,
            remember_last_folders=service.current.general.remember_last_folders,
        ),
    )

    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["future_root"] == ["keep", 7]
    assert payload["general"]["future_general"] == {"keep": True}
    assert payload["general"]["startup_page"] == "docs"


def test_settings_footer_shortcuts_focus_and_title_are_contextual():
    application = create_application(["qt-settings-context-test"])
    window = MainWindow()
    window.resize(900, 600)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    view.set_category("ai")
    view.preferred_model.setFocus()
    application.processEvents()
    QTest.keyClicks(view.preferred_model, "qegd")
    QTest.keyClick(view.preferred_model, Qt.Key.Key_Escape)
    application.processEvents()

    assert window.windowTitle() == "KERNEL STUDIO — IMAGE PROCESSING WORKSTATION"
    assert window._current_page == "settings"
    assert window.isVisible()
    assert view.preferred_model.isReadOnly()
    assert view.preferred_model.text() == ""
    assert not view.ai_provider.isEnabled()
    assert "^ENTER Apply" in window.status_bar.shortcuts_label.text()
    assert "^S Save" not in window.status_bar.shortcuts_label.text()
    assert "Undo" not in window.status_bar.shortcuts_label.text()
    assert window.status_bar.undo_button.isHidden()
    assert window.status_bar.redo_button.isHidden()
    assert view.findChild(QMessageBox) is None
    assert issubclass(SettingsDecisionDialog, QDialog)
    assert "QMessageBox" not in inspect.getsource(SettingsView)
    window.close()


def test_restore_all_requires_confirmation_and_preserves_user_state(monkeypatch):
    application = create_application(["qt-settings-reset-confirmation-test"])
    initial = AppSettings(
        general=GeneralSettings(startup_page="docs"),
        extra={"last_open_dir": "C:/images", "future": {"keep": True}},
        legacy_import_complete=True,
    )
    repository = CountingSettingsRepository(initial)
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    window.show()
    window._show_page("settings")
    view = window.settings_view

    monkeypatch.setattr(view, "ask_reset_all", lambda: False)
    view._reset_all()
    assert repository.save_count == 0
    assert repository.settings.general.startup_page == "docs"

    monkeypatch.setattr(view, "ask_reset_all", lambda: True)
    view._reset_all()
    application.processEvents()
    assert repository.save_count == 1
    assert repository.settings.general == AppSettings().general
    assert repository.settings.extra == initial.extra
    assert repository.settings.legacy_import_complete is True
    assert "ALL SETTINGS RESTORED" in window.status_context_label.text()
    window.close()


def test_settings_layout_fits_supported_small_window_without_horizontal_scroll():
    application = create_application(["qt-settings-small-layout-test"])
    window = MainWindow()
    window.resize(900, 600)
    window.show()
    window._show_page("settings")
    view = window.settings_view
    for category in ("general", "appearance", "zones", "performance", "ai", "warnings"):
        view.set_category(category)
        application.processEvents()
        page = view._pages[category]
        assert page.horizontalScrollBar().maximum() == 0
        assert page.widget().width() == page.viewport().width()
    assert view.findChild(QDialog) is None
    window.close()


def test_settings_ascii_checks_and_grid_steps_have_no_native_indicators():
    application = create_application(["qt-settings-ascii-inputs-test"])
    window = MainWindow()
    window.show()
    window._show_page("settings")
    view = window.settings_view
    application.processEvents()

    for control in (view.remember_folders, view.zone_grid_visible, view.ai_enabled, view.hide_cpu_warning, view.hide_fidelity_warning):
        assert isinstance(control, QPushButton)
        assert control.isCheckable()
        assert control.text().startswith("[x]" if control.isChecked() else "[ ]")
        assert control.property("role") == "ascii-checkbox"

    assert view.zone_default.buttonSymbols() == QSpinBox.ButtonSymbols.NoButtons
    assert view.zone_maximum.buttonSymbols() == QSpinBox.ButtonSymbols.NoButtons
    before = view.zone_default.value()
    view.findChild(QPushButton, "settings-zone-default-increment").click()
    assert view.zone_default.value() == before + 1
    view.findChild(QPushButton, "settings-zone-default-decrement").click()
    assert view.zone_default.value() == before
    assert "Existing history is kept." in view.findChild(
        QLabel, "settings-remember-folders-help"
    ).text()
    window.close()


def test_warning_settings_apply_cancel_restore_and_reload():
    application = create_application(["warning-settings-test"])
    repository = CountingSettingsRepository()
    service = SettingsService(repository)
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=service)
    view = window.settings_view
    neural = window.neural_edge_view
    assert not neural.cpu_warning.isHidden()
    assert not neural.fidelity_warning.isHidden()
    view.hide_cpu_warning.setChecked(True)
    assert not neural.cpu_warning.isHidden()
    view._cancel("warnings")
    assert not view.hide_cpu_warning.isChecked()
    view.hide_cpu_warning.setChecked(True)
    view.hide_fidelity_warning.setChecked(True)
    assert view._apply("warnings")
    assert neural.cpu_warning.isHidden() and neural.fidelity_warning.isHidden()
    assert repository.settings.warnings.suppress_ai_cpu_warning
    window.close()
    reopened = MainWindow(theme_manager=ThemeManager(repository), settings_service=SettingsService(repository))
    assert reopened.neural_edge_view.cpu_warning.isHidden()
    assert reopened.neural_edge_view.fidelity_warning.isHidden()
    reopened.settings_view._restore_draft("warnings")
    assert reopened.neural_edge_view.cpu_warning.isHidden()
    assert reopened.settings_view._apply("warnings")
    assert not reopened.neural_edge_view.cpu_warning.isHidden()
    assert not reopened.neural_edge_view.fidelity_warning.isHidden()
    reopened.close()
    application.processEvents()


def test_saved_thread_count_survives_on_smaller_machine(monkeypatch):
    from kernelft.domain.models import PerformanceSettings
    monkeypatch.setattr(os, "cpu_count", lambda: 2)
    application = create_application(["portable-threads-test"])
    repository = CountingSettingsRepository(AppSettings(performance=PerformanceSettings(ai_threads=32)))
    window = MainWindow(theme_manager=ThemeManager(repository), settings_service=SettingsService(repository))
    view = window.settings_view
    assert view.ai_threads.currentData() == 32
    assert not view.has_pending_changes
    view.remember_folders.setChecked(False)
    assert view._apply("general")
    assert repository.settings.performance.ai_threads == 32
    window.close()
    application.processEvents()
