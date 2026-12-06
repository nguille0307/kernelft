"""Write a standalone image without changing the document or gallery."""
from dataclasses import dataclass
import os
from pathlib import Path
import tempfile

import cv2
import numpy as np

from kernelft.application.gallery_service import GalleryService
from kernelft.domain.models import ImageFormat


@dataclass(frozen=True)
class ExportRequest:
    path: Path
    image_format: ImageFormat
    overwrite: bool = False


def validate_export_destination(
    path: Path, *, source_path: Path | None = None,
    managed_gallery_dir: Path | None = None,
) -> None:
    """Protect source images and gallery files whose metadata is managed by SQL."""
    destination = path.resolve()
    if source_path is not None and destination == source_path.resolve():
        raise ValueError("Choose a different destination from the source image; the source image is preserved.")
    if managed_gallery_dir is not None and destination.is_relative_to(managed_gallery_dir.resolve()):
        raise ValueError("Choose an export folder outside the managed gallery")


class ImageExportService:
    def save(self, source, request: ExportRequest) -> Path:
        if ImageFormat.from_path(request.path) != request.image_format:
            raise ValueError("The filename extension must match the export format")
        encoded_source = None
        if isinstance(source, Path):
            validate_export_destination(request.path, source_path=source)
            encoded_source = source.read_bytes()
            image = cv2.imdecode(np.frombuffer(encoded_source, dtype=np.uint8), cv2.IMREAD_COLOR)
            if image is None:
                raise ValueError("The selected image cannot be read")
        else:
            image = source
        same_format = isinstance(source, Path) and ImageFormat.from_path(source) == request.image_format
        content = encoded_source if same_format else GalleryService._encode(image, request.image_format)
        descriptor, name = tempfile.mkstemp(prefix=".kernelft-export-", suffix=".tmp", dir=request.path.parent)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            if request.overwrite:
                os.replace(temporary, request.path)
            elif os.name == "nt":
                # Windows rename is exclusive and also works on FAT/exFAT targets.
                os.rename(temporary, request.path)
            else:
                # Exclusive link creation prevents a race from overwriting a new file.
                os.link(temporary, request.path)
            return request.path
        finally:
            temporary.unlink(missing_ok=True)
