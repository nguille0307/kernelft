"""Status-bar text: pure formatting functions plus one small writer object.

The formatting functions take plain values (no widgets), so the footer wording is
unit-testable without creating a window.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from kernelft.ui.messages import MessageCatalog

if TYPE_CHECKING:
    from PySide6.QtWidgets import QLabel

    from kernelft.application.document import ImageDocument


def _image_and_history(document: ImageDocument | None) -> tuple[str, str]:
    if document is None:
        return "IMAGE --", "HISTORY --"
    height, width = document.current.shape[:2]
    state = document.state
    return f"IMAGE {width}x{height}", f"HISTORY {state.cursor}/{state.operation_count}"


def history_context(
    document: ImageDocument | None, mode: str | None, draft: str | None = None
) -> str:
    """Editor footer: mode, image size, optional draft label and history cursor."""
    image, history = _image_and_history(document)
    shown_mode = "EDITOR" if document is None or mode is None else mode.upper()
    context = f"| MODE {shown_mode} | {image}"
    if draft:
        context += f" | DRAFT {MessageCatalog.single_line(draft)}"
    return f"{context} | {history}"


def neural_edge_context(document: ImageDocument | None, detail: str | None = None) -> str:
    image, history = _image_and_history(document)
    context = f"| MODE NEURAL EDGE | {image}"
    if detail:
        context += f" | {MessageCatalog.single_line(detail)}"
    return f"{context} | {history}"


_PAGE_MODES = {
    "settings": "SETTINGS",
    "neural_edge": "NEURAL EDGE",
    "reconstruction": "NEURAL RECONSTRUCTION",
}


def page_context(page: str, detail: str | None = None, *, docs_topic: str = "") -> str:
    """Footer for non-editor pages. The editor page uses :func:`history_context`."""
    if page == "docs":
        context = f"| MODE DOCS | TOPIC {docs_topic.upper()}"
    else:
        context = f"| MODE {_PAGE_MODES.get(page, 'GALLERY')}"
    if detail:
        context += f" | {MessageCatalog.single_line(detail)}"
    return context if page == "settings" else f"{context} | HISTORY --"


class StatusReporter:
    """Single place that writes the two footer labels."""

    def __init__(self, level_label: QLabel, context_label: QLabel) -> None:
        self.level_label = level_label
        self.context_label = context_label

    def show(self, level: str, context: str) -> None:
        self.level_label.setText(level)
        self.context_label.setText(context)

    def context(self, context: str) -> None:
        self.context_label.setText(context)
