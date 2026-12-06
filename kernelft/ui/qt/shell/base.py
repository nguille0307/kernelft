"""Shared base for the objects that split MainWindow by responsibility."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .status import history_context, page_context

if TYPE_CHECKING:
    from kernelft.ui.qt.main_window import MainWindow


class ShellPart:
    """A slice of MainWindow behaviour.

    Each part owns the state and handlers of one responsibility (navigation, editor
    edits, zone selection...). Parts reach widgets and sibling parts through the
    window, which stays the composition root. MainWindow keeps thin delegating methods
    for the entry points used by tests, tools and other parts.
    """

    def __init__(self, window: MainWindow) -> None:
        self.window = window

    @property
    def controller(self):
        return self.window.document_controller

    def history_context(self, draft: str | None = None) -> str:
        controller = self.controller
        document = controller.document if controller is not None else None
        mode = controller.active_mode if controller is not None else None
        return history_context(document, mode, draft)

    def page_context(self, detail: str | None = None) -> str:
        """Describe the visible page without discarding editor history context."""
        page = self.window._current_page
        if page == "editor":
            return self.history_context(detail)
        topic = self.window.docs_view.active_topic if page == "docs" else ""
        return page_context(page, detail, docs_topic=topic)
