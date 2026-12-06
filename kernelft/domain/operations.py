from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Protocol

from .filters import FilterValue
from .protocols import ImageArray, ImageProcessor
from .selections import PackedMask


FilterParameters = tuple[tuple[str, FilterValue], ...]


def freeze_filter_parameters(values: Mapping[str, FilterValue] | None = None) -> FilterParameters:
    return tuple(sorted((values or {}).items()))


class EditOperation(Protocol):
    @property
    def label(self) -> str: ...
    def apply(self, image: ImageArray, source: ImageArray, processor: ImageProcessor) -> ImageArray: ...


@dataclass(frozen=True, slots=True)
class FilterOperation:
    name: str
    parameters: FilterParameters = ()

    @property
    def label(self) -> str:
        return f"Filter: {self.name}"

    def apply(self, image, source, processor):
        return processor.apply_filter(image, self.name, dict(self.parameters))


@dataclass(frozen=True, slots=True)
class ZoneFilterOperation:
    name: str
    cells: frozenset[tuple[int, int]]
    grid_size: int
    parameters: FilterParameters = ()

    @property
    def label(self) -> str:
        return f"Zone filter: {self.name}"

    def apply(self, image, source, processor):
        return processor.apply_filter_to_cells(
            image, self.cells, self.grid_size, self.name, dict(self.parameters)
        )


@dataclass(frozen=True, slots=True)
class MaskFilterOperation:
    name: str
    mask: PackedMask
    parameters: FilterParameters = ()

    @property
    def label(self) -> str:
        return f"Pixel zone filter: {self.name}"

    def apply(self, image, source, processor):
        return processor.apply_filter_to_mask(
            image, self.mask, self.name, dict(self.parameters)
        )


@dataclass(frozen=True, slots=True)
class ToneOperation:
    red: float = 1.0
    green: float = 1.0
    blue: float = 1.0
    brightness: float = 0.0
    contrast: float = 1.0

    @property
    def label(self) -> str:
        return "RGB and tone"

    @property
    def is_identity(self) -> bool:
        return (
            self.red == self.green == self.blue == 1.0
            and self.brightness == 0.0 and self.contrast == 1.0
        )

    def apply(self, image, source, processor):
        return processor.apply_tone(
            image, self.red, self.green, self.blue, self.brightness, self.contrast
        )


@dataclass(frozen=True, slots=True)
class CompositeOperation:
    """Apply several draft operations in order without losing their context."""

    operations: tuple[EditOperation, ...]

    def __post_init__(self) -> None:
        if not self.operations:
            raise ValueError("a composite operation needs at least one operation")

    @property
    def label(self) -> str:
        return " + ".join(operation.label for operation in self.operations)

    def apply(self, image, source, processor):
        result = image
        for operation in self.operations:
            result = operation.apply(result, source, processor)
        return result


@dataclass(frozen=True, slots=True)
class KernelOperation:
    kernel: tuple[tuple[float, ...], ...]
    intensity: float = 1.0
    red: float = 1.0
    green: float = 1.0
    blue: float = 1.0
    brightness: float = 0.0
    contrast: float = 1.0

    def __post_init__(self) -> None:
        size = len(self.kernel)
        if size < 1 or size % 2 == 0 or any(len(row) != size for row in self.kernel):
            raise ValueError("kernel must be a square odd-sized matrix")
        values = [value for row in self.kernel for value in row]
        values.extend((self.intensity, self.red, self.green, self.blue, self.brightness, self.contrast))
        if not all(isfinite(float(value)) for value in values):
            raise ValueError("kernel and adjustment values must be finite")

    @property
    def label(self) -> str:
        return "Custom kernel"

    def apply(self, image, source, processor):
        return processor.apply_kernel(
            image, self.kernel, self.intensity, self.red, self.green, self.blue,
            self.brightness, self.contrast,
        )


@dataclass(frozen=True, slots=True)
class ResetOperation:
    @property
    def label(self) -> str:
        return "Restore source"

    def apply(self, image, source, processor):
        return source.copy()
