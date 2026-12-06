"""Validated reconstruction intents; no model, filesystem or UI dependencies."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite


class ReconstructionTask(str, Enum):
    AUTO = "auto"
    DENOISE = "denoise"
    DEBLUR = "deblur"
    DEHAZE = "dehaze"
    DERAIN = "derain"
    LOW_LIGHT = "low_light"


class ReconstructionScope(str, Enum):
    IMAGE = "image"
    SELECTION = "selection"


class InterpretationStatus(str, Enum):
    READY = "ready"
    NO_CHANGE = "no_change"
    NEEDS_SELECTION = "needs_selection"
    AMBIGUOUS = "ambiguous"
    UNSUPPORTED = "unsupported"


@dataclass(frozen=True, slots=True)
class ReconstructionRequest:
    tasks: tuple[ReconstructionTask, ...]
    preserve: tuple[ReconstructionTask, ...] = ()
    scope: ReconstructionScope = ReconstructionScope.IMAGE
    # Linear output mixing, not a promise about the model's degradation strength.
    blend: float = 0.5
    parser_version: str = "bounded-es-en-v1"

    def __post_init__(self):
        if not isinstance(self.tasks, tuple) or not isinstance(self.preserve, tuple):
            raise ValueError("tasks and constraints must be immutable tuples")
        if not self.tasks or any(not isinstance(t, ReconstructionTask) for t in self.tasks + self.preserve):
            raise ValueError("tasks must contain typed reconstruction actions")
        if len(set(self.tasks)) != len(self.tasks) or len(set(self.preserve)) != len(self.preserve):
            raise ValueError("duplicate task")
        if set(self.tasks) & set(self.preserve):
            raise ValueError("cannot restore and preserve the same degradation")
        if ReconstructionTask.AUTO in self.preserve or (ReconstructionTask.AUTO in self.tasks and (len(self.tasks) != 1 or self.preserve)):
            raise ValueError("automatic restoration cannot promise selective preservation")
        if not isinstance(self.scope, ReconstructionScope):
            raise ValueError("invalid scope")
        if isinstance(self.blend, bool) or not isfinite(self.blend) or not 0 <= self.blend <= 1:
            raise ValueError("blend must be finite and within 0..1")


@dataclass(frozen=True, slots=True)
class ReconstructionInterpretation:
    status: InterpretationStatus
    reason: str
    request: ReconstructionRequest | None = None


@dataclass(frozen=True, slots=True)
class ReconstructionCapability:
    """Capabilities are granted by validation, never inferred from model size."""
    model_id: str
    tasks: frozenset[ReconstructionTask]
    selective_preservation: bool = False
    multiple_tasks: bool = False

    def incompatibility(self, request: ReconstructionRequest) -> str | None:
        if not set(request.tasks) <= self.tasks:
            return "model_does_not_support_requested_task"
        if request.preserve and not self.selective_preservation:
            return "selective_preservation_not_validated"
        if len(request.tasks) > 1 and not self.multiple_tasks:
            return "multiple_tasks_not_validated"
        return None


MIRAGE_AUTOMATIC = ReconstructionCapability(
    "mirage-tiny-5d", frozenset({ReconstructionTask.AUTO}),
)
INSTRUCTIR_SINGLE_TASK = ReconstructionCapability(
    "instructir-7d", frozenset(t for t in ReconstructionTask if t != ReconstructionTask.AUTO),
)
