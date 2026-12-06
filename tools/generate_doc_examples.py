"""Generate deterministic documentation images through KernelFT's real engine."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from kernelft.domain.kernels import KERNEL_PRESETS
from kernelft.domain.operations import FilterOperation, KernelOperation, freeze_filter_parameters
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "kernelft" / "ui" / "assets" / "docs"


def synthetic_reference() -> np.ndarray:
    """Return a fixed BGR image with gradients, edges, texture and fine text."""
    height, width = 200, 320
    y, x = np.indices((height, width), dtype=np.float32)
    blue = np.clip(28 + x * 0.55, 0, 255)
    green = np.clip(35 + y * 0.85, 0, 255)
    red = np.clip(45 + (x + y) * 0.38, 0, 255)
    image = np.stack((blue, green, red), axis=2).astype(np.uint8)
    cv2.rectangle(image, (18, 20), (118, 92), (225, 90, 35), -1)
    cv2.circle(image, (230, 60), 38, (35, 205, 245), -1)
    cv2.line(image, (8, 160), (310, 110), (245, 245, 245), 4, cv2.LINE_AA)
    for offset in range(0, 90, 8):
        cv2.line(image, (160 + offset, 135), (120 + offset, 198), (24, 30, 34), 2)
    cv2.putText(
        image, "KERNEL", (24, 137), cv2.FONT_HERSHEY_SIMPLEX, 0.72,
        (250, 250, 250), 2, cv2.LINE_AA,
    )
    noise = np.random.default_rng(20260830).integers(-7, 8, image.shape, dtype=np.int16)
    return np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)


def _wide_kernel(size: int) -> tuple[tuple[float, ...], ...]:
    weights = {5: (0.35, 0.15), 7: (0.20, 0.10, 0.05)}[size]
    matrix = np.zeros((size, size), dtype=np.float32)
    center = size // 2
    for distance, weight in enumerate(weights, start=1):
        matrix[center - distance, center] = -weight
        matrix[center + distance, center] = -weight
        matrix[center, center - distance] = -weight
        matrix[center, center + distance] = -weight
    matrix[center, center] = 1.0 + 4.0 * sum(weights)
    return tuple(tuple(float(value) for value in row) for row in matrix)


def generate(output: Path) -> dict[str, object]:
    output.mkdir(parents=True, exist_ok=True)
    processor = OpenCVImageProcessor()
    source = synthetic_reference()
    filters = {
        "blur.png": FilterOperation(
            "Blur", freeze_filter_parameters({"radius": 5, "sigma_x": 0.0, "sigma_y": 0.0})
        ),
        "sobel.png": FilterOperation(
            "Sobel X", freeze_filter_parameters(
                {"kernel_size": 3, "scale": 1.0, "delta": 0, "threshold": 0}
            )
        ),
        "scharr.png": FilterOperation(
            "Scharr", freeze_filter_parameters(
                {"direction": "Magnitude", "scale": 1.0, "delta": 0, "threshold": 0}
            )
        ),
        "sharpen.png": FilterOperation(
            "Sharpen", freeze_filter_parameters({"amount": 1.0})
        ),
        "threshold.png": FilterOperation(
            "Threshold", freeze_filter_parameters(
                {"method": "Gaussian", "block_size": 11, "c": 2.0, "invert": True}
            )
        ),
    }
    filters["gabor.png"] = FilterOperation("Gabor")
    filters["grayscale.png"] = FilterOperation("Grayscale")
    results: dict[str, np.ndarray] = {"reference.png": source}
    labels: dict[str, str] = {"reference.png": "synthetic_reference"}
    for filename, operation in filters.items():
        results[filename] = operation.apply(source, source, processor)
        labels[filename] = operation.label
    results["morphology.png"] = processor.apply_filter(
        results["threshold.png"], "Morphology",
        {"operation": "Dilate", "shape": "Rectangle", "radius": 1, "iterations": 1},
    )
    labels["morphology.png"] = "Threshold followed by Dilate, Rectangle, radius 1, iterations 1"
    results["zone.png"] = processor.apply_filter_to_cells(
        source, ((1, 1), (1, 2), (2, 1), (2, 2)), 3, "Grayscale",
    )
    labels["zone.png"] = "Grayscale in lower-right four cells of a 3x3 grid"
    kernels = {
        "kernel-3.png": KERNEL_PRESETS["Sharpen"],
        "kernel-5.png": _wide_kernel(5),
        "kernel-7.png": _wide_kernel(7),
    }
    for filename, kernel in kernels.items():
        operation = KernelOperation(kernel, intensity=0.72)
        results[filename] = operation.apply(source, source, processor)
        labels[filename] = operation.label

    manifest_files: dict[str, object] = {}
    for filename, image in results.items():
        destination = output / filename
        if not cv2.imwrite(str(destination), image):
            raise OSError(f"Could not write {destination}")
        manifest_files[filename] = {
            "operation": labels[filename],
            "width": int(image.shape[1]),
            "height": int(image.shape[0]),
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        }
    manifest = {
        "generator": "tools/generate_doc_examples.py",
        "engine": "kernelft.infrastructure.image_processor.OpenCVImageProcessor",
        "seed": 20260830,
        "files": manifest_files,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest = generate(args.output.resolve())
    print(f"Generated {len(manifest['files'])} documentation images in {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
