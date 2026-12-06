"""Reusable real Qt inputs expressed in KernelFT's compact ASCII grammar."""

from __future__ import annotations

from decimal import Decimal
import re
from typing import Iterable

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QLayout,
    QSlider,
    QSpinBox,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from kernelft.domain.adjustments import AdjustmentSpec, TONE_SPECS
from kernelft.domain.filters import FilterParameterSpec, FilterSpec, FilterValue
from kernelft.domain.filter_catalog import IMAGE_FILTER_GROUPS

from ..visual_system import AsciiComboBox, AsciiRule
from .ascii_controls import AsciiActionButton


_PARAMETER_LABEL_WIDTH = 104
_PARAMETER_ROW_TOP_BOTTOM = 2
_PARAMETER_ROW_RIGHT = 4


def _object_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def _decimals(step: float) -> int:
    exponent = Decimal(str(step)).as_tuple().exponent
    return min(6, max(0, -exponent))


class AsciiSectionLabel(QWidget):
    """An internal section heading joined to the same dash grammar as panels."""

    def __init__(
        self,
        title: str,
        *,
        object_name: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName(object_name)
        self.setProperty("role", "ascii-section")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 1, 0, 0)
        layout.setSpacing(4)
        label = QLabel(f"-- {title} ")
        label.setProperty("role", "ascii-section-title")
        layout.addWidget(label)
        self.rule = AsciiRule(object_name=f"{object_name}-rule")
        layout.addWidget(self.rule, 1)


class AsciiNumericControl(QWidget):
    """Label, native slider, and precise native spin box kept in sync."""

    changed = Signal(str, object)

    def __init__(
        self,
        key: str,
        label: str,
        minimum: float,
        maximum: float,
        step: float,
        value: int | float,
        *,
        kind: str = "float",
        odd: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.key = key
        self.minimum = float(minimum)
        self.maximum = float(maximum)
        self.step = float(step) if not odd or round(step) % 2 == 0 else float(step) * 2.0
        self.kind = kind
        self.setObjectName(f"parameter-{_object_key(key)}")
        self.setProperty("role", "ascii-parameter")

        layout = QHBoxLayout(self)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setContentsMargins(
            0,
            _PARAMETER_ROW_TOP_BOTTOM,
            _PARAMETER_ROW_RIGHT,
            _PARAMETER_ROW_TOP_BOTTOM,
        )
        layout.setSpacing(4)

        name = QLabel(label)
        name.setObjectName(f"{self.objectName()}-label")
        name.setProperty("role", "parameter-label")
        name.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        name.setMinimumWidth(_PARAMETER_LABEL_WIDTH)
        name.setMaximumWidth(_PARAMETER_LABEL_WIDTH)
        layout.addWidget(name)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setObjectName(f"{self.objectName()}-slider")
        self.slider.setProperty("role", "parameter-slider")
        self.slider.setRange(
            0,
            max(1, round((self.maximum - self.minimum) / self.step)),
        )
        self.slider.setSingleStep(1)
        self.slider.setPageStep(min(10, max(1, self.slider.maximum() // 10)))
        self.slider.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.slider.setMinimumWidth(0)
        layout.addWidget(self.slider, 1)

        if kind == "int":
            spin: QSpinBox | QDoubleSpinBox = QSpinBox()
            spin.setRange(round(self.minimum), round(self.maximum))
            spin.setSingleStep(max(1, round(self.step)))
        else:
            spin = QDoubleSpinBox()
            spin.setRange(self.minimum, self.maximum)
            spin.setSingleStep(self.step)
            spin.setDecimals(_decimals(self.step))
        self.spin = spin
        self.spin.setObjectName(f"{self.objectName()}-value")
        self.spin.setProperty("role", "parameter-value")
        self.spin.setButtonSymbols(QDoubleSpinBox.ButtonSymbols.NoButtons)
        self.spin.setKeyboardTracking(True)
        self.spin.setFixedWidth(63)
        layout.addWidget(self.spin)

        self.slider.valueChanged.connect(self._slider_changed)
        self.spin.valueChanged.connect(self._spin_changed)
        self.set_value(value)

    @property
    def value(self) -> int | float:
        value = self.spin.value()
        return int(value) if self.kind == "int" else float(value)

    def _value_from_tick(self, tick: int) -> int | float:
        value = min(self.maximum, self.minimum + tick * self.step)
        return int(round(value)) if self.kind == "int" else value

    def _tick_from_value(self, value: int | float) -> int:
        return min(
            self.slider.maximum(),
            max(0, round((float(value) - self.minimum) / self.step)),
        )

    def set_value(self, value: int | float) -> None:
        normalized = int(round(value)) if self.kind == "int" else float(value)
        slider_blocker = QSignalBlocker(self.slider)
        spin_blocker = QSignalBlocker(self.spin)
        self.slider.setValue(self._tick_from_value(normalized))
        self.spin.setValue(normalized)
        del slider_blocker, spin_blocker

    def _slider_changed(self, tick: int) -> None:
        value = self._value_from_tick(tick)
        blocker = QSignalBlocker(self.spin)
        self.spin.setValue(value)
        del blocker
        self.changed.emit(self.key, value)

    def _spin_changed(self, value: float) -> None:
        normalized: int | float = (
            int(round(value)) if self.kind == "int" else float(value)
        )
        blocker = QSignalBlocker(self.slider)
        self.slider.setValue(self._tick_from_value(normalized))
        del blocker
        self.changed.emit(self.key, normalized)


class AsciiChoiceControl(QWidget):
    changed = Signal(str, object)

    def __init__(
        self,
        key: str,
        label: str,
        choices: Iterable[FilterValue],
        value: FilterValue,
        *,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.key = key
        self.setObjectName(f"parameter-{_object_key(key)}")
        self.setProperty("role", "ascii-parameter")
        layout = QHBoxLayout(self)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setContentsMargins(
            0,
            _PARAMETER_ROW_TOP_BOTTOM,
            _PARAMETER_ROW_RIGHT,
            _PARAMETER_ROW_TOP_BOTTOM,
        )
        layout.setSpacing(4)
        name = QLabel(label)
        name.setProperty("role", "parameter-label")
        name.setMinimumWidth(_PARAMETER_LABEL_WIDTH)
        name.setMaximumWidth(_PARAMETER_LABEL_WIDTH)
        layout.addWidget(name)
        self.combo = AsciiComboBox(object_name=f"{self.objectName()}-choice")
        self.combo.setMinimumWidth(0)
        self.combo.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        for choice in choices:
            self.combo.addItem(str(choice), choice)
        self.set_value(value)
        self.combo.currentIndexChanged.connect(self._emit_value)
        layout.addWidget(self.combo, 1)

    @property
    def value(self) -> FilterValue:
        return self.combo.currentData()

    def set_value(self, value: FilterValue) -> None:
        blocker = QSignalBlocker(self.combo)
        self.combo.setCurrentIndex(self.combo.findData(value))
        del blocker

    def _emit_value(self, _index: int) -> None:
        self.changed.emit(self.key, self.combo.currentData())


class AsciiBooleanControl(QWidget):
    changed = Signal(str, object)

    def __init__(
        self,
        key: str,
        label: str,
        value: bool,
        *,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.key = key
        self.setObjectName(f"parameter-{_object_key(key)}")
        self.setProperty("role", "ascii-parameter")
        layout = QHBoxLayout(self)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setContentsMargins(
            0,
            _PARAMETER_ROW_TOP_BOTTOM,
            _PARAMETER_ROW_RIGHT,
            _PARAMETER_ROW_TOP_BOTTOM,
        )
        self.checkbox = QCheckBox(label)
        self.checkbox.setProperty("role", "parameter-boolean")
        self.checkbox.setChecked(value)
        self.checkbox.toggled.connect(
            lambda checked: self.changed.emit(self.key, checked)
        )
        layout.addWidget(self.checkbox)
        layout.addStretch(1)

    @property
    def value(self) -> bool:
        return self.checkbox.isChecked()

    def set_value(self, value: bool) -> None:
        blocker = QSignalBlocker(self.checkbox)
        self.checkbox.setChecked(value)
        del blocker


ParameterControl = AsciiNumericControl | AsciiChoiceControl | AsciiBooleanControl


class AsciiFilterControls(QWidget):
    """Dynamic native controls driven directly by shared FilterSpec objects."""

    filter_changed = Signal(str)
    parameter_changed = Signal(str, object)
    reset_requested = Signal()

    def __init__(
        self,
        specs: tuple[FilterSpec, ...],
        values: dict[str, dict[str, FilterValue]],
        selected: str,
        parent: QWidget | None = None,
        *,
        show_parameters: bool = True,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("editor-filter-controls")
        self.setProperty("role", "filter-controls")
        self.specs = specs
        self.values = values
        self.selected_name = selected
        self.show_parameters = show_parameters
        self.parameter_controls: dict[str, ParameterControl] = {}

        layout = QVBoxLayout(self)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.selector_row = QWidget()
        self.selector_row.setProperty("role", "ascii-parameter")
        selector_layout = QHBoxLayout(self.selector_row)
        selector_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        selector_layout.setContentsMargins(
            0,
            _PARAMETER_ROW_TOP_BOTTOM,
            _PARAMETER_ROW_RIGHT,
            _PARAMETER_ROW_TOP_BOTTOM,
        )
        selector_layout.setSpacing(4)
        selector_label = QLabel("TYPE")
        selector_label.setProperty("role", "parameter-label")
        selector_label.setMinimumWidth(_PARAMETER_LABEL_WIDTH)
        selector_label.setMaximumWidth(_PARAMETER_LABEL_WIDTH)
        selector_layout.addWidget(selector_label)
        self.selector = AsciiComboBox(object_name="filter-selector")
        self.selector.setMinimumWidth(0)
        self.selector.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        selector_layout.addWidget(self.selector, 1)
        layout.addWidget(self.selector_row)

        self.parameter_box = QWidget()
        self.parameter_box.setProperty("role", "filter-parameter-box")
        self.parameter_layout = QVBoxLayout(self.parameter_box)
        self.parameter_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.parameter_layout.setContentsMargins(0, 0, 0, 0)
        self.parameter_layout.setSpacing(4)
        layout.addWidget(self.parameter_box)
        self.empty_label: QLabel | None = None

        self.compact_label = QLabel("[ PARAMETER CONTROLS HIDDEN ]")
        self.compact_label.setObjectName("filter-parameters-hidden")
        self.compact_label.setProperty("role", "empty-state")
        self.compact_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.compact_label.setWordWrap(True)
        self.compact_label.setMinimumWidth(0)
        self.compact_label.setMinimumHeight(34)
        self.compact_label.setToolTip("The filter keeps its current parameter values.")
        self.compact_label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.compact_label)

        self.error_label = QLabel()
        self.error_label.setObjectName("filter-parameter-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)

        self.reset_button = AsciiActionButton(
            "RESET PARAMETERS",
            object_name="reset-filter-parameters",
        )
        self.reset_button.setEnabled(bool(specs))
        self.reset_button.clicked.connect(self.reset_requested)
        layout.addWidget(self.reset_button)

        self.selector.currentIndexChanged.connect(self._selection_changed)
        self._populate_selector()
        self.rebuild()

    def _spec(self) -> FilterSpec | None:
        return next(
            (spec for spec in self.specs if spec.name == self.selected_name),
            None,
        )

    def _populate_selector(self) -> None:
        """Keep actual filter names as data while showing family labels."""
        groups = {name: title for title, names in IMAGE_FILTER_GROUPS for name in names}
        blocker = QSignalBlocker(self.selector)
        self.selector.clear()
        for spec in self.specs:
            group = groups.get(spec.name, "OTHER")
            self.selector.addItem(spec.name, spec.name)
            self.selector.setItemData(self.selector.count() - 1, group, Qt.ItemDataRole.ToolTipRole)
        self.selector.setCurrentIndex(self.selector.findData(self.selected_name))
        self.selector.setEnabled(bool(self.specs))
        self.selector_row.setVisible(bool(self.specs))
        self.reset_button.setEnabled(bool(self.specs))
        self.reset_button.setVisible(bool(self.specs) and self.show_parameters)
        del blocker

    def set_available(
        self, specs: tuple[FilterSpec, ...], selected: str, *, show_parameters: bool = True
    ) -> None:
        self.specs = specs
        self.selected_name = selected if any(spec.name == selected for spec in specs) else ""
        self.show_parameters = show_parameters
        self._populate_selector()
        self.rebuild()

    def _clear_parameters(self) -> None:
        self.parameter_controls.clear()
        self.empty_label = None
        while self.parameter_layout.count():
            item = self.parameter_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

    def rebuild(self) -> None:
        self._clear_parameters()
        spec = self._spec()
        self.compact_label.setVisible(spec is not None and not self.show_parameters)
        self.parameter_box.setVisible(spec is None or self.show_parameters)
        if spec is None:
            self.parameter_box.setMinimumHeight(116)
            self.parameter_layout.setContentsMargins(8, 12, 8, 12)
            unavailable = QLabel("[ FILTERS UNAVAILABLE ]\nENABLE FILTERS IN SETTINGS")
            unavailable.setObjectName("filter-empty-state")
            unavailable.setProperty("role", "empty-state")
            unavailable.setAlignment(Qt.AlignmentFlag.AlignCenter)
            unavailable.setWordWrap(True)
            unavailable.setMinimumWidth(0)
            unavailable.setMinimumHeight(92)
            unavailable.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
            self.parameter_layout.addWidget(unavailable)
            self.empty_label = unavailable
            return
        self.parameter_box.setMinimumHeight(0)
        self.parameter_layout.setContentsMargins(0, 0, 0, 0)
        if not self.show_parameters:
            return
        values = self.values[spec.name]
        for parameter in spec.parameters:
            control = self._control_for(parameter, values[parameter.key])
            control.changed.connect(self.parameter_changed)
            self.parameter_controls[parameter.key] = control
            self.parameter_layout.addWidget(control)

    @staticmethod
    def _control_for(
        parameter: FilterParameterSpec,
        value: FilterValue,
    ) -> ParameterControl:
        if parameter.kind in {"int", "float"}:
            return AsciiNumericControl(
                parameter.key,
                parameter.label.upper(),
                float(parameter.minimum),
                float(parameter.maximum),
                float(parameter.step),
                value,  # type: ignore[arg-type]
                kind=parameter.kind,
                odd=parameter.odd,
            )
        if parameter.kind == "choice":
            return AsciiChoiceControl(
                parameter.key,
                parameter.label.upper(),
                parameter.choices,
                value,
            )
        return AsciiBooleanControl(
            parameter.key,
            parameter.label.upper(),
            bool(value),
        )

    def _selection_changed(self, _index: int) -> None:
        value = self.selector.currentData()
        if value is None:
            return
        self.selected_name = str(value)
        self.set_error()
        self.rebuild()
        self.filter_changed.emit(self.selected_name)

    def set_selected(self, name: str) -> None:
        if name == self.selected_name and self.selector.currentData() == name:
            return
        blocker = QSignalBlocker(self.selector)
        self.selector.setCurrentIndex(self.selector.findData(name))
        del blocker
        self.selected_name = name
        self.rebuild()

    def sync_current(self) -> None:
        if self.selected_name not in self.values:
            return
        values = self.values[self.selected_name]
        for key, control in self.parameter_controls.items():
            control.set_value(values[key])  # type: ignore[arg-type]

    def set_error(self, text: str = "") -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))


class AsciiToneControls(QWidget):
    parameter_changed = Signal(str, object)

    def __init__(
        self,
        values: dict[str, float],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("tone-controls")
        self.setProperty("role", "tone-controls")
        self.values = values
        self.controls: dict[str, AsciiNumericControl] = {}
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(1)
        for spec in TONE_SPECS:
            control = self._control_for(spec, values[spec.key])
            control.changed.connect(self.parameter_changed)
            self.controls[spec.key] = control
            layout.addWidget(control)

    @staticmethod
    def _control_for(
        spec: AdjustmentSpec,
        value: float,
    ) -> AsciiNumericControl:
        return AsciiNumericControl(
            spec.key,
            spec.label,
            spec.minimum,
            spec.maximum,
            spec.step,
            value,
            kind=spec.kind,
        )

    def sync_values(self) -> None:
        for key, control in self.controls.items():
            control.set_value(self.values[key])

    def set_values(self, values: dict[str, float]) -> None:
        """Display a retained set without changing the controller draft."""
        for key, control in self.controls.items():
            if key in values:
                control.set_value(values[key])


__all__ = [
    "AsciiBooleanControl",
    "AsciiChoiceControl",
    "AsciiFilterControls",
    "AsciiNumericControl",
    "AsciiSectionLabel",
    "AsciiToneControls",
]
