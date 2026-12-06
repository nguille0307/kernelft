"""Window-wide keyboard commands and the shortcut hint line in the footer."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence

from .base import ShellPart


class ShellShortcuts(ShellPart):
    def _action(self, name: str, sequence: str, callback) -> QAction:
        w = self.window
        command = QAction(name, w)
        command.setObjectName(f"{name.lower().replace(' ', '-')}-action")
        command.setShortcut(QKeySequence(sequence))
        command.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        command.triggered.connect(callback)
        w.addAction(command)
        return command

    def install(self) -> None:
        """Undo/redo exist before the pages; they stay window attributes (views and tests use them)."""
        w = self.window
        action = self._action
        w.undo_action = action("Undo", "Ctrl+Z", w._undo)
        w.redo_action = action("Redo", "Ctrl+Y", w._redo)
        w.redo_action.setShortcuts((QKeySequence("Ctrl+Y"), QKeySequence("Ctrl+Shift+Z")))
        w._sync_history_actions()

    def install_commands(self) -> None:
        """Commands that need the pages to exist (installed after the theme is applied)."""
        w = self.window
        action = self._action
        w.save_action = action("Save", "Ctrl+S", self.save)
        w.export_action = action("Export", "Alt+E", w.export.export_current)
        w.apply_action = action("Apply", "Ctrl+Enter", self.apply)
        w.apply_action.setShortcuts((QKeySequence("Ctrl+Return"), QKeySequence("Ctrl+Enter")))
        w.editor_action = action("Editor", "E", lambda: self.go_to("editor"))
        w.gallery_action = action("Gallery", "G", lambda: self.go_to("gallery"))
        w.docs_action = action("Docs", "D", lambda: self.go_to("docs"))
        w.back_action = action("Back", "Escape", self.back)
        w.quit_action = action("Quit", "Q", self.quit)
        self.refresh_help()

    def refresh_help(self) -> None:
        w = self.window
        if not hasattr(w, "quit_action"):
            return
        page = w._current_page
        commands = []
        if page == "editor":
            commands.extend((w.undo_action, w.redo_action, w.save_action, w.apply_action))
        if page in {"editor", "gallery"}:
            commands.append(w.export_action)
        if page in {"settings", "neural_edge", "reconstruction"}:
            commands.append(w.apply_action)
        pages = (("editor", w.editor_action), ("gallery", w.gallery_action), ("docs", w.docs_action))
        commands.extend(action for target, action in pages if target != page)
        commands.extend((w.back_action, w.quit_action))
        labels = []
        for command in commands:
            key = command.shortcut().toString(QKeySequence.SequenceFormat.PortableText)
            key = (
                key.replace("Ctrl+", "^").replace("Return", "ENTER")
                .replace("Enter", "ENTER").replace("Esc", "ESC")
            )
            labels.append(f"{key} {command.text()}")
        w.status_bar.shortcuts_label.setText("  ".join(labels) + ("  TAB Next" if page == "settings" else ""))
        w.status_bar.undo_button.setVisible(page == "editor")
        w.status_bar.redo_button.setVisible(page == "editor")

    # Command handlers ---------------------------------------------------------

    def go_to(self, page: str) -> None:
        if not self.window._typing_focus():
            self.window._request_page(page)

    def save(self) -> None:
        w = self.window
        if w._typing_focus() or w._current_page != "editor":
            return
        image = w.export.displayed_or_current()
        if image is not None:
            w._open_save_dialog(image)

    def apply(self) -> None:
        w = self.window
        page = w._current_page
        if page == "settings":
            w.settings_view.apply_draft()
            return
        if page in {"neural_edge", "reconstruction"}:
            view = w.neural_edge_view if page == "neural_edge" else w.reconstruction_view
            if view.apply_button.isEnabled():
                view.apply_button.click()
            return
        if w._typing_focus() or page != "editor":
            return
        controller = self.controller
        if controller is None or controller.document is None:
            return
        if controller.active_mode == "zone":
            w._apply_zone()
        elif controller.active_mode == "kernel":
            w._apply_kernel()
        elif controller.tone_dirty:
            w.editor.apply_tone()
        elif controller.main_filter_dirty:
            w.editor.apply_filter()

    def back(self) -> None:
        w = self.window
        if w._typing_focus():
            return
        if w._current_page != "editor":
            w._request_page("editor")
            return
        controller = self.controller
        if controller is not None and controller.active_mode != "editor":
            w._mode_changed("editor")

    def quit(self) -> None:
        w = self.window
        if w._typing_focus():
            return
        if w._current_page == "settings" and not w.settings_view.confirm_leave():
            return
        w.close()
