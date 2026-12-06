"""Deterministic history snapshot for Neural Reconstruction."""
from __future__ import annotations

from dataclasses import dataclass, field

from kernelft.domain.protocols import ImageArray, ImageProcessor


@dataclass(frozen=True, slots=True)
class InstructIROperation:
    prompt: str
    result: ImageArray = field(repr=False, compare=False)
    token_limit: int = 200

    @property
    def label(self) -> str:
        return "Neural Reconstruction · InstructIR-7D"

    def apply(self, image: ImageArray, source: ImageArray,
              processor: ImageProcessor) -> ImageArray:
        del source, processor
        if image.shape != self.result.shape or image.dtype != self.result.dtype:
            raise ValueError("Reconstruction history image shape or type changed")
        return self.result.copy()
