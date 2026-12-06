"""Compose an already computed RGB preview without mutating its inputs.

This boundary does not load models, execute text or commit document history.
Only a ready interpretation compatible with the chosen backend may be composed.
"""
from __future__ import annotations

import numpy as np

from kernelft.domain.neural_reconstruction import (
    InterpretationStatus,
    ReconstructionCapability,
    ReconstructionInterpretation,
    ReconstructionScope,
)


def compose_reconstruction_preview(
    original: np.ndarray,
    restored: np.ndarray,
    interpretation: ReconstructionInterpretation,
    capability: ReconstructionCapability,
    *,
    selection: np.ndarray | None = None,
) -> np.ndarray:
    """Mix uint8 original and float RGB restoration, preserving masked pixels.

    Model output may overshoot 0..1; clamp before mixing. Selections are explicit
    boolean masks. Feathered or semantic masks are not part of this contract.
    """
    request = interpretation.request
    if interpretation.status != InterpretationStatus.READY or request is None:
        raise ValueError("interpretation is not executable")
    incompatibility = capability.incompatibility(request)
    if incompatibility:
        raise ValueError(incompatibility)
    if original.dtype != np.uint8 or original.ndim != 3 or original.shape[2] != 3 or not original.size:
        raise ValueError("original must be nonempty uint8 RGB")
    if restored.shape != original.shape or not np.issubdtype(restored.dtype, np.floating):
        raise ValueError("restoration must be float RGB at the original dimensions")
    if not np.isfinite(restored).all():
        raise ValueError("restoration contains nonfinite pixels")
    if request.scope == ReconstructionScope.SELECTION:
        if selection is None or selection.shape != original.shape[:2] or selection.dtype != np.bool_:
            raise ValueError("an explicit boolean selection is required")
        if not selection.any():
            raise ValueError("selection is empty")
    elif selection is not None:
        raise ValueError("selection supplied for a whole-image request")
    result = original.copy()
    if request.blend == 0:
        return result
    mixed = np.rint(original.astype(np.float64) * (1 - request.blend)
                    + np.clip(restored.astype(np.float64), 0, 1) * (255 * request.blend)).astype(np.uint8)
    if request.scope == ReconstructionScope.SELECTION:
        result[selection] = mixed[selection]
    else:
        result[:] = mixed
    return result
