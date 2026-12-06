"""Native Qt kernel editor using KernelFT's shared drafts and operations."""

from __future__ import annotations

from math import isfinite

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QFocusEvent, QKeyEvent
from PySide6.QtWidgets import (
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from kernelft.domain.adjustments import KERNEL_PARAMETER_SPECS
from kernelft.domain.filter_catalog import KERNEL_PRESET_GROUPS
from kernelft.ui.editor_logic import toroidal_target

from ..controllers import QtDocumentController
from ..visual_system import AsciiComboBox, AsciiPanel
from ..widgets import AsciiActionButton, AsciiNumericControl, AsciiSectionLabel


class KernelCell(QLineEdit):
    """Compact editable cell with wrapped arrow-key navigation."""

    value_changed = Signal(int, int, object)
    selected = Signal(int, int)
    navigate = Signal(int, int, int, int)

    def __init__(self, row: int, column: int, value: float, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.row = row
        self.column = column
        self.setObjectName(f"kernel-cell-{row}-{column}")
        self.setProperty("role", "kernel-cell")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedSize(39, 24)
        self.setText(self._format(value))
        self.editingFinished.connect(self._finish_edit)

    @staticmethod
    def _format(value: float) -> str:
        return f"{float(value):g}"

    def focusInEvent(self, event: QFocusEvent) -> None:  # noqa: N802
        super().focusInEvent(event)
        self.selected.emit(self.row, self.column)
        self.selectAll()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        moves = {
            Qt.Key.Key_Up: (-1, 0),
            Qt.Key.Key_Down: (1, 0),
            Qt.Key.Key_Left: (0, -1),
            Qt.Key.Key_Right: (0, 1),
        }
        if event.key() in moves:
            row_delta, column_delta = moves[event.key()]
            self.navigate.emit(self.row, self.column, row_delta, column_delta)
            event.accept()
            return
        super().keyPressEvent(event)

    def _finish_edit(self) -> None:
        try:
            value = float(self.text().strip())
        except ValueError:
            self.setProperty("invalid", True)
            self.style().unpolish(self)
            self.style().polish(self)
            return
        if not isfinite(value):
            self.setProperty("invalid", True)
            self.style().unpolish(self)
            self.style().polish(self)
            return
        self.setProperty("invalid", False)
        self.style().unpolish(self)
        self.style().polish(self)
        self.value_changed.emit(self.row, self.column, value)


class AsciiKernelMatrix(QWidget):
    """A small, rebuild-on-size-change matrix with a persistent selected cell."""

    cell_changed = Signal(int, int, object)
    cell_selected = Signal(int, int)
    error = Signal(str)

    def __init__(self, matrix: tuple[tuple[float, ...], ...], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("kernel-matrix")
        self.setProperty("role", "kernel-matrix")
        self._size = len(matrix)
        self._selected = (self._size // 2, self._size // 2)
        self._cells: dict[tuple[int, int], KernelCell] = {}
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setHorizontalSpacing(2)
        self._grid.setVerticalSpacing(2)
        self._build(matrix)

    @property
    def size(self) -> int:
        return self._size

    @property
    def selected_cell(self) -> tuple[int, int]:
        return self._selected

    def _clear(self) -> None:
        self._cells.clear()
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    def _build(self, matrix: tuple[tuple[float, ...], ...]) -> None:
        self._clear()
        self._size = len(matrix)
        for row in range(self._size):
            for column in range(self._size):
                cell = KernelCell(row, column, matrix[row][column], self)
                # Seven columns must fit beside the inspector's reserved scroll
                # gutter at the supported minimum window width.
                if self._size == 7:
                    cell.setFixedWidth(32)
                cell.value_changed.connect(self._cell_changed)
                cell.selected.connect(self._cell_selected)
                cell.navigate.connect(self._navigate)
                self._cells[(row, column)] = cell
                self._grid.addWidget(cell, row, column)
        self._select(self._selected if self._selected[0] < self._size and self._selected[1] < self._size else (self._size // 2, self._size // 2), focus=False)

    def set_matrix(self, matrix: tuple[tuple[float, ...], ...]) -> None:
        size = len(matrix)
        if size != self._size:
            self._selected = (size // 2, size // 2)
            self._build(matrix)
            return
        for (row, column), cell in self._cells.items():
            blocker = QSignalBlocker(cell)
            cell.setText(KernelCell._format(matrix[row][column]))
            del blocker

    def set_selected(self, row: int, column: int, *, focus: bool = False) -> None:
        if 0 <= row < self._size and 0 <= column < self._size:
            self._select((row, column), focus=focus)

    def _select(self, position: tuple[int, int], *, focus: bool) -> None:
        previous = self._cells.get(self._selected)
        if previous is not None:
            previous.setProperty("selected", False)
            previous.style().unpolish(previous)
            previous.style().polish(previous)
        self._selected = position
        current = self._cells.get(position)
        if current is not None:
            current.setProperty("selected", True)
            current.style().unpolish(current)
            current.style().polish(current)
            if focus:
                current.setFocus(Qt.FocusReason.OtherFocusReason)
                current.selectAll()
        self.cell_selected.emit(*position)

    def focus_cell(self, row: int, column: int) -> None:
        self._select((row, column), focus=True)

    def _cell_selected(self, row: int, column: int) -> None:
        self._select((row, column), focus=False)

    def _navigate(self, row: int, column: int, row_delta: int, column_delta: int) -> None:
        target = toroidal_target(row, column, row_delta, column_delta, self._size)
        self._select(target, focus=True)

    def _cell_changed(self, row: int, column: int, value: object) -> None:
        self._select((row, column), focus=False)
        self.cell_changed.emit(row, column, value)

    def setEnabled(self, enabled: bool) -> None:  # noqa: N802
        super().setEnabled(enabled)
        for cell in self._cells.values():
            cell.setEnabled(enabled)


class KernelEditorPane(QWidget):
    """Kernel draft controls; all processing remains in QtDocumentController."""

    matrix_size_changed = Signal(int)
    preset_changed = Signal(str)
    cell_changed = Signal(int, int, object)
    cell_selected = Signal(int, int)
    parameter_changed = Signal(str, object)
    apply_requested = Signal(bool)
    zone_requested = Signal()

    def __init__(self, controller: QtDocumentController, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("kernel-editor-pane")
        self.setProperty("role", "kernel-editor-pane")
        self._controller = controller
        self._busy = False
        self._document_available = False
        self._save_available = False

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(3)

        matrix_panel = AsciiPanel("KERNEL MATRIX", object_name="kernel-matrix-panel", body_name="kernel-matrix-body")
        matrix_panel.body_layout.setContentsMargins(3, 1, 3, 2)
        self.size_buttons: dict[int, AsciiActionButton] = {}
        size_row = QWidget()
        size_layout = QGridLayout(size_row)
        size_layout.setContentsMargins(0, 0, 0, 0)
        size_layout.setSpacing(3)
        for column in range(3):
            size_layout.setColumnStretch(column, 1)
        size_label = QLabel("SIZE")
        size_label.setProperty("role", "parameter-label")
        size_layout.addWidget(size_label, 0, 0, 1, 3)
        for size in (3, 5, 7):
            button = AsciiActionButton(f"{size}x{size}", object_name=f"kernel-size-{size}")
            button.setText(f"[{size}x{size}]")
            button.setProperty("role", "kernel-size")
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            button.setMinimumWidth(0)
            button.clicked.connect(lambda _checked=False, value=size: self.matrix_size_changed.emit(value))
            self.size_buttons[size] = button
            size_layout.addWidget(button, 1, (size - 3) // 2)
        matrix_panel.body_layout.addWidget(size_row)

        self.preset_row = QWidget()
        preset_layout = QHBoxLayout(self.preset_row)
        preset_layout.setContentsMargins(0, 0, 0, 0)
        preset_layout.setSpacing(4)
        preset_label = QLabel("PRESET")
        preset_label.setProperty("role", "parameter-label")
        preset_label.setMinimumWidth(64)
        preset_label.setMaximumWidth(64)
        preset_layout.addWidget(preset_label)
        self.preset_selector = AsciiComboBox(object_name="kernel-preset-selector")
        self.preset_selector.setMinimumWidth(0)
        self.preset_selector.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.preset_selector.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.preset_selector.setMinimumContentsLength(12)
        self.preset_selector.currentIndexChanged.connect(self._preset_index_changed)
        preset_layout.addWidget(self.preset_selector, 1)
        matrix_panel.body_layout.addWidget(self.preset_row)

        self.preset_empty = QLabel("[ PRESETS UNAVAILABLE ]\nENABLE PRESETS IN SETTINGS")
        self.preset_empty.setObjectName("kernel-preset-empty-state")
        self.preset_empty.setProperty("role", "empty-state")
        self.preset_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preset_empty.setWordWrap(True)
        self.preset_empty.setMinimumWidth(0)
        self.preset_empty.setMinimumHeight(100)
        self.preset_empty.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        matrix_panel.body_layout.addWidget(self.preset_empty)
        self.set_available_presets(controller.enabled_kernel_presets, controller.selected_preset)

        self.matrix_status = QLabel()
        self.matrix_status.setObjectName("kernel-cell-status")
        self.matrix_status.setProperty("role", "kernel-status")
        matrix_panel.body_layout.addWidget(self.matrix_status)
        self.matrix = AsciiKernelMatrix(controller.kernel_matrix())
        self.matrix.cell_changed.connect(self.cell_changed)
        self.matrix.cell_selected.connect(self._selected_cell_changed)
        # Keep the matrix centered in the inspector body so it grows symmetrically.
        matrix_panel.body_layout.addWidget(self.matrix, 0, Qt.AlignmentFlag.AlignHCenter)
        root.addWidget(matrix_panel)

        parameter_section = AsciiSectionLabel(
            "KERNEL PARAMETERS", object_name="kernel-parameter-section"
        )
        parameter_section.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.parameter_section = parameter_section
        root.addWidget(parameter_section)
        parameters = QWidget()
        parameters.setObjectName("kernel-parameter-controls")
        parameters.setProperty("role", "kernel-parameter-controls")
        parameter_layout = QVBoxLayout(parameters)
        parameter_layout.setContentsMargins(0, 0, 0, 0)
        parameter_layout.setSpacing(1)
        self.parameters_widget = parameters
        self.parameter_controls: dict[str, AsciiNumericControl] = {}
        for spec in KERNEL_PARAMETER_SPECS:
            control = AsciiNumericControl(
                spec.key, spec.label, spec.minimum, spec.maximum, spec.step,
                controller.kernel_values[spec.key], kind=spec.kind,
            )
            control.changed.connect(self.parameter_changed)
            self.parameter_controls[spec.key] = control
            parameter_layout.addWidget(control)
        root.addWidget(parameters)

        self.parameters_hidden_label = QLabel("[ PARAMETER CONTROLS HIDDEN ]")
        self.parameters_hidden_label.setObjectName("kernel-parameters-hidden")
        self.parameters_hidden_label.setProperty("role", "empty-state")
        self.parameters_hidden_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.parameters_hidden_label.setWordWrap(True)
        self.parameters_hidden_label.setMinimumWidth(0)
        self.parameters_hidden_label.setMinimumHeight(34)
        self.parameters_hidden_label.setToolTip("The kernel keeps its current parameter values.")
        self.parameters_hidden_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        root.addWidget(self.parameters_hidden_label)
        self.set_parameters_visible(controller.parameters_visible("kernel"))

        self.error_label = QLabel()
        self.error_label.setObjectName("kernel-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        actions = QWidget()
        actions.setObjectName("kernel-action-row")
        actions.setProperty("role", "inspector-action-row")
        action_layout = QVBoxLayout(actions)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(2)
        self.apply_button = AsciiActionButton("APPLY", object_name="apply-kernel")
        self.apply_button.setProperty("primary", True)
        self.apply_button.clicked.connect(lambda: self.apply_requested.emit(False))
        self.apply_save_button = AsciiActionButton("APPLY & SAVE", object_name="apply-kernel-save")
        self.apply_save_button.setProperty("primary", True)
        self.apply_save_button.clicked.connect(lambda: self.apply_requested.emit(True))
        action_layout.addWidget(self.apply_button)
        action_layout.addWidget(self.apply_save_button)
        root.addWidget(actions)

        navigation = QWidget()
        navigation.setObjectName("kernel-navigation-row")
        navigation_layout = QHBoxLayout(navigation)
        navigation_layout.setContentsMargins(0, 7, 0, 0)
        navigation_layout.setSpacing(5)
        self.zone_button = AsciiActionButton("ZONE SELECT →", object_name="kernel-to-zone")
        self.zone_button.setProperty("role", "mode-navigation")
        self.zone_button.setMinimumHeight(32)
        self.zone_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.zone_button.clicked.connect(self.zone_requested)
        navigation_layout.addWidget(self.zone_button, 1)
        root.addWidget(navigation)
        root.addStretch(1)
        self.sync_from_controller(controller)
        self._sync_enabled()

    def _preset_index_changed(self, _index: int) -> None:
        value = self.preset_selector.currentData()
        if value is not None:
            self.preset_changed.emit(str(value))

    def set_available_presets(self, names: tuple[str, ...], selected: str) -> None:
        groups = {name: title for title, members in KERNEL_PRESET_GROUPS for name in members}
        blocker = QSignalBlocker(self.preset_selector)
        self.preset_selector.clear()
        for name in names:
            self.preset_selector.addItem(name, name)
            self.preset_selector.setItemData(
                self.preset_selector.count() - 1,
                groups.get(name, "OTHER"), Qt.ItemDataRole.ToolTipRole,
            )
        self.preset_selector.setCurrentIndex(self.preset_selector.findData(selected))
        self.preset_selector.setEnabled(bool(names))
        self.preset_row.setVisible(bool(names))
        self.preset_empty.setVisible(not names)
        del blocker

    def set_parameters_visible(self, visible: bool) -> None:
        self.parameter_section.setVisible(visible)
        self.parameters_widget.setVisible(visible)
        self.parameters_hidden_label.setVisible(not visible)

    def _selected_cell_changed(self, row: int, column: int) -> None:
        self.matrix_status.setText(self._cell_status(row, column))
        self.cell_selected.emit(row, column)

    def _cell_status(self, row: int, column: int) -> str:
        cell = self.matrix._cells.get((row, column))
        value = cell.text() if cell is not None else "?"
        return f"CELL [{row + 1},{column + 1}] = {value}"

    def sync_from_controller(self, controller: QtDocumentController) -> None:
        blocker = QSignalBlocker(self.preset_selector)
        self.preset_selector.setCurrentIndex(self.preset_selector.findData(controller.selected_preset))
        del blocker
        self.matrix.set_matrix(controller.kernel_matrix())
        self.matrix.set_selected(*controller.selected_kernel_cell)
        for key, control in self.parameter_controls.items():
            control.set_value(controller.kernel_values[key])
        self._update_size_buttons(controller.kernel_size)
        self._selected_cell_changed(*controller.selected_kernel_cell)
        self.clear_error()

    def _update_size_buttons(self, selected: int) -> None:
        for size, button in self.size_buttons.items():
            button.setProperty("active", size == selected)
            button.style().unpolish(button)
            button.style().polish(button)

    def set_size(self, size: int, matrix: tuple[tuple[float, ...], ...], selected: tuple[int, int]) -> None:
        self._update_size_buttons(size)
        self.matrix.set_matrix(matrix)
        self.matrix.set_selected(*selected)
        self._selected_cell_changed(*selected)

    def set_document_available(self, available: bool) -> None:
        self._document_available = available
        self._sync_enabled()

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self._sync_enabled()

    def _sync_enabled(self) -> None:
        enabled = self._document_available and not self._busy
        self.apply_button.setEnabled(enabled)
        self.apply_save_button.setEnabled(enabled and self._save_available)
        self.zone_button.setEnabled(enabled)
        self.matrix.setEnabled(not self._busy)
        self.preset_selector.setEnabled(not self._busy and self.preset_selector.count() > 0)
        for control in self.parameter_controls.values():
            control.setEnabled(not self._busy)

    def set_save_available(self, available: bool) -> None:
        self._save_available = bool(available)
        self._sync_enabled()

    def show_error(self, text: str) -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))

    def clear_error(self) -> None:
        self.show_error("")


__all__ = ["AsciiKernelMatrix", "KernelCell", "KernelEditorPane"]
