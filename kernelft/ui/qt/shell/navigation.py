"""Page switching between Editor, Gallery, Docs, Settings and the neural workspaces."""

from __future__ import annotations

from pathlib import Path

from kernelft.ui.messages import MessageCatalog

from .base import ShellPart
from .status import neural_edge_context

# Order must match the widgets added to MainWindow.page_stack.
PAGES = ("editor", "gallery", "docs", "settings", "neural_edge", "reconstruction")
_NAV_LABELS = {"editor": "EDITOR", "gallery": "GALLERY", "docs": "DOCS", "settings": "SETTINGS"}


class PageNavigator(ShellPart):
    def request_page(self, page: str) -> None:
        """User-initiated navigation: respects unsaved Settings drafts."""
        w = self.window
        if page == w._current_page:
            return
        if w._current_page == "settings" and page != "settings" and not w.settings_view.confirm_leave():
            return
        self.show_page(page)

    def show_page(self, page: str) -> None:
        if page not in PAGES:
            return
        w = self.window
        previous_page = w._current_page
        w._current_page = page
        w.page_stack.setCurrentIndex(PAGES.index(page))
        self._sync_navigation_buttons(page)
        if page != "editor":
            w.zone.leave_interaction()
        getattr(self, f"_enter_{page}")(previous_page)
        w.apply_action.setEnabled(
            page != "settings"
            or (w.settings_view.has_pending_changes and w.settings_view.draft_is_valid)
        )
        w._sync_history_actions()
        w.shortcuts.refresh_help()

    def _sync_navigation_buttons(self, page: str) -> None:
        w = self.window
        for key, button in w.navigation_buttons.items():
            _set_active(button, key == page, _NAV_LABELS[key])
        _set_active(w.neural_edge_navigation_button, page == "neural_edge", "OPEN RGB EDGES")
        _set_active(w.reconstruction_navigation_button, page == "reconstruction", "OPEN RECONSTRUCTION")

    # Page entry hooks -------------------------------------------------------

    def _enter_editor(self, _previous: str) -> None:
        w = self.window
        controller = self.controller
        if controller is not None and w.editor_inspector is not None:
            w.editor_inspector.set_mode(controller.active_mode)
        w._update_zone_overlay()
        w.status.context(self.history_context())

    def _enter_gallery(self, _previous: str) -> None:
        self.window.gallery_view.reload(force=True)
        self.window.status.show(MessageCatalog.OK, "| MODE GALLERY | INDEX | HISTORY --")

    def _enter_docs(self, _previous: str) -> None:
        w = self.window
        w.status.show(
            MessageCatalog.OK, f"| MODE DOCS | TOPIC {w.docs_view.active_topic.upper()} | HISTORY --"
        )
        w.docs_view.focus_first_topic()

    def _enter_settings(self, previous: str) -> None:
        w = self.window
        if previous != "settings":
            w.settings_view.begin_session(w.settings)
        w.status.level_label.setText(MessageCatalog.OK)
        w.settings_part.pending_changed(w.settings_view.pending_count, w.settings_view.draft_is_valid)

    def _enter_neural_edge(self, _previous: str) -> None:
        w = self.window
        w.neural_edge.refresh()
        controller = self.controller
        document = controller.document if controller is not None else None
        w.status.show(MessageCatalog.OK, neural_edge_context(document))

    def _enter_reconstruction(self, _previous: str) -> None:
        w = self.window
        w.reconstruction.refresh()
        w.status.show(MessageCatalog.OK, self.page_context())

    # Gallery and docs entry points ------------------------------------------

    def open_gallery_destination(self, item: object, destination: str) -> None:
        path = getattr(item, "file_path", None)
        if not isinstance(path, Path) or self.window.load_coordinator is None:
            return
        self.show_page(destination)
        self.window.request_load(path)

    def docs_topic_changed(self, key: str) -> None:
        if self.window._current_page != "docs":
            return
        self.window.status.show(MessageCatalog.OK, f"| MODE DOCS | TOPIC {key.upper()} | HISTORY --")

    def gallery_status_message(self, message: str) -> None:
        self.window.status.show(
            MessageCatalog.OK, f"| MODE GALLERY | {MessageCatalog.single_line(message)} | HISTORY --"
        )

    def open_updates(self) -> None:
        from kernelft.ui.qt.views.updates_dialog import UpdatesDialog

        dialog = UpdatesDialog(self.window)
        dialog.exec()
        dialog.deleteLater()


def _set_active(button, active: bool, label: str) -> None:
    button.setProperty("active", active)
    button.setText(("> " if active else "  ") + label)
    button.style().unpolish(button)
    button.style().polish(button)
