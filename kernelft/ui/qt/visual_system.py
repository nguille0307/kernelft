"""Reusable Qt primitives for KernelFT's ASCII/TUI visual language."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from PySide6.QtCore import Property, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPaintEvent, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QListView,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class AsciiComboBox(QComboBox):
    """One non-native popup and caret contract for every application selector."""

    def __init__(
        self,
        *,
        object_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-select")
        popup = QListView()
        popup.setObjectName(f"{object_name}-popup")
        popup.setProperty("role", "ascii-select-popup")
        popup.setUniformItemSizes(True)
        popup.setSpacing(0)
        popup.setTextElideMode(Qt.TextElideMode.ElideRight)
        popup.setAutoFillBackground(True)
        self.setView(popup)
        self.setMaxVisibleItems(6)

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setFont(self.font())
        painter.setPen(self.palette().color(self.foregroundRole()))
        painter.drawText(
            self.rect().adjusted(0, 0, -6, 0),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            "v",
        )

    def showPopup(self) -> None:  # noqa: N802
        application = QApplication.instance()
        if application is not None:
            values = {
                name: str(application.property(f"asciiPopup{name.title()}"))
                for name in ("background", "text", "border", "selection", "active")
            }
            if all(value and value != "None" for value in values.values()):
                self.view().setStyleSheet(
                    "QListView {"
                    f"background: {values['background']};"
                    f"color: {values['text']};"
                    f"border: 1px solid {values['border']};"
                    "outline: 0; padding: 2px;"
                    "}"
                    "QListView::item {"
                    "min-height: 25px; padding: 2px 7px;"
                    f"border-bottom: 1px solid {values['border']};"
                    "}"
                    "QListView::item:hover, QListView::item:selected {"
                    f"background: {values['selection']};"
                    f"color: {values['active']};"
                    "font-weight: 700;"
                    "}"
                )
        super().showPopup()


class AsciiRule(QWidget):
    """A responsive run of terminal dashes used to join header content."""

    def __init__(self, *, object_name: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._line_color = QColor("#29415f")
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-rule")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(12)
        self.setFixedHeight(14)

    @Property(QColor)
    def lineColor(self) -> QColor:  # noqa: N802 - Qt property name
        return self._line_color

    @lineColor.setter
    def lineColor(self, color: QColor) -> None:  # noqa: N802
        self._line_color = QColor(color)
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setFont(self.font())
        painter.setPen(self._line_color)
        metrics = painter.fontMetrics()
        dash_width = max(1, metrics.horizontalAdvance("-"))
        count = max(1, (self.width() + dash_width - 1) // dash_width)
        baseline = (self.height() + metrics.ascent() - metrics.descent()) // 2
        painter.drawText(0, baseline, "-" * count)


class AsciiPanel(QWidget):
    """A real Qt container with one continuous, title-integrated TUI border."""

    def __init__(
        self,
        title: str = "",
        *,
        object_name: str,
        body_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._title = title
        self._structure_color = QColor("#29415f")
        self._title_color = QColor("#f4f7fb")
        self._panel_background_color = QColor("#0d1523")

        self.setObjectName(object_name)
        self.setProperty("role", "ascii-panel")
        self.setAccessibleName(title)
        self.setAttribute(Qt.WA_StyledBackground, True)

        self._panel_layout = QVBoxLayout(self)
        self._panel_layout.setSpacing(0)

        self.body = QWidget()
        self.body.setObjectName(body_name)
        self.body.setProperty("role", "ascii-panel-body")
        self.body.setAttribute(Qt.WA_StyledBackground, True)
        self.body.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(6, 2, 6, 2)
        self.body_layout.setSpacing(3)
        self._panel_layout.addWidget(self.body)
        self._sync_panel_margins()

    @property
    def title(self) -> str:
        return self._title

    def set_title(self, title: str) -> None:
        self._title = str(title)
        self.setAccessibleName(self._title)
        self.update()

    def _sync_panel_margins(self) -> None:
        metrics = self.fontMetrics()
        band = max(14, metrics.height())
        side = max(7, metrics.horizontalAdvance("+"))
        self._panel_layout.setContentsMargins(side, band, side, band)

    @Property(QColor)
    def structureColor(self) -> QColor:  # noqa: N802 - Qt property name
        return self._structure_color

    @structureColor.setter
    def structureColor(self, color: QColor) -> None:  # noqa: N802
        self._structure_color = QColor(color)
        self.update()

    @Property(QColor)
    def titleColor(self) -> QColor:  # noqa: N802 - Qt property name
        return self._title_color

    @titleColor.setter
    def titleColor(self, color: QColor) -> None:  # noqa: N802
        self._title_color = QColor(color)
        self.update()

    @Property(QColor)
    def panelBackgroundColor(self) -> QColor:  # noqa: N802 - Qt property name
        return self._panel_background_color

    @panelBackgroundColor.setter
    def panelBackgroundColor(self, color: QColor) -> None:  # noqa: N802
        self._panel_background_color = QColor(color)
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        super().paintEvent(event)
        if self.width() < 8 or self.height() < 28:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        painter.setFont(self.font())
        metrics = painter.fontMetrics()

        plus_width = max(1, metrics.horizontalAdvance("+"))
        left = plus_width // 2
        right = max(left, self.width() - 1 - (plus_width // 2))
        band = max(14, metrics.height())
        top = band // 2
        bottom = max(top, self.height() - 1 - (band // 2))

        pen = QPen(self._structure_color)
        pen.setWidth(1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawLine(left, top, right, top)
        painter.drawLine(left, top, left, bottom)
        painter.drawLine(right, top, right, bottom)
        painter.drawLine(left, bottom, right, bottom)

        baseline_offset = (metrics.ascent() - metrics.descent()) // 2
        baseline = top + baseline_offset
        bottom_baseline = bottom + baseline_offset

        if self._title:
            lead = "+-- "
            title_x = metrics.horizontalAdvance(lead)
            title_width = metrics.horizontalAdvance(self._title)
            clear_width = title_x + title_width + metrics.horizontalAdvance(" ")
            painter.fillRect(
                0,
                max(0, top - (band // 2)),
                min(self.width(), clear_width),
                band,
                self._panel_background_color,
            )

            painter.setPen(self._structure_color)
            painter.drawText(0, baseline, lead.rstrip())
            title_font = QFont(self.font())
            title_font.setBold(True)
            painter.setFont(title_font)
            painter.setPen(self._title_color)
            painter.drawText(title_x, baseline, self._title)
            painter.setFont(self.font())

        painter.setPen(self._structure_color)
        if not self._title:
            painter.drawText(0, baseline, "+")
        painter.drawText(self.width() - plus_width, baseline, "+")
        painter.drawText(0, bottom_baseline, "+")
        painter.drawText(self.width() - plus_width, bottom_baseline, "+")


class AsciiHeaderBar(QWidget):
    """Compact terminal header with a rule joining context and clock."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("header")
        self.setProperty("role", "ascii-header")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(7, 0, 7, 0)
        layout.setSpacing(5)

        title = QLabel("[ ] KERNEL STUDIO")
        title.setObjectName("header-title")
        mark = QLabel("::")
        mark.setObjectName("header-mark")
        subtitle = QLabel("IMAGE PROCESSING WORKSTATION")
        subtitle.setObjectName("header-subtitle")
        rule = AsciiRule(object_name="header-rule")
        self.clock_label = QLabel()
        self.clock_label.setObjectName("header-clock")
        self.clock_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        layout.addWidget(title)
        layout.addWidget(mark)
        layout.addWidget(subtitle)
        layout.addWidget(rule, 1)
        layout.addWidget(self.clock_label)

        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

    def _update_clock(self) -> None:
        time = datetime.now().astimezone().strftime("%H:%M:%S")
        self.clock_label.setText(f"[ {time} ]")


class AsciiNavList(AsciiPanel):
    """One framed navigation list with uniform, terminal-style rows."""

    def __init__(
        self,
        items: Iterable[tuple[str, str]],
        *,
        active_key: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(
            "NAVIGATION",
            object_name="navigation-menu",
            body_name="navigation-menu-body",
            parent=parent,
        )
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.body_layout.setContentsMargins(4, 0, 4, 0)
        self.body_layout.setSpacing(0)
        self.buttons: dict[str, QPushButton] = {}

        for key, label in items:
            prefix = "> " if key == active_key else "  "
            button = QPushButton(f"{prefix}{label}")
            button.setObjectName(f"nav-{key}")
            button.setProperty("role", "navigation")
            button.setProperty("active", key == active_key)
            button.setFocusPolicy(Qt.StrongFocus)
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.buttons[key] = button
            self.body_layout.addWidget(button)


class AsciiSelect(AsciiPanel):
    """A terminal field with a consistently styled, non-native popup list."""

    def __init__(
        self,
        title: str,
        items: Iterable[tuple[str, str]],
        *,
        current_key: str,
        object_name: str,
        combo_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(
            title,
            object_name=object_name,
            body_name=f"{object_name}-body",
            parent=parent,
        )
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.body_layout.setContentsMargins(6, 0, 6, 0)

        row = QWidget()
        row.setProperty("role", "ascii-field-row")
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(3)

        self.combo = AsciiComboBox(object_name=combo_name)
        for key, label in items:
            self.combo.addItem(label, key)
        self.combo.setCurrentIndex(self.combo.findData(current_key))
        row_layout.addWidget(self.combo, 1)

        self.body_layout.addWidget(row)


class AsciiShortcutBlock(AsciiPanel):
    """A consistently aligned terminal shortcut legend."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            "SHORTCUTS",
            object_name="shortcut-panel",
            body_name="shortcut-panel-body",
            parent=parent,
        )
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.body_layout.setContentsMargins(7, 2, 7, 2)
        self.body_layout.setSpacing(0)

        for index, text in enumerate(("E / G / D", "^Z / ^Y", "^ENTER  APPLY")):
            label = QLabel(text)
            label.setObjectName(f"shortcut-line-{index + 1}")
            label.setProperty(
                "role", "shortcut-primary" if index == 2 else "shortcut-line"
            )
            self.body_layout.addWidget(label)


class AsciiStatusBar(AsciiPanel):
    """A two-line footer with continuous status, history, and actions."""

    undo_requested = Signal()
    redo_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            "STATUS", object_name="footer", body_name="footer-body", parent=parent
        )
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.body_layout.setContentsMargins(7, 0, 7, 0)
        self.body_layout.setSpacing(0)

        status_row = QWidget()
        status_row.setProperty("role", "status-row")
        status_layout = QHBoxLayout(status_row)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.setSpacing(5)
        self.status_label = QLabel("[ READY ]")
        self.status_label.setObjectName("footer-status")
        context = QLabel("| MODE EDITOR | IMAGE -- | HISTORY --")
        context.setObjectName("footer-context")
        # Context is the flexible region; history actions keep their full label.
        context.setMinimumWidth(0)
        context.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        status_layout.addWidget(self.status_label)
        status_layout.addWidget(context, 1)
        self.undo_button = QPushButton("[ UNDO ]")
        self.undo_button.setObjectName("footer-undo")
        self.undo_button.setProperty("role", "ascii-action")
        self.undo_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.undo_button.setMinimumWidth(
            self.undo_button.fontMetrics().horizontalAdvance(self.undo_button.text()) + 8
        )
        self.undo_button.clicked.connect(self.undo_requested)
        self.redo_button = QPushButton("[ REDO ]")
        self.redo_button.setObjectName("footer-redo")
        self.redo_button.setProperty("role", "ascii-action")
        self.redo_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.redo_button.setMinimumWidth(
            self.redo_button.fontMetrics().horizontalAdvance(self.redo_button.text()) + 8
        )
        self.redo_button.clicked.connect(self.redo_requested)
        status_layout.addWidget(self.undo_button)
        status_layout.addWidget(self.redo_button)
        self.body_layout.addWidget(status_row)

        shortcuts = QLabel()
        shortcuts.setObjectName("footer-shortcuts")
        shortcuts.setWordWrap(True)
        self.shortcuts_label = shortcuts
        self.body_layout.addWidget(shortcuts)



__all__ = [
    "AsciiComboBox",
    "AsciiHeaderBar",
    "AsciiNavList",
    "AsciiPanel",
    "AsciiRule",
    "AsciiSelect",
    "AsciiShortcutBlock",
    "AsciiStatusBar",
]
