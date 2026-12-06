"""Frozen pre-optimization Scharr for independent tests/benchmarks, not app code."""
import cv2

from kernelft.domain.filters import normalize_filter_parameters
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


class LegacyScharrProcessor(OpenCVImageProcessor):
    def apply_filter(self, image, name, parameters=None):
        if name != "Scharr":
            return super().apply_filter(image, name, parameters)
        source = self._bgr(image).copy()
        values = normalize_filter_parameters(name, parameters)
        x = cv2.Scharr(
            self._gray(source), cv2.CV_32F, 1, 0, scale=float(values["scale"]),
            delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
        )
        y = cv2.Scharr(
            self._gray(source), cv2.CV_32F, 0, 1, scale=float(values["scale"]),
            delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
        )
        direction = values["direction"]
        response = x if direction == "X" else y if direction == "Y" else cv2.magnitude(x, y)
        result = cv2.convertScaleAbs(response)
        if values["threshold"]:
            _, result = cv2.threshold(result, int(values["threshold"]), 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
