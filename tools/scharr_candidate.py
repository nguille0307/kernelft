"""Rejected Scharr8 integration candidate, retained only for experiments."""
import cv2

from kernelft.domain.filters import normalize_filter_parameters
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


class CandidateScharrProcessor(OpenCVImageProcessor):
    def apply_filter(self, image, name, parameters=None):
        if name != "Scharr":
            return super().apply_filter(image, name, parameters)
        source = self._bgr(image)
        values = normalize_filter_parameters(name, parameters)
        mono = self._gray(source)
        direction = values["direction"]
        if direction in {"X", "Magnitude"}:
            x = cv2.Scharr(
                mono, cv2.CV_32F, 1, 0, scale=float(values["scale"]),
                delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
            )
        if direction in {"Y", "Magnitude"}:
            y = cv2.Scharr(
                mono, cv2.CV_32F, 0, 1, scale=float(values["scale"]),
                delta=float(values["delta"]), borderType=cv2.BORDER_REFLECT,
            )
        response = x if direction == "X" else y if direction == "Y" else cv2.magnitude(x, y)
        return self._threshold_gradient(response, int(values["threshold"]))
