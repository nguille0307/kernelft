"""Presentation groups for image filters and kernel presets.

Processing still uses the complete registries in ``filters`` and ``kernels``.
"""

from __future__ import annotations

from kernelft.domain.filters import FILTER_SPECS, FilterSpec
from kernelft.domain.kernels import KERNEL_PRESETS


IMAGE_FILTER_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("SMOOTHING", ("Blur", "Median Blur", "Bilateral Filter")),
    ("BASICS", ("Identity", "Grayscale")),
    ("DETAIL", ("Sharpen", "Unsharp Mask", "Emboss")),
    ("EDGES", ("Sobel X", "Sobel Y", "Scharr", "Laplacian", "Edge Detection")),
    ("STRUCTURE", ("Threshold", "Morphology", "Gabor")),
)

KERNEL_PRESET_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("BASICS", ("Identity",)),
    ("SMOOTHING", ("Box Blur", "Gaussian Blur")),
    ("DETAIL", ("Sharpen", "Emboss")),
    ("EDGES", ("Sobel X", "Sobel Y", "Scharr Horizontal", "Scharr Vertical", "Laplacian / Edge")),
)

# Gabor's adjustable wave parameters are part of its usable workflow. Keep its
# visibility preference saved, but omit it from the picker while controls are hidden.
FILTERS_REQUIRING_VISIBLE_PARAMETERS = frozenset({"Gabor"})


def grouped_names(mode: str) -> tuple[str, ...]:
    groups = KERNEL_PRESET_GROUPS if mode == "kernel" else IMAGE_FILTER_GROUPS
    return tuple(name for _group, names in groups for name in names)


def grouped_filter_specs(specs: tuple[FilterSpec, ...]) -> tuple[FilterSpec, ...]:
    by_name = {spec.name: spec for spec in specs}
    ordered = [by_name[name] for name in grouped_names("editor") if name in by_name]
    # Third-party processors may add filters without changing the built-in groups.
    ordered.extend(spec for spec in specs if spec.name not in set(grouped_names("editor")))
    return tuple(ordered)


assert set(grouped_names("editor")) == {spec.name for spec in FILTER_SPECS}
assert set(grouped_names("kernel")) == set(KERNEL_PRESETS)
