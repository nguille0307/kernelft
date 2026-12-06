"""Settings page bridge: applying saved preferences to the running window, and themes."""

from __future__ import annotations

from dataclasses import replace

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from kernelft.domain.models import AppSettings
from kernelft.ui.messages import MessageCatalog
from kernelft.ui.themes import THEMES

from .base import ShellPart


class SettingsBridge(ShellPart):
    def __init__(self, window) -> None:
        super().__init__(window)
        self.applied_theme_key = window.theme_manager.current.key
        self._pending_theme_key: str | None = None
        self._theme_preview_timer = QTimer(window)
        self._theme_preview_timer.setSingleShot(True)
        self._theme_preview_timer.timeout.connect(self._apply_pending_theme)

    def connect(self, view) -> None:
        w = self.window
        view.back_requested.connect(lambda: w._request_page("editor"))
        view.category_applied.connect(self.settings_applied)
        view.all_reset.connect(self.settings_reset)
        view.theme_preview_requested.connect(w._preview_theme)
        view.theme_cancelled.connect(w._preview_theme)
        view.pending_changed.connect(self.pending_changed)
        view.feedback_requested.connect(self.feedback)

    # Themes -----------------------------------------------------------------

    def preview_theme(self, key: str) -> None:
        if key not in THEMES:
            return
        from kernelft.ui.qt.app import apply_popup_palette

        application = QApplication.instance()
        if isinstance(application, QApplication):
            apply_popup_palette(application, key)
        self._pending_theme_key = key
        # Let multiple selector updates in one event-loop turn collapse into
        # one expensive Qt repolish. A zero-delay timer remains visually immediate.
        self._theme_preview_timer.start(0)

    def _apply_pending_theme(self) -> None:
        key, self._pending_theme_key = self._pending_theme_key, None
        if key is not None:
            self.window._apply_theme(key)

    def apply_theme(self, key: str) -> None:
        from kernelft.ui.qt.app import apply_stylesheet

        apply_stylesheet(self.window, key)

    def refresh_recent_themes(self) -> None:
        w = self.window
        history = w.settings.appearance.select(w.settings.appearance.theme).recent_themes
        keys = [key for key in reversed(history) if key in THEMES]
        for index, button in enumerate(w.recent_theme_buttons):
            button.setVisible(index < len(keys))
            if index < len(keys):
                key = keys[index]
                button.setText(f"[ {THEMES[key].label} ]")
                button.setProperty("theme-key", key)
                button.setProperty("active", key == self.applied_theme_key)
                button.setToolTip(f"Use {THEMES[key].label}")
                button.style().unpolish(button)
                button.style().polish(button)

    def select_recent_theme(self, key: str) -> None:
        w = self.window
        if key not in THEMES:
            return
        if w._current_page == "settings" and not w.settings_view.confirm_leave():
            return
        try:
            updated = w.settings_service.apply_category(
                "appearance", replace(w.settings_service.current.appearance, theme=key)
            )
        except (OSError, ValueError) as exc:
            self.feedback("error", str(exc))
            return
        w.settings_view.reload(updated)
        self.settings_applied("appearance", updated)

    # Applying settings --------------------------------------------------------

    def _adopt(self, updated: AppSettings) -> bool:
        """Push a new settings snapshot into every part that depends on it."""
        w = self.window
        filters_changed = w.settings.filters != updated.filters
        w.settings = updated
        w.theme_manager.update_settings(updated)
        self.applied_theme_key = updated.appearance.theme
        w._preview_theme(self.applied_theme_key)
        return filters_changed

    def _propagate(self, updated: AppSettings, filters_changed: bool) -> None:
        w = self.window
        w.zone.apply_settings(updated)
        if filters_changed:
            self.apply_filter_settings(updated)
        w.neural_edge.sync_runtime(updated)
        w.reconstruction.sync_settings(updated)

    def settings_applied(self, category: str, updated: object) -> None:
        if not isinstance(updated, AppSettings):
            return
        filters_changed = self._adopt(updated)
        self.refresh_recent_themes()
        self._propagate(updated, filters_changed)
        self.window.status.show(MessageCatalog.OK, self.page_context("SETTINGS SAVED"))

    def settings_reset(self, updated: object) -> None:
        if not isinstance(updated, AppSettings):
            return
        filters_changed = self._adopt(updated)
        self._propagate(updated, filters_changed)
        self.window.status.show(MessageCatalog.OK, self.page_context("All preferences restored"))
        self.refresh_recent_themes()

    def apply_filter_settings(self, settings: object) -> None:
        w = self.window
        controller = self.controller
        filters = getattr(settings, "filters", None)
        if controller is None or filters is None:
            return
        controller.configure_filter_visibility(filters)
        if w.editor_inspector is not None:
            w.editor_inspector.apply_filter_settings(controller)
        if w.edit_coordinator is not None:
            w.edit_coordinator.cancel_previews()
        if controller.document is not None:
            w.editor.schedule_pending_preview()

    def pending_changed(self, count: int, valid: bool) -> None:
        w = self.window
        if w._current_page != "settings":
            return
        w.apply_action.setEnabled(count > 0 and valid)
        detail = "NO UNSAVED CHANGES" if count == 0 else f"{count} UNSAVED CHANGES"
        if count and not valid:
            detail += " | VALIDATION REQUIRED"
        w.status.context(f"| MODE SETTINGS | {detail}")

    def feedback(self, kind: str, message: str) -> None:
        labels = {"ok": MessageCatalog.OK, "info": MessageCatalog.INFO, "error": MessageCatalog.ERROR}
        self.window.status.show(labels.get(kind, MessageCatalog.INFO), self.page_context(message))
