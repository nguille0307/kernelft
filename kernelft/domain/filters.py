from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Mapping


FilterValue = bool | int | float | str


@dataclass(frozen=True, slots=True)
class FilterParameterSpec:
    key: str
    label: str
    kind: str
    default: FilterValue
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    choices: tuple[FilterValue, ...] = ()
    unit: str = ""
    odd: bool = False

    def normalize(self, value: object) -> FilterValue:
        if self.kind == "bool":
            if isinstance(value, bool):
                return value
            if isinstance(value, str) and value.lower() in {"true", "false"}:
                return value.lower() == "true"
            raise ValueError(f"{self.label} must be true or false")
        if self.kind == "choice":
            if value not in self.choices:
                raise ValueError(f"{self.label} must be one of {self.choices}")
            return value  # type: ignore[return-value]
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{self.label} must be numeric") from exc
        if not isfinite(number):
            raise ValueError(f"{self.label} must be finite")
        if self.kind == "int":
            if not number.is_integer():
                raise ValueError(f"{self.label} must be an integer")
            result: FilterValue = int(number)
            if self.odd and int(result) % 2 == 0:
                raise ValueError(f"{self.label} must be odd")
        else:
            result = number
        if self.minimum is not None and float(result) < self.minimum:
            raise ValueError(f"{self.label} must be at least {self.minimum:g}")
        if self.maximum is not None and float(result) > self.maximum:
            raise ValueError(f"{self.label} must be at most {self.maximum:g}")
        return result


@dataclass(frozen=True, slots=True)
class FilterSpec:
    name: str
    parameters: tuple[FilterParameterSpec, ...]

    @property
    def defaults(self) -> Mapping[str, FilterValue]:
        return MappingProxyType({parameter.key: parameter.default for parameter in self.parameters})

    def normalize(self, values: Mapping[str, object] | None = None) -> dict[str, FilterValue]:
        supplied = values or {}
        known = {parameter.key for parameter in self.parameters}
        unknown = set(supplied) - known
        if unknown:
            raise ValueError(f"Unknown {self.name} parameters: {', '.join(sorted(unknown))}")
        normalized = {
            parameter.key: parameter.normalize(supplied.get(parameter.key, parameter.default))
            for parameter in self.parameters
        }
        self._validate_combination(normalized)
        return normalized

    def _validate_combination(self, values: Mapping[str, FilterValue]) -> None:
        if self.name == "Edge Detection" and int(values["low_threshold"]) >= int(values["high_threshold"]):
            raise ValueError("Low threshold must be lower than high threshold")
        if self.name == "Grayscale" and sum(float(values[key]) for key in ("red", "green", "blue")) <= 0:
            raise ValueError("At least one grayscale channel weight must be greater than zero")


def number(
    key: str, label: str, default: float, minimum: float, maximum: float,
    step: float, unit: str = "",
) -> FilterParameterSpec:
    return FilterParameterSpec(key, label, "float", default, minimum, maximum, step, unit=unit)


def integer(
    key: str, label: str, default: int, minimum: int, maximum: int,
    step: int = 1, unit: str = "", odd: bool = False,
) -> FilterParameterSpec:
    return FilterParameterSpec(
        key, label, "int", default, minimum, maximum, step, unit=unit, odd=odd,
    )


def choice(key: str, label: str, default: FilterValue, choices: tuple[FilterValue, ...]) -> FilterParameterSpec:
    return FilterParameterSpec(key, label, "choice", default, choices=choices)


def boolean(key: str, label: str, default: bool) -> FilterParameterSpec:
    return FilterParameterSpec(key, label, "bool", default)


FILTER_SPECS = (
    FilterSpec("Blur", (
        integer("radius", "Radius", 4, 1, 25),
        number("sigma_x", "Sigma X", 0.0, 0.0, 30.0, 0.1),
        number("sigma_y", "Sigma Y", 0.0, 0.0, 30.0, 0.1),
    )),
    FilterSpec("Sharpen", (number("amount", "Amount", 1.0, 0.0, 3.0, 0.05),)),
    FilterSpec("Sobel X", (
        choice("kernel_size", "Kernel", 3, (1, 3, 5, 7)),
        number("scale", "Scale", 1.0, 0.1, 5.0, 0.1),
        integer("delta", "Delta", 0, -255, 255),
        integer("threshold", "Threshold", 0, 0, 255),
    )),
    FilterSpec("Sobel Y", (
        choice("kernel_size", "Kernel", 3, (1, 3, 5, 7)),
        number("scale", "Scale", 1.0, 0.1, 5.0, 0.1),
        integer("delta", "Delta", 0, -255, 255),
        integer("threshold", "Threshold", 0, 0, 255),
    )),
    FilterSpec("Laplacian", (
        choice("kernel_size", "Kernel", 3, (1, 3, 5, 7)),
        number("scale", "Scale", 1.0, 0.1, 5.0, 0.1),
        integer("delta", "Delta", 0, -255, 255),
        integer("threshold", "Threshold", 0, 0, 255),
    )),
    FilterSpec("Emboss", (
        choice("angle", "Angle", 135, tuple(range(0, 360, 45))),
        number("amount", "Amount", 1.0, 0.0, 3.0, 0.05),
        integer("offset", "Offset", 128, 0, 255),
    )),
    FilterSpec("Grayscale", (
        number("red", "Red weight", 0.299, 0.0, 1.0, 0.001),
        number("green", "Green weight", 0.587, 0.0, 1.0, 0.001),
        number("blue", "Blue weight", 0.114, 0.0, 1.0, 0.001),
    )),
    FilterSpec("Edge Detection", (
        integer("low_threshold", "Low threshold", 50, 0, 254),
        integer("high_threshold", "High threshold", 95, 1, 255),
        choice("aperture", "Aperture", 3, (3, 5, 7)),
        boolean("l2_gradient", "L2 gradient", False),
    )),
    FilterSpec("Bilateral Filter", (
        integer("diameter", "Diameter", 9, 1, 31, odd=True),
        number("sigma_color", "Sigma color", 75.0, 1.0, 200.0, 1.0),
        number("sigma_space", "Sigma space", 75.0, 1.0, 200.0, 1.0),
    )),
    FilterSpec("Unsharp Mask", (
        integer("radius", "Radius", 2, 1, 15),
        number("sigma", "Sigma", 1.0, 0.0, 20.0, 0.1),
        number("amount", "Amount", 1.8, 0.0, 5.0, 0.05),
        integer("threshold", "Threshold", 0, 0, 255),
    )),
    FilterSpec("Median Blur", (integer("radius", "Radius", 2, 1, 15),)),
    FilterSpec("Threshold", (
        choice("method", "Method", "Gaussian", ("Gaussian", "Mean")),
        integer("block_size", "Block size", 11, 3, 51, 2, odd=True),
        number("c", "C", 2.0, -50.0, 50.0, 0.5),
        boolean("invert", "Invert", True),
    )),
    FilterSpec("Morphology", (
        choice("operation", "Operation", "Dilate", (
            "Erode", "Dilate", "Open", "Close", "Gradient", "Top Hat", "Black Hat",
        )),
        choice("shape", "Shape", "Rectangle", ("Rectangle", "Ellipse", "Cross")),
        integer("radius", "Radius", 1, 1, 15),
        integer("iterations", "Iterations", 1, 1, 10),
    )),
    FilterSpec("Gabor", (
        number("lambda", "Lambda", 10.0, 1.0, 50.0, 0.1),
        number("theta", "Theta", 0.0, 0.0, 180.0, 1.0, "°"),
        number("sigma", "Sigma", 4.0, 0.1, 30.0, 0.1),
        number("psi", "Psi", 0.0, -180.0, 180.0, 1.0, "°"),
        number("gamma", "Gamma", 0.5, 0.05, 2.0, 0.05),
        integer("kernel_size", "Kernel", 31, 3, 101, 2, odd=True),
    )),
    FilterSpec("Scharr", (
        choice("direction", "Direction", "Magnitude", ("X", "Y", "Magnitude")),
        number("scale", "Scale", 1.0, 0.1, 5.0, 0.1),
        integer("delta", "Delta", 0, -255, 255),
        integer("threshold", "Threshold", 0, 0, 255),
    )),
    FilterSpec("Identity", ()),
)

FILTER_SPEC_BY_NAME = MappingProxyType({spec.name: spec for spec in FILTER_SPECS})


def normalize_filter_parameters(
    name: str, values: Mapping[str, object] | None = None,
) -> dict[str, FilterValue]:
    try:
        spec = FILTER_SPEC_BY_NAME[name]
    except KeyError as exc:
        raise ValueError(f"Unsupported filter: {name}") from exc
    return spec.normalize(values)
