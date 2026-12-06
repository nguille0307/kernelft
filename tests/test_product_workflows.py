import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from dataclasses import replace
from datetime import datetime
from pathlib import Path
import time

import cv2
import numpy as np
import pytest
from PySide6.QtWidgets import QFileDialog

from kernelft.application.gallery_service import GalleryService
from kernelft.application.image_export import ExportRequest, ImageExportService
from kernelft.application.settings_service import SettingsService
from kernelft.domain.models import GalleryQuery, ImageFormat, SaveGalleryRequest
from kernelft.infrastructure.gallery_repository import SqlAlchemyGalleryRepository
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.settings import JsonSettingsRepository
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow


def gallery_at(path):
    return GalleryService(SqlAlchemyGalleryRepository(path / "db.sqlite3"),
                          JsonSettingsRepository(path / "settings.json"), path / "gallery")


def save(service, value):
    return service.save(np.full((11, 17, 3), value, np.uint8),
                        SaveGalleryRequest(f"Image {value}", ImageFormat.PNG, datetime.now().astimezone()))


def wait(app, predicate):
    deadline = time.perf_counter() + 10
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.005)
    app.processEvents()
    assert predicate()


@pytest.mark.parametrize("fmt", list(ImageFormat))
def test_export_formats_unicode_and_no_source_mutation(tmp_path, fmt):
    image = np.random.default_rng(1).integers(0, 256, (41, 53, 3), np.uint8)
    original = image.copy()
    path = tmp_path / ("edición" + fmt.extension)
    service = ImageExportService()
    service.save(image, ExportRequest(path, fmt))
    decoded = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    assert decoded.shape == image.shape
    if fmt == ImageFormat.PNG:
        np.testing.assert_array_equal(decoded, image)
    np.testing.assert_array_equal(image, original)
    contents = path.read_bytes()
    with pytest.raises(FileExistsError):
        service.save(image, ExportRequest(path, fmt))
    assert path.read_bytes() == contents
    with pytest.raises(ValueError):
        service.save(path, ExportRequest(path, fmt, True))
    assert not list(tmp_path.glob(".kernelft-export-*"))
    copy_path = tmp_path / ("copy" + fmt.extension)
    service.save(path, ExportRequest(copy_path, fmt))
    assert copy_path.read_bytes() == contents


def test_permanent_delete_requires_trash_and_keeps_external_sources(tmp_path):
    service = gallery_at(tmp_path)
    item = save(service, 60)
    with pytest.raises(ValueError):
        service.delete_permanently(item.id)
    assert item.file_path.exists()
    service.set_trashed(item.id, True)
    external = tmp_path / "outside.png"
    external.write_bytes(item.file_path.read_bytes())
    original_get = service.repository.get
    service.repository.get = lambda _: replace(item, file_path=external)
    with pytest.raises(ValueError):
        service.delete_permanently(item.id)
    assert external.exists()
    service.repository.get = original_get
    service.delete_permanently(item.id)
    assert not item.file_path.exists()
    assert service.repository.get(item.id) is None
    assert not service.repository.is_trashed(item.id)


def test_format_conversion_rejects_external_and_other_gallery_files(tmp_path):
    service = gallery_at(tmp_path)
    item = save(service, 60)
    other = save(service, 80)
    external = tmp_path / "outside.png"
    external.write_bytes(item.file_path.read_bytes())
    original_get = service.repository.get
    try:
        for unsafe_path in (external, other.file_path):
            service.repository.get = lambda _item_id, path=unsafe_path: replace(item, file_path=path)
            with pytest.raises(ValueError, match="managed gallery"):
                service.convert_format(item.id, ImageFormat.JPEG)
            assert unsafe_path.exists()
            assert not (service.gallery_dir / f"{item.id}.jpg").exists()
    finally:
        service.repository.get = original_get


def test_delete_file_failure_keeps_record_and_db_failure_is_retryable(tmp_path, monkeypatch):
    service = gallery_at(tmp_path)
    item = save(service, 80)
    service.set_trashed(item.id, True)
    original_unlink = Path.unlink
    def fail_file(path, *args, **kwargs):
        if path == item.file_path:
            raise PermissionError("locked")
        return original_unlink(path, *args, **kwargs)
    with monkeypatch.context() as context:
        context.setattr(Path, "unlink", fail_file)
        with pytest.raises(PermissionError):
            service.delete_permanently(item.id)
    assert item.file_path.exists() and service.repository.is_trashed(item.id)
    with monkeypatch.context() as context:
        context.setattr(service.repository, "delete_trashed", lambda _: (_ for _ in ()).throw(OSError("db error")))
        with pytest.raises(OSError):
            service.delete_permanently(item.id)
    assert service.repository.is_trashed(item.id)
    service.delete_permanently(item.id)
    assert service.repository.get(item.id) is None


def test_recent_theme_queue_persistence_dedup_and_write_failure(tmp_path, monkeypatch):
    repo = JsonSettingsRepository(tmp_path / "settings.json")
    service = SettingsService(repo)
    for key in ("nord", "dracula", "gruvbox", "nord"):
        service.apply_category("appearance", replace(service.current.appearance, theme=key))
    assert service.current.appearance.recent_themes == ("dracula", "gruvbox", "nord")
    assert repo.load().appearance == service.current.appearance
    before = service.current
    monkeypatch.setattr(repo, "save", lambda _: (_ for _ in ()).throw(OSError("disk full")))
    with pytest.raises(OSError):
        service.apply_category("appearance", replace(before.appearance, theme="blue_amber"))
    assert service.current == before


def test_recent_theme_preview_cancel_and_quick_choice_preserve_document(tmp_path):
    app = create_application(["recent-themes-test"])
    settings = SettingsService(JsonSettingsRepository(tmp_path / "settings.json"))
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.full((20, 30, 3), 61, np.uint8)
    doc = controller.accept_loaded(Path("source.png"), source)
    window = MainWindow(controller, settings_service=settings)
    window._present_document(Path("source.png"), doc)
    try:
        window._show_page("settings")
        view = window.settings_view
        view.appearance_theme.setCurrentIndex(view.appearance_theme.findData("dracula"))
        assert settings.current.appearance.recent_themes == ()
        view.discard_draft()
        assert settings.current.appearance.theme == "blue_amber"
        for key in ("nord", "gruvbox", "dracula"):
            view.appearance_theme.setCurrentIndex(view.appearance_theme.findData(key))
            assert view.apply_draft()
        assert not view.has_pending_changes
        window._show_page("editor")
        window.recent_theme_buttons[2].click()
        assert settings.current.appearance.theme == "nord"
        assert settings.current.appearance.recent_themes == ("gruvbox", "dracula", "nord")
        np.testing.assert_array_equal(doc.current, source)
        assert doc.cursor == 0
    finally:
        window.close()


def test_gallery_checkbox_pages_restore_delete_and_cancel(tmp_path, monkeypatch):
    app = create_application(["gallery-batch-test"])
    service = gallery_at(tmp_path)
    items = [save(service, value) for value in range(23)]
    window = MainWindow(QtDocumentController(OpenCVImageProcessor()), service)
    view = window.gallery_view
    try:
        window._show_page("gallery")
        wait(app, lambda: view.table.rowCount() == 20)
        view.select_page_button.click()
        assert len(view.checked_items) == 20
        view._next_page()
        wait(app, lambda: view.table.rowCount() == 3)
        view.select_page_button.click()
        assert len(view.checked_items) == 23
        monkeypatch.setattr(view, "_confirm_batch", lambda *args: False)
        view.batch_trash_button.click()
        assert service.page(GalleryQuery()).total_items == 23
        monkeypatch.setattr(view, "_confirm_batch", lambda *args: True)
        view.batch_trash_button.click()
        wait(app, lambda: not view._trash_pending and view.table.rowCount() == 0)
        assert all(item.file_path.exists() for item in items)
        view.trash_toggle.click()
        wait(app, lambda: view.table.rowCount() == 20)
        assert not view.checked_items
        view.select_page_button.click()
        view.batch_trash_button.click()
        wait(app, lambda: not view._trash_pending and view.table.rowCount() == 3)
        assert service.page(GalleryQuery()).total_items == 20
        view.select_page_button.click()
        deleted = set(view.checked_items)
        view.batch_delete_button.click()
        wait(app, lambda: not view._trash_pending and view.table.rowCount() == 0)
        for item in items:
            assert item.file_path.exists() == (item.id not in deleted)
    finally:
        window.close()


def test_editor_and_gallery_export_full_resolution_snapshot(tmp_path, monkeypatch):
    app = create_application(["export-ui-test"])
    service = gallery_at(tmp_path)
    original = np.full((1101, 1251, 3), 83, np.uint8)
    item = service.save(original, SaveGalleryRequest("Large", ImageFormat.PNG, datetime.now().astimezone()))
    controller = QtDocumentController(OpenCVImageProcessor())
    doc = controller.accept_loaded(Path("source.png"), original)
    window = MainWindow(controller, service)
    window._present_document(Path("source.png"), doc)
    destination = tmp_path / "editor.png"
    monkeypatch.setattr(QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(destination), "PNG (*.png)"))
    try:
        shown = original.copy()
        shown[:, :, 1] = 127
        window._displayed_image = shown
        window.editor_preview.export_button.click()
        wait(app, lambda: not window.export_coordinator.busy)
        np.testing.assert_array_equal(cv2.imread(str(destination)), shown)
        np.testing.assert_array_equal(doc.current, original)
        window._show_page("gallery")
        wait(app, lambda: window.gallery_view.selected_id == item.id)
        destination = tmp_path / "gallery.png"
        window.export_action.trigger()
        wait(app, lambda: not window.export_coordinator.busy)
        np.testing.assert_array_equal(cv2.imread(str(destination)), original)
        assert window.export_action.shortcut().toString() == "Alt+E"
    finally:
        window.close()
