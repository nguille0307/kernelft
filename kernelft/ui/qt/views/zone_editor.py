"""Native Qt Zone Select controls for the shared selection drafts."""

from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Signal
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ..controllers import QtDocumentController
from ..widgets import AsciiActionButton, AsciiFilterControls, AsciiSectionLabel


class ZoneEditorPane(QWidget):
    """Compact zone controls; image mapping and processing stay outside the view."""

    mode_changed = Signal(str)
    custom_size_requested = Signal(int)
    filter_changed = Signal(str)
    filter_parameter_changed = Signal(str, object)
    reset_filter_requested = Signal()
    clear_requested = Signal()
    select_all_requested = Signal()
    invert_requested = Signal()
    grid_visibility_changed = Signal(bool)
    apply_requested = Signal(bool)
    kernel_requested = Signal()

    MODES = (("3", "3x3"), ("5", "5x5"), ("7", "7x7"), ("9", "9x9"), ("custom", "CUSTOM"))

    def __init__(self, controller: QtDocumentController, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("zone-editor-pane")
        self.setProperty("role", "zone-editor-pane")
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self._busy = False
        self._document_available = False
        self._save_available = False
        self._grid_visible = True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(3)

        help_label = QLabel("LEFT DRAG PAINT · RIGHT DRAG RECTANGLE")
        help_label.setObjectName("zone-help")
        help_label.setProperty("role", "panel-help")
        help_label.setWordWrap(True)
        root.addWidget(help_label)
        root.addWidget(AsciiSectionLabel("SELECTION MODE", object_name="zone-mode-section"))

        mode_row = QWidget()
        mode_layout = QGridLayout(mode_row)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setHorizontalSpacing(2)
        mode_layout.setVerticalSpacing(0)
        for column in range(2):
            mode_layout.setColumnStretch(column, 1)
        self.mode_buttons: dict[str, AsciiActionButton] = {}
        for index, (mode, title) in enumerate(self.MODES):
            button = AsciiActionButton(title, object_name=f"zone-size-{mode}")
            button.setProperty("role", "zone-size")
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            button.clicked.connect(lambda _checked=False, value=mode: self.mode_changed.emit(value))
            self.mode_buttons[mode] = button
            if index < 4:
                mode_layout.addWidget(button, index // 2, index % 2)
            else:
                mode_layout.addWidget(button, 2, 0, 1, 2)
        root.addWidget(mode_row)

        custom_row = QWidget()
        custom_layout = QHBoxLayout(custom_row)
        custom_layout.setContentsMargins(0, 0, 0, 0)
        custom_layout.setSpacing(4)
        custom_label = QLabel("CUSTOM GRID")
        custom_label.setProperty("role", "parameter-label")
        custom_label.setMinimumWidth(76)
        custom_layout.addWidget(custom_label)
        self.custom_grid = QSpinBox()
        self.custom_grid.setObjectName("custom-grid-size")
        self.custom_grid.setProperty("role", "parameter-value")
        self.custom_grid.setRange(2, max(controller.custom_grid_maximum, controller.custom_grid_size))
        self.custom_grid.setValue(controller.custom_grid_size)
        self.custom_grid.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.custom_grid.setFixedWidth(63)
        custom_layout.addWidget(self.custom_grid)
        self.set_custom_button = AsciiActionButton("SET", object_name="set-custom-grid")
        self.set_custom_button.clicked.connect(self._emit_custom_size)
        custom_layout.addWidget(self.set_custom_button)
        custom_layout.addStretch(1)
        root.addWidget(custom_row)

        self.selection_status = QLabel()
        self.selection_status.setObjectName("zone-selection-status")
        self.selection_status.setProperty("role", "zone-status")
        self.selection_status.setWordWrap(True)
        root.addWidget(self.selection_status)

        filter_section = AsciiSectionLabel(
            "FILTER IN SELECTION", object_name="zone-filter-section"
        )
        # At the narrow inspector width the title can consume almost all room;
        # let the joining rule collapse before the pane ever asks for a wider
        # horizontal viewport.
        filter_section.rule.setMinimumWidth(0)
        root.addWidget(filter_section)
        self.filter_controls = AsciiFilterControls(
            controller.enabled_filter_specs("zone"), controller.filter_values,
            controller.selected_filter_for("zone"),
            show_parameters=controller.parameters_visible("zone"),
        )
        self.filter_controls.filter_changed.connect(self.filter_changed)
        self.filter_controls.parameter_changed.connect(self.filter_parameter_changed)
        self.filter_controls.reset_requested.connect(self.reset_filter_requested)
        root.addWidget(self.filter_controls)

        actions = QWidget()
        action_layout = QGridLayout(actions)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setHorizontalSpacing(3)
        action_layout.setVerticalSpacing(0)
        action_layout.setColumnStretch(0, 1)
        action_layout.setColumnStretch(1, 1)
        self.clear_button = AsciiActionButton("CLEAR", object_name="zone-clear")
        self.all_button = AsciiActionButton("ALL", object_name="zone-all")
        self.invert_button = AsciiActionButton("INVERT", object_name="zone-invert")
        self.grid_button = AsciiActionButton("GRID", object_name="zone-grid")
        self.grid_button.setProperty("role", "zone-grid-toggle")
        self.grid_button.setProperty("active", True)
        self.grid_button.setToolTip("Toggle zone grid visibility")
        self.clear_button.clicked.connect(self.clear_requested)
        self.all_button.clicked.connect(self.select_all_requested)
        self.invert_button.clicked.connect(self.invert_requested)
        self.grid_button.clicked.connect(self._toggle_grid)
        action_layout.addWidget(self.clear_button, 0, 0)
        action_layout.addWidget(self.all_button, 0, 1)
        action_layout.addWidget(self.invert_button, 1, 0)
        action_layout.addWidget(self.grid_button, 1, 1)
        root.addWidget(actions)

        self.error_label = QLabel()
        self.error_label.setObjectName("zone-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        commit_row = QWidget()
        commit_layout = QGridLayout(commit_row)
        commit_layout.setContentsMargins(0, 7, 0, 0)
        commit_layout.setVerticalSpacing(2)
        commit_layout.setColumnStretch(0, 1)
        commit_layout.setColumnStretch(1, 1)
        self.apply_button = AsciiActionButton("APPLY", object_name="apply-zone")
        self.apply_button.setProperty("primary", True)
        self.apply_button.clicked.connect(lambda: self.apply_requested.emit(False))
        self.apply_save_button = AsciiActionButton("APPLY & SAVE", object_name="apply-save-zone")
        self.apply_save_button.clicked.connect(lambda: self.apply_requested.emit(True))
        commit_layout.addWidget(self.apply_button, 0, 0, 1, 2)
        commit_layout.addWidget(self.apply_save_button, 1, 0, 1, 2)
        root.addWidget(commit_row)

        navigation = QWidget()
        navigation.setObjectName("zone-navigation-row")
        navigation_layout = QHBoxLayout(navigation)
        navigation_layout.setContentsMargins(0, 7, 0, 0)
        navigation_layout.setSpacing(5)
        self.kernel_button = AsciiActionButton("KERNEL EDITOR →", object_name="zone-to-kernel")
        self.kernel_button.setProperty("role", "mode-navigation")
        self.kernel_button.setMinimumHeight(32)
        self.kernel_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.kernel_button.clicked.connect(self.kernel_requested)
        navigation_layout.addWidget(self.kernel_button, 1)
        root.addWidget(navigation)
        root.addStretch(1)
        self.sync_from_controller(controller)
        self._sync_enabled()

    def set_custom_grid_policy(self, maximum: int, current: int) -> None:
        """Preserve an oversized active draft; enforce the new ceiling on its next change."""
        preserved_maximum = max(int(maximum), int(current))
        blocker = QSignalBlocker(self.custom_grid)
        self.custom_grid.setRange(2, preserved_maximum)
        self.custom_grid.setValue(int(current))
        del blocker

    def settle_custom_grid_policy(self, maximum: int) -> None:
        if self.custom_grid.value() <= int(maximum):
            self.custom_grid.setMaximum(int(maximum))

    def set_grid_visible(self, visible: bool, *, emit: bool = False) -> None:
        self._grid_visible = bool(visible)
        self.grid_button.setProperty("active", self._grid_visible)
        self.grid_button.style().unpolish(self.grid_button)
        self.grid_button.style().polish(self.grid_button)
        if emit:
            self.grid_visibility_changed.emit(self._grid_visible)

    def _emit_custom_size(self) -> None:
        self.custom_size_requested.emit(int(self.custom_grid.value()))

    def _toggle_grid(self) -> None:
        self._grid_visible = not self._grid_visible
        self.grid_button.setProperty("active", self._grid_visible)
        self.grid_button.style().unpolish(self.grid_button)
        self.grid_button.style().polish(self.grid_button)
        self.grid_visibility_changed.emit(self._grid_visible)

    @property
    def grid_visible(self) -> bool:
        return self._grid_visible

    def set_mode_state(self, mode: str) -> None:
        for key, button in self.mode_buttons.items():
            button.setProperty("active", key == mode)
            button.style().unpolish(button)
            button.style().polish(button)

    def sync_selection(self, controller: QtDocumentController) -> None:
        self.set_mode_state(controller.zone_mode)
        selected = controller.zone_selection_count()
        self.selection_status.setText(
            f"MODE {controller.zone_mode.upper()} · SELECTED {selected}"
        )
        self.clear_error()

    def sync_from_controller(self, controller: QtDocumentController) -> None:
        blocker = QSignalBlocker(self.custom_grid)
        self.custom_grid.setValue(controller.custom_grid_size)
        del blocker
        self.filter_controls.set_selected(controller.selected_filter_for("zone"))
        self.filter_controls.sync_current()
        self.sync_selection(controller)

    def set_document_available(self, available: bool) -> None:
        self._document_available = available
        self._sync_enabled()

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self._sync_enabled()

    def set_save_available(self, available: bool) -> None:
        self._save_available = bool(available)
        self._sync_enabled()

    def _sync_enabled(self) -> None:
        enabled = self._document_available and not self._busy
        self.apply_button.setEnabled(enabled and self.filter_controls.selector.count() > 0)
        self.apply_save_button.setEnabled(enabled and self._save_available and self.filter_controls.selector.count() > 0)
        self.kernel_button.setEnabled(enabled)
        self.custom_grid.setEnabled(not self._busy)
        self.set_custom_button.setEnabled(not self._busy)
        self.filter_controls.setEnabled(not self._busy)
        self.clear_button.setEnabled(enabled)
        self.all_button.setEnabled(enabled)
        self.invert_button.setEnabled(enabled)
        self.grid_button.setEnabled(self._document_available and not self._busy)

    def show_error(self, text: str) -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))

    def clear_error(self) -> None:
        self.show_error("")
        self.filter_controls.set_error()


class ZoneEditorScroll(QScrollArea):
    """Frameless technical scroll wrapper for the zone controls."""

    def __init__(self, pane: ZoneEditorPane, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("zone-scroll")
        self.setProperty("role", "technical-scroll")
        self.setWidgetResizable(True)
        self.setFrameStyle(0)
        self.setHorizontalScrollBarPolicy(self.horizontalScrollBarPolicy().ScrollBarAlwaysOff)
        self.setWidget(pane)


__all__ = ["ZoneEditorPane", "ZoneEditorScroll"]
