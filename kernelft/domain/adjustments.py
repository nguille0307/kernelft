"""Shared numeric contracts for RGB/tone and kernel adjustment controls."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True, slots=True)
class AdjustmentSpec:
    """UI-neutral range/default metadata already enforced by KernelFT controls."""

    key: str
    label: str
    minimum: float
    maximum: float
    step: float
    default: float
    kind: str = "float"

    def normalize(self, value: object) -> float:
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{self.label} must be numeric") from exc
        if not isfinite(number):
            raise ValueError(f"{self.label} must be finite")
        if not self.minimum <= number <= self.maximum:
            raise ValueError(
                f"{self.label} must be from {self.minimum:g} to {self.maximum:g}"
            )
        return float(round(number)) if self.kind == "int" else number


TONE_SPECS = (
    AdjustmentSpec("Red", "RED", 0.0, 2.0, 0.01, 1.0),
    AdjustmentSpec("Green", "GREEN", 0.0, 2.0, 0.01, 1.0),
    AdjustmentSpec("Blue", "BLUE", 0.0, 2.0, 0.01, 1.0),
    AdjustmentSpec("Brightness", "BRIGHTNESS", -100.0, 100.0, 1.0, 0.0),
    AdjustmentSpec("Contrast", "CONTRAST", 0.5, 2.0, 0.01, 1.0),
)
KERNEL_PARAMETER_SPECS = (
    AdjustmentSpec("Intensity", "INTENSITY", 0.0, 1.0, 0.01, 1.0),
    *TONE_SPECS,
)
KERNEL_PARAMETER_SPEC_BY_KEY: Mapping[str, AdjustmentSpec] = MappingProxyType(
    {spec.key: spec for spec in KERNEL_PARAMETER_SPECS}
)

TONE_SPEC_BY_KEY: Mapping[str, AdjustmentSpec] = MappingProxyType(
    {spec.key: spec for spec in TONE_SPECS}
)


__all__ = [
    "AdjustmentSpec",
    "KERNEL_PARAMETER_SPECS",
    "KERNEL_PARAMETER_SPEC_BY_KEY",
    "TONE_SPECS",
    "TONE_SPEC_BY_KEY",
]
