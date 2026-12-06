"""Real Qt controls styled through the KernelFT ASCII design contract."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import QLabel, QPushButton, QSizePolicy, QWidget


class AsciiActionButton(QPushButton):
    """A keyboard-focusable action using the shared terminal syntax."""

    def __init__(
        self,
        label: str,
        *,
        object_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(f"[ {label} ]", parent)
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-action")


class AsciiCheckBox(QPushButton):
    """A full-row checkbox whose visible state follows the shared ASCII grammar."""

    def __init__(
        self,
        label: str,
        *,
        object_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._label = label
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-checkbox")
        self.setCheckable(True)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.toggled.connect(self._sync_text)
        self._sync_text(self.isChecked())

    def _sync_text(self, checked: bool) -> None:
        self.setText(f"[{'x' if checked else ' '}] {self._label}")

    def set_label(self, label: str) -> None:
        self._label = label
        self._sync_text(self.isChecked())

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        hint = super().minimumSizeHint()
        return QSize(0, hint.height())


class AsciiElidedLabel(QLabel):
    """A compact terminal value that keeps its full text as source of truth."""

    def __init__(
        self,
        text: str = "",
        *,
        object_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._full_text = text
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-elided-value")
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self._update_visible_text()

    @property
    def full_text(self) -> str:
        return self._full_text

    def set_full_text(self, text: str) -> None:
        self._full_text = text
        self._update_visible_text()

    def _update_visible_text(self) -> None:
        available = max(0, self.contentsRect().width())
        visible = self.fontMetrics().elidedText(
            self._full_text,
            Qt.TextElideMode.ElideMiddle,
            available,
        )
        super().setText(visible)

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._update_visible_text()


__all__ = ["AsciiActionButton", "AsciiCheckBox", "AsciiElidedLabel"]
