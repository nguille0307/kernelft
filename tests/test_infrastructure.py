from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from kernelft.application.document import ImageDocument
from kernelft.application.gallery_service import GalleryService
from kernelft.domain.models import (
    AppSettings, AppearanceSettings, GalleryItem, GalleryQuery, ImageFormat, SaveGalleryRequest,
)
from kernelft.domain.operations import FilterOperation
from kernelft.infrastructure.gallery_repository import SqlAlchemyGalleryRepository
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.paths import AppPaths
from kernelft.infrastructure.settings import JsonSettingsRepository


def make_service(root: Path):
    repository = SqlAlchemyGalleryRepository(root / "database/gallery.sqlite3")
    settings = JsonSettingsRepository(root / "config/settings.json")
    return GalleryService(repository, settings, root / "gallery"), repository


def test_paths_and_settings_use_user_directories(tmp_path, monkeypatch):
    monkeypatch.setattr("kernelft.infrastructure.paths.user_data_dir", lambda *_args, **_kwargs: str(tmp_path / "user-data"))
    monkeypatch.setattr("kernelft.infrastructure.paths.user_cache_dir", lambda *_args, **_kwargs: str(tmp_path / "user-cache"))
    paths = AppPaths.create()
    assert paths.data_root == tmp_path / "user-data"
    assert paths.cache_dir == tmp_path / "user-cache"
    assert paths.gallery_dir.is_dir()
    assert paths.database_dir.is_dir()
    assert paths.config_dir.is_dir()
    assert paths.cache_dir.is_dir()
    repository = JsonSettingsRepository(paths.config_dir / "settings.json")
    repository.save(AppSettings(
        appearance=AppearanceSettings(theme="terminal_dark"),
        legacy_import_complete=True,
    ))
    assert repository.load().theme == "terminal_dark"
    assert repository.load().legacy_import_complete


def test_gallery_combines_format_date_and_sort_filters(tmp_path):
    service, _repository = make_service(tmp_path)
    base = datetime.now().astimezone() - timedelta(days=3)
    image = np.full((8, 9, 3), 90, dtype=np.uint8)
    service.save(image, SaveGalleryRequest("alpha", ImageFormat.PNG, base))
    service.save(image + 1, SaveGalleryRequest("beta", ImageFormat.JPEG, base + timedelta(days=1)))
    service.save(image + 2, SaveGalleryRequest("gamma", ImageFormat.WEBP, base + timedelta(days=2)))
    page = service.page(GalleryQuery(
        formats=(ImageFormat.JPEG, ImageFormat.WEBP),
        date_from=base + timedelta(hours=12), newest_first=False,
    ))
    assert [item.display_name for item in page.items] == ["beta", "gamma"]


@pytest.mark.parametrize("count, expected_pages", [(0, 1), (1, 1), (20, 1), (21, 2), (40, 2), (41, 3)])
def test_exact_page_boundaries(tmp_path, count, expected_pages):
    service, repository = make_service(tmp_path / str(count))
    now = datetime.now().astimezone()
    for index in range(count):
        repository.add(GalleryItem(
            id=f"{index:036d}", display_name=f"item-{index}",
            file_path=tmp_path / str(count) / f"{index}.png", image_format=ImageFormat.PNG,
            display_date=now + timedelta(seconds=index), created_at=now, updated_at=now,
            width=1, height=1, checksum=f"{index:064x}",
        ))
    page = service.page(GalleryQuery(page=999))
    assert page.total_pages == expected_pages
    assert page.page == expected_pages


def test_format_failure_keeps_original_file_and_metadata(tmp_path, monkeypatch):
    service, repository = make_service(tmp_path)
    image = np.full((8, 9, 3), 90, dtype=np.uint8)
    item = service.save(image, SaveGalleryRequest("safe", ImageFormat.PNG, datetime.now().astimezone()))
    monkeypatch.setattr(service, "_encode", lambda *_args: (_ for _ in ()).throw(OSError("encode failed")))
    with pytest.raises(OSError, match="encode failed"):
        service.convert_format(item.id, ImageFormat.WEBP)
    assert item.file_path.exists()
    persisted = repository.get(item.id)
    assert persisted.image_format is ImageFormat.PNG
    assert persisted.file_path == item.file_path


def test_second_filter_uses_first_filter_result():
    processor = OpenCVImageProcessor()
    source = np.random.default_rng(8).integers(0, 256, (32, 32, 3), dtype=np.uint8)
    document = ImageDocument(source, processor)
    document.commit(FilterOperation("Blur"))
    first = document.current.copy()
    document.commit(FilterOperation("Sharpen"))
    expected = processor.apply_filter(first, "Sharpen")
    np.testing.assert_array_equal(document.current, expected)
