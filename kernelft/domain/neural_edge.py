"""Stable domain contract for neural edge inference and history operations."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Protocol

from .protocols import ImageArray, ImageProcessor


# Emergency rollback: False restores the original single Thin v2 UI and values.
NEURAL_EDGE_INTERPRETATIONS_ENABLED = True

# Calibration of the 1.x bundled model; newer models ship their own table in the contract.
LEGACY_PRESETS: "Mapping[str, tuple[float, float]]" = {
    "structural": (0.90, 0.60),
    "balanced": (0.80, 0.50),
    "texture": (0.65, 0.50),
}


@dataclass(frozen=True, slots=True)
class NeuralEdgeParameters:
    """Post-processing controls that never alter source RGB values."""

    detail: float = 0.5
    threshold: float = 0.5
    width: int = 1
    refinement: str = "legacy-v1"
    preset_id: str = "custom"
    preset_version: int = 1
    weak_ratio: float = 0.5

    @classmethod
    def refined(
        cls,
        threshold: float = 0.8,
        width: int = 1,
        *,
        preset_id: str = "balanced",
        preset_version: int = 1,
        weak_ratio: float = 0.5,
    ) -> "NeuralEdgeParameters":
        return cls(
            0.0, threshold, width, "thin-v2", preset_id,
            preset_version, weak_ratio,
        )

    @classmethod
    def preset(cls, preset_id: str,
               table: "Mapping[str, tuple[float, float]] | None" = None) -> "NeuralEdgeParameters":
        """Return one frozen interpretation with all effective values.

        ``table`` comes from the active model's contract (thresholds are model-specific);
        without one the 1.x calibration is used.
        """
        try:
            threshold, weak_ratio = (table or LEGACY_PRESETS)[preset_id]
        except KeyError as exc:
            raise ValueError(f"Unknown Neural Edge preset: {preset_id}") from exc
        return cls.refined(
            threshold,
            1,
            preset_id=preset_id,
            preset_version=1,
            weak_ratio=weak_ratio,
        )

    def __post_init__(self) -> None:
        if not isfinite(self.detail) or not 0.0 <= self.detail <= 1.0:
            raise ValueError("detail must be from 0 to 1")
        if not isfinite(self.threshold) or not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be from 0 to 1")
        if self.refinement not in {"legacy-v1", "thin-v2"}:
            raise ValueError("Unknown refinement version")
        if self.preset_id not in {"custom", "structural", "balanced", "texture"}:
            raise ValueError("Unknown Neural Edge preset")
        if self.preset_version < 1:
            raise ValueError("preset_version must be positive")
        if not isfinite(self.weak_ratio) or not 0.0 < self.weak_ratio < 1.0:
            raise ValueError("weak_ratio must be between 0 and 1")
        allowed = {1, 3, 5} if self.refinement == "thin-v2" else {1, 2, 3}
        if self.width not in allowed:
            raise ValueError(f"width must be one of {sorted(allowed)}")
        if self.refinement == "thin-v2" and self.detail != 0:
            raise ValueError("thin-v2 does not support detail fusion")


class NeuralEdgeProcessor(Protocol):
    @property
    def active_model_sha256(self) -> str | None: ...

    def process(
        self,
        image: ImageArray,
        parameters: NeuralEdgeParameters,
        *,
        model_sha256: str | None = None,
        preview: bool = False,
    ) -> ImageArray: ...


@dataclass(frozen=True, slots=True)
class NeuralEdgeOperation:
    """Reproducible history entry pinned to one immutable model artifact."""

    runtime: NeuralEdgeProcessor
    model_sha256: str
    parameters: NeuralEdgeParameters
    preprocessing_id: str

    @property
    def label(self) -> str:
        name = self.parameters.preset_id.title()
        return f"Neural Edge RGB · {name}" if name != "Custom" else "Neural Edge RGB"

    def apply(
        self,
        image: ImageArray,
        source: ImageArray,
        processor: ImageProcessor,
    ) -> ImageArray:
        del source, processor
        return self.runtime.process(
            image,
            self.parameters,
            model_sha256=self.model_sha256,
            preview=False,
        )


__all__ = [
    "LEGACY_PRESETS", "NEURAL_EDGE_INTERPRETATIONS_ENABLED", "NeuralEdgeOperation",
    "NeuralEdgeParameters", "NeuralEdgeProcessor",
]
