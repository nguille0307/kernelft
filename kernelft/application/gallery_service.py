from __future__ import annotations

import os
import shutil
import uuid
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import cv2

from kernelft.domain.models import (
    GalleryItem, GalleryPage, GalleryQuery, ImageFormat, SaveGalleryRequest,
)
from kernelft.domain.protocols import GalleryRepository, ImageArray, SettingsRepository
from kernelft.infrastructure.files import atomic_write_bytes, read_image, sha256_file


class GalleryService:
    def __init__(
        self, repository: GalleryRepository, settings: SettingsRepository,
        gallery_dir: Path, legacy_dir: Path | None = None,
    ) -> None:
        self.repository = repository
        self.settings_repository = settings
        self.gallery_dir = gallery_dir
        self.legacy_dir = legacy_dir
        self.gallery_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _checksum(path: Path) -> str:
        return sha256_file(path)

    @staticmethod
    def _validate_name(name: str) -> str:
        value = " ".join(name.strip().split())
        if not value:
            raise ValueError("Name cannot be empty")
        if len(value) > 200:
            raise ValueError("Name cannot exceed 200 characters")
        return value

    @staticmethod
    def _encode(image: ImageArray, image_format: ImageFormat) -> bytes:
        params: list[int] = []
        if image_format is ImageFormat.JPEG:
            params = [cv2.IMWRITE_JPEG_QUALITY, 95]
        elif image_format is ImageFormat.WEBP:
            params = [cv2.IMWRITE_WEBP_QUALITY, 95]
        ok, encoded = cv2.imencode(image_format.extension, image, params)
        if not ok:
            raise OSError(f"Could not encode {image_format.value}")
        return encoded.tobytes()

    def _atomic_image_write(self, path: Path, content: bytes) -> None:
        atomic_write_bytes(path, content, prefix="gallery-")

    def save(self, image: ImageArray, request: SaveGalleryRequest) -> GalleryItem:
        name = self._validate_name(request.display_name)
        identifier = str(uuid.uuid4())
        path = self.gallery_dir / f"{identifier}{request.image_format.extension}"
        self._atomic_image_write(path, self._encode(image, request.image_format))
        now = datetime.now().astimezone()
        item = GalleryItem(
            id=identifier, display_name=name, file_path=path,
            image_format=request.image_format, display_date=request.display_date,
            created_at=now, updated_at=now, width=int(image.shape[1]),
            height=int(image.shape[0]), checksum=self._checksum(path),
        )
        try:
            return self.repository.add(item)
        except Exception:
            path.unlink(missing_ok=True)
            raise

    def page(self, query: GalleryQuery) -> GalleryPage:
        return self.repository.query(query)

    def update_name(self, item_id: str, name: str) -> GalleryItem:
        return self.repository.update_metadata(item_id, display_name=self._validate_name(name))

    def update_date(self, item_id: str, value: datetime) -> GalleryItem:
        return self.repository.update_metadata(item_id, display_date=value)

    def _managed_path(self, item: GalleryItem) -> Path:
        path = item.file_path
        if (
            path.is_symlink()
            or path.resolve().parent != self.gallery_dir.resolve()
            or path.name != f"{item.id}{item.image_format.extension}"
        ):
            raise ValueError("Refusing to access a file outside the managed gallery")
        return path

    def convert_format(self, item_id: str, target: ImageFormat) -> GalleryItem:
        if self.repository.is_trashed(item_id):
            raise ValueError("Restore the image before editing it")
        item = self.repository.get(item_id)
        if item is None:
            raise KeyError(item_id)
        original_path = self._managed_path(item)
        if item.image_format is target:
            return item
        image = read_image(original_path)
        if image is None:
            raise ValueError("The selected gallery image is unreadable")
        new_path = self.gallery_dir / f"{item.id}{target.extension}"
        self._atomic_image_write(new_path, self._encode(image, target))
        try:
            updated = self.repository.update_metadata(
                item.id, image_format=target, file_path=new_path,
                checksum=self._checksum(new_path),
            )
        except Exception:
            new_path.unlink(missing_ok=True)
            raise
        if original_path != new_path:
            original_path.unlink(missing_ok=True)
        return updated

    def set_trashed(self, item_id: str, trashed: bool) -> GalleryItem:
        return self.repository.set_trashed(item_id, trashed)

    def delete_permanently(self, item_id: str) -> None:
        if not self.repository.is_trashed(item_id):
            raise ValueError("Move the image to trash before deleting it permanently")
        item = self.repository.get(item_id)
        if item is None:
            raise KeyError(item_id)
        path = self._managed_path(item)
        # A file error leaves the record in trash. A DB error leaves a retryable
        # trash record; missing files are accepted when retrying the deletion.
        path.unlink(missing_ok=True)
        self.repository.delete_trashed(item_id)

    def import_legacy(self) -> tuple[int, int]:
        settings = self.settings_repository.load()
        if settings.legacy_import_complete or self.legacy_dir is None or not self.legacy_dir.exists():
            return 0, 0
        imported = skipped = 0
        failed = False
        candidates = sorted(
            path for path in self.legacy_dir.iterdir()
            if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
        )
        for source in candidates:
            destination = temporary = None
            try:
                source_checksum = self._checksum(source)
                if self.repository.find_by_checksum(source_checksum):
                    skipped += 1
                    continue
                image = read_image(source)
                if image is None:
                    skipped += 1
                    continue
                try:
                    image_format = ImageFormat.from_path(source)
                except ValueError:
                    image_format = ImageFormat.PNG
                identifier = str(uuid.uuid4())
                destination = self.gallery_dir / f"{identifier}{image_format.extension}"
                if source.suffix.lower() == image_format.extension or (
                    source.suffix.lower() == ".jpeg" and image_format is ImageFormat.JPEG
                ):
                    temporary = destination.with_suffix(destination.suffix + ".tmp")
                    shutil.copy2(source, temporary)
                    os.replace(temporary, destination)
                else:
                    self._atomic_image_write(destination, self._encode(image, image_format))
                stamp = datetime.fromtimestamp(source.stat().st_mtime).astimezone()
                now = datetime.now().astimezone()
                checksum = self._checksum(destination)
                if self.repository.find_by_checksum(checksum):
                    destination.unlink(missing_ok=True)
                    skipped += 1
                    continue
                self.repository.add(GalleryItem(
                    id=identifier, display_name=source.stem, file_path=destination,
                    image_format=image_format, display_date=stamp, created_at=now,
                    updated_at=now, width=int(image.shape[1]), height=int(image.shape[0]),
                    checksum=checksum,
                ))
                imported += 1
            except Exception:
                skipped += 1
                failed = True
                # A retry must not accumulate unregistered image copies.
                # The legacy source is always kept intact.
                for candidate in (temporary, destination):
                    if candidate is not None:
                        try:
                            candidate.unlink(missing_ok=True)
                        except OSError:
                            pass
        self.settings_repository.save(replace(settings, legacy_import_complete=not failed))
        return imported, skipped
