from __future__ import annotations

from math import pi
from pathlib import Path
from typing import Mapping

import cv2
import numpy as np

from kernelft.infrastructure.files import read_image

from kernelft.domain.filters import (
    FILTER_SPECS, FilterSpec, FilterValue, normalize_filter_parameters,
)
from kernelft.domain.selections import PackedMask


class OpenCVImageProcessor:
    @property
    def filter_specs(self) -> tuple[FilterSpec, ...]:
        return FILTER_SPECS

    @property
    def filter_names(self) -> tuple[str, ...]:
        return tuple(spec.name for spec in self.filter_specs)

    def read(self, path: Path) -> np.ndarray:
        image = read_image(path)
        if image is None:
            raise ValueError(f"Could not read image: {path}")
        return image

    @staticmethod
    def _bgr(image: np.ndarray) -> np.ndarray:
        if image is None:
            raise ValueError("image cannot be None")
        if image.ndim == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        if image.ndim == 3 and image.shape[2] == 3:
            return image
        raise ValueError("expected a grayscale or BGR image")

    @staticmethod
    def _gray(image: np.ndarray) -> np.ndarray:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    @staticmethod
    def _threshold_gradient(image: np.ndarray, threshold: int) -> np.ndarray:
        result = cv2.convertScaleAbs(image)
        if threshold:
            _ignored, result = cv2.threshold(result, threshold, 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)

    def apply_filter(
        self, image: np.ndarray, name: str,
        parameters: Mapping[str, FilterValue] | None = None,
    ) -> np.ndarray:
        source = self._bgr(image).copy()
        values = normalize_filter_parameters(name, parameters)
        gray = lambda: self._gray(source)

        if name == "Identity":
            result = source.copy()
        elif name == "Blur":
            radius = int(values["radius"])
            result = cv2.GaussianBlur(
                source, (radius * 2 + 1, radius * 2 + 1),
                float(values["sigma_x"]), sigmaY=float(values["sigma_y"]),
            )
        elif name == "Sharpen":
            kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], np.float32)
            sharpened = cv2.filter2D(source, -1, kernel, borderType=cv2.BORDER_REFLECT)
            amount = float(values["amount"])
            result = cv2.addWeighted(source, 1.0 - amount, sharpened, amount, 0)
        elif name in {"Sobel X", "Sobel Y"}:
            dx, dy = (1, 0) if name == "Sobel X" else (0, 1)
            derivative = cv2.Sobel(
                gray(), cv2.CV_32F, dx, dy, ksize=int(values["kernel_size"]),
                scale=float(values["scale"]), delta=float(values["delta"]),
                borderType=cv2.BORDER_REFLECT,
            )
            result = self._threshold_gradient(derivative, int(values["threshold"]))
        elif name == "Laplacian":
            derivative = cv2.Laplacian(
                gray(), cv2.CV_32F, ksize=int(values["kernel_size"]),
                scale=float(values["scale"]), delta=float(values["delta"]),
                borderType=cv2.BORDER_REFLECT,
            )
            result = self._threshold_gradient(derivative, int(values["threshold"]))
        elif name == "Emboss":
            base = np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]], np.float32)
            rotation = cv2.getRotationMatrix2D((1, 1), float(values["angle"]) - 135.0, 1.0)
            kernel = cv2.warpAffine(base, rotation, (3, 3), flags=cv2.INTER_NEAREST)
            response = cv2.filter2D(source, cv2.CV_32F, kernel, borderType=cv2.BORDER_REFLECT)
            embossed = np.clip(response + float(values["offset"]), 0, 255).astype(np.uint8)
            amount = float(values["amount"])
            result = cv2.addWeighted(source, 1.0 - amount, embossed, amount, 0)
        elif name == "Grayscale":
            total = sum(float(values[key]) for key in ("red", "green", "blue"))
            weights = np.array([
                float(values["blue"]) / total, float(values["green"]) / total,
                float(values["red"]) / total,
            ], dtype=np.float32)
            mono = np.clip(source.astype(np.float32) @ weights, 0, 255).astype(np.uint8)
            result = cv2.cvtColor(mono, cv2.COLOR_GRAY2BGR)
        elif name == "Edge Detection":
            edges = cv2.Canny(
                gray(), int(values["low_threshold"]), int(values["high_threshold"]),
                apertureSize=int(values["aperture"]), L2gradient=bool(values["l2_gradient"]),
            )
            result = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        elif name == "Bilateral Filter":
            result = cv2.bilateralFilter(
                source, int(values["diameter"]), float(values["sigma_color"]),
                float(values["sigma_space"]),
            )
        elif name == "Unsharp Mask":
            radius = int(values["radius"])
            blurred = cv2.GaussianBlur(
                source, (radius * 2 + 1, radius * 2 + 1), float(values["sigma"]),
            )
            mask = source.astype(np.float32) - blurred.astype(np.float32)
            threshold = int(values["threshold"])
            if threshold:
                mask[np.max(np.abs(mask), axis=2) < threshold] = 0
            result = np.clip(
                source.astype(np.float32) + float(values["amount"]) * mask, 0, 255,
            ).astype(np.uint8)
        elif name == "Median Blur":
            radius = int(values["radius"])
            result = cv2.medianBlur(source, radius * 2 + 1)
        elif name == "Threshold":
            method = (
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C
                if values["method"] == "Gaussian" else cv2.ADAPTIVE_THRESH_MEAN_C
            )
            threshold_type = cv2.THRESH_BINARY_INV if values["invert"] else cv2.THRESH_BINARY
            mono = cv2.adaptiveThreshold(
                gray(), 255, method, threshold_type, int(values["block_size"]), float(values["c"]),
            )
            result = cv2.cvtColor(mono, cv2.COLOR_GRAY2BGR)
        elif name == "Morphology":
            operations = {
                "Erode": cv2.MORPH_ERODE, "Dilate": cv2.MORPH_DILATE,
                "Open": cv2.MORPH_OPEN, "Close": cv2.MORPH_CLOSE,
                "Gradient": cv2.MORPH_GRADIENT, "Top Hat": cv2.MORPH_TOPHAT,
                "Black Hat": cv2.MORPH_BLACKHAT,
            }
            shapes = {
                "Rectangle": cv2.MORPH_RECT, "Ellipse": cv2.MORPH_ELLIPSE,
                "Cross": cv2.MORPH_CROSS,
            }
            radius = int(values["radius"])
            kernel = cv2.getStructuringElement(
                shapes[str(values["shape"])], (radius * 2 + 1, radius * 2 + 1),
            )
            result = cv2.morphologyEx(
                source, operations[str(values["operation"])], kernel,
                iterations=int(values["iterations"]), borderType=cv2.BORDER_REFLECT,
            )
        elif name == "Gabor":
            kernel_size = int(values["kernel_size"])
            kernel = cv2.getGaborKernel(
                (kernel_size, kernel_size), float(values["sigma"]),
                float(values["theta"]) * pi / 180.0, float(values["lambda"]),
                float(values["gamma"]), float(values["psi"]) * pi / 180.0,
                ktype=cv2.CV_32F,
            )
            kernel /= max(float(np.sum(np.abs(kernel))), np.finfo(np.float32).eps)
            response = cv2.filter2D(source, cv2.CV_32F, kernel, borderType=cv2.BORDER_REFLECT)
            result = cv2.convertScaleAbs(response)
        elif name == "Scharr":
            x = cv2.Scharr(
                gray(), cv2.CV_32F, 1, 0, scale=float(values["scale"]),
                delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
            )
            y = cv2.Scharr(
                gray(), cv2.CV_32F, 0, 1, scale=float(values["scale"]),
                delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
            )
            direction = values["direction"]
            response = x if direction == "X" else y if direction == "Y" else cv2.magnitude(x, y)
            result = self._threshold_gradient(response, int(values["threshold"]))
        else:
            raise ValueError(f"Unsupported filter: {name}")
        return self._bgr(result)

    def apply_filter_to_cells(
        self, image, cells, grid_size, name,
        parameters: Mapping[str, FilterValue] | None = None,
    ):
        image = self._bgr(image)
        if not cells:
            return self.apply_filter(image, name, parameters)
        if grid_size < 1:
            raise ValueError("grid_size must be positive")
        height, width = image.shape[:2]
        filtered = self.apply_filter(image, name, parameters)
        grid = np.zeros((grid_size, grid_size), dtype=np.bool_)
        valid = [
            (int(row), int(column))
            for row, column in cells
            if 0 <= int(row) < grid_size and 0 <= int(column) < grid_size
        ]
        if valid:
            rows, columns = np.asarray(valid, dtype=np.intp).T
            grid[rows, columns] = True
        y_bounds = np.rint(np.arange(grid_size + 1) * height / grid_size).astype(np.intp)
        x_bounds = np.rint(np.arange(grid_size + 1) * width / grid_size).astype(np.intp)
        selected = np.repeat(grid, np.diff(y_bounds), axis=0)
        selected = np.repeat(selected, np.diff(x_bounds), axis=1)
        result = image.copy()
        result[selected] = filtered[selected]
        return result

    def apply_filter_to_mask(
        self, image: np.ndarray, mask: PackedMask, name: str,
        parameters: Mapping[str, FilterValue] | None = None,
    ) -> np.ndarray:
        image = self._bgr(image)
        selected = mask.to_array().astype(np.uint8)
        height, width = image.shape[:2]
        if selected.shape != (height, width):
            interpolation = cv2.INTER_AREA if (
                height < selected.shape[0] or width < selected.shape[1]
            ) else cv2.INTER_NEAREST
            selected = cv2.resize(selected, (width, height), interpolation=interpolation)
            selected = selected > 0
        else:
            selected = selected.astype(bool)
        if not selected.any():
            return image.copy()
        filtered = self.apply_filter(image, name, parameters)
        result = image.copy()
        result[selected] = filtered[selected]
        return result

    def apply_tone(self, image, red, green, blue, brightness, contrast):
        source = self._bgr(image)
        tables = []
        for multiplier in (blue, green, red):
            values = np.arange(256, dtype=np.float32) * float(multiplier) * float(contrast)
            tables.append(np.clip(values + float(brightness), 0, 255).astype(np.uint8))
        channels = cv2.split(source)
        return cv2.merge(tuple(cv2.LUT(channel, table) for channel, table in zip(channels, tables)))

    def apply_kernel(self, image, kernel, intensity, red, green, blue, brightness, contrast):
        source = self._bgr(image)
        matrix = np.asarray(kernel, dtype=np.float32)
        if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1] or matrix.shape[0] % 2 == 0:
            raise ValueError("kernel must be a square odd-sized matrix")
        if not np.isfinite(matrix).all() or not all(np.isfinite(value) for value in (
            intensity, red, green, blue, brightness, contrast,
        )):
            raise ValueError("kernel and adjustment values must be finite")
        filtered = cv2.filter2D(source, -1, matrix, borderType=cv2.BORDER_REFLECT)
        mixed = cv2.addWeighted(source, 1.0 - intensity, filtered, intensity, 0)
        return self.apply_tone(mixed, red, green, blue, brightness, contrast)
