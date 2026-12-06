"""KernelFT desktop image editor."""

import os as _os

# Must be set before OpenCV is first imported: the decoder reads it once at load time.
# Mirrors kernelft.infrastructure.files.MAX_IMAGE_PIXELS (decompression-bomb guard).
_os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", "120000000")

__version__ = "1.6.0"
