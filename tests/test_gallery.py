from datetime import datetime, timedelta
from pathlib import Path

import cv2
import numpy as np

from kernelft.application.gallery_service import GalleryService
from kernelft.domain.models import GalleryQuery, ImageFormat, SaveGalleryRequest
from kernelft.infrastructure.gallery_repository import SqlAlchemyGalleryRepository
from kernelft.infrastructure.settings import JsonSettingsRepository


def service_for(tmp_path: Path, legacy: Path | None = None):
    repository = SqlAlchemyGalleryRepository(tmp_path / "db" / "gallery.sqlite3")
    settings = JsonSettingsRepository(tmp_path / "config" / "settings.json")
    return GalleryService(repository, settings, tmp_path / "gallery", legacy), repository


def image(value=80):
    return np.full((18, 24, 3), value, dtype=np.uint8)


def test_pagination_search_dates_and_metadata_persist(tmp_path):
    service, repository = service_for(tmp_path)
    start = datetime.now().astimezone() - timedelta(days=50)
    identifiers = []
    for index in range(41):
        item = service.save(image(index), SaveGalleryRequest(
            f"Picture {index:02}", ImageFormat.PNG, start + timedelta(days=index)
        ))
        identifiers.append(item.id)
    first = service.page(GalleryQuery(page=1))
    third = service.page(GalleryQuery(page=3))
    assert len(first.items) == 20
    assert len(third.items) == 1
    assert first.total_pages == 3
    found = service.page(GalleryQuery(text="Picture 07"))
    assert len(found.items) == 1
    updated = service.update_name(identifiers[0], "Nombre ñ")
    assert repository.get(updated.id).display_name == "Nombre ñ"


def test_format_conversion_is_persistent_and_removes_old_file(tmp_path):
    service, repository = service_for(tmp_path)
    item = service.save(image(), SaveGalleryRequest("Format", ImageFormat.PNG, datetime.now().astimezone()))
    old_path = item.file_path
    updated = service.convert_format(item.id, ImageFormat.WEBP)
    assert updated.file_path.exists()
    assert updated.file_path.suffix == ".webp"
    assert not old_path.exists()
    assert repository.get(item.id).image_format is ImageFormat.WEBP


def test_legacy_import_is_idempotent_and_skips_corrupt_files(tmp_path):
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    cv2.imwrite(str(legacy / "old image.jpg"), image(12))
    (legacy / "broken.png").write_bytes(b"not an image")
    service, _repository = service_for(tmp_path / "data", legacy)
    imported, skipped = service.import_legacy()
    assert imported == 1
    assert skipped == 1
    assert service.import_legacy() == (0, 0)
    assert service.page(GalleryQuery()).total_items == 1


def test_legacy_import_retries_after_temporary_read_failure(tmp_path, monkeypatch):
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    cv2.imwrite(str(legacy / "good.png"), image())
    cv2.imwrite(str(legacy / "pending.png"), image(90))
    service, _repository = service_for(tmp_path / "data", legacy)
    checksum = service._checksum

    def fail_once(path):
        if path.name == "pending.png":
            raise OSError("temporary read error")
        return checksum(path)

    monkeypatch.setattr(service, "_checksum", fail_once)
    assert service.import_legacy() == (1, 1)
    assert not service.settings_repository.load().legacy_import_complete

    monkeypatch.setattr(service, "_checksum", checksum)
    assert service.import_legacy() == (1, 1)
    assert service.settings_repository.load().legacy_import_complete
    assert service.page(GalleryQuery()).total_items == 2
