import os
from datetime import datetime, timedelta
from pathlib import Path
import threading
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import QPoint
from PySide6.QtTest import QSignalSpy

from kernelft.application.gallery_service import GalleryService
from kernelft.domain.models import ImageFormat, SaveGalleryRequest
from kernelft.infrastructure.gallery_repository import SqlAlchemyGalleryRepository
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.settings import JsonSettingsRepository
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.views import truncate_gallery_name


def _wait(application, predicate, timeout=2.0):
    deadline = time.perf_counter() + timeout
    while not predicate() and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return predicate()


def _service(tmp_path: Path) -> GalleryService:
    settings = JsonSettingsRepository(tmp_path / "config/settings.json")
    repository = SqlAlchemyGalleryRepository(tmp_path / "database/gallery.sqlite3")
    return GalleryService(repository, settings, tmp_path / "gallery")


def _gallery_window(tmp_path: Path):
    application = create_application(["qt-gallery-test"])
    service = _service(tmp_path)
    processor = OpenCVImageProcessor()
    controller = QtDocumentController(processor)
    window = MainWindow(controller, service)
    window.show()
    window._show_page("gallery")
    application.processEvents()
    return application, service, window


def test_gallery_close_flushes_pending_metadata_and_stops_timers(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    item = service.save(
        np.zeros((9, 11, 3), np.uint8),
        SaveGalleryRequest("editable", ImageFormat.PNG, datetime.now().astimezone()),
    )
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)
    gallery.name_edit.setText("saved on close")
    gallery._schedule_metadata("name")
    gallery._query_timer.start()
    window.close()
    assert not gallery._metadata_timer.isActive()
    assert not gallery._query_timer.isActive()
    assert _wait(application, lambda: service.repository.get(item.id).display_name == "saved on close")
    gallery.close()


def test_gallery_opens_original_in_neural_edge_without_running_inference(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    gallery = window.gallery_view
    assert not gallery.open_neural_button.isEnabled()
    original = np.full((1100, 1200, 3), 73, np.uint8)
    item = service.save(original, SaveGalleryRequest("neural source", ImageFormat.PNG, datetime.now().astimezone()))
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)
    assert _wait(application, lambda: gallery.preview.has_image)
    assert max(gallery.preview.source_size) <= 1024
    gallery.open_neural_button.click()
    assert window._current_page == "neural_edge"
    assert _wait(application, lambda: window.document_controller.document is not None)
    np.testing.assert_array_equal(window.document_controller.document.current, original)
    assert window.neural_edge_view.image_view.source_size == (1200, 1100)
    assert window.neural_edge_view._result is None
    assert "NEURAL" in window.status_context_label.text()
    assert not window.neural_edge_view.preview_button.isEnabled()
    window.close()


def test_gallery_opens_original_in_reconstruction_without_running_inference(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    gallery = window.gallery_view
    assert not gallery.open_reconstruction_button.isEnabled()
    original = np.full((640, 960, 3), 73, np.uint8)
    item = service.save(original, SaveGalleryRequest("reconstruction source", ImageFormat.PNG, datetime.now().astimezone()))
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)
    gallery.open_reconstruction_button.click()
    assert window._current_page == "reconstruction"
    assert _wait(application, lambda: window.document_controller.document is not None)
    np.testing.assert_array_equal(window.document_controller.document.current, original)
    np.testing.assert_array_equal(window.reconstruction_view._original, original)
    assert window.reconstruction_view._result is None
    assert not window.reconstruction_view.preview_button.isEnabled()
    window.close()


def test_gallery_latest_open_keeps_destination_and_reports_missing_file(tmp_path):
    from dataclasses import replace
    application, service, window = _gallery_window(tmp_path)
    first = service.save(np.zeros((8, 9, 3), np.uint8), SaveGalleryRequest("first", ImageFormat.PNG, datetime.now().astimezone()))
    second = service.save(np.full((10, 11, 3), 91, np.uint8), SaveGalleryRequest("second", ImageFormat.PNG, datetime.now().astimezone()))
    window._open_gallery_item_neural(first)
    window._open_gallery_item(second)
    assert _wait(application, lambda: window.document_controller.document is not None and window.document_controller.document.source_path == second.file_path)
    assert window._current_page == "editor"
    window._open_gallery_item_neural(replace(first, file_path=tmp_path / "missing.png"))
    assert _wait(application, lambda: "FileNotFoundError" in window.neural_edge_view.message.text() or "read" in window.neural_edge_view.message.text().lower())
    assert window._current_page == "neural_edge"
    assert window.document_controller.document.source_path == second.file_path
    window.close()


def test_gallery_trash_cancel_restore_and_persistence(tmp_path, monkeypatch):
    application, service, window = _gallery_window(tmp_path)
    item = service.save(np.full((9, 10, 3), 23, np.uint8), SaveGalleryRequest("keep me", ImageFormat.PNG, datetime.now().astimezone()))
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)
    assert gallery.trash_button.text() == "[ DELETE ]"
    assert gallery.trash_button.icon().isNull()
    original_bytes = item.file_path.read_bytes()
    monkeypatch.setattr(gallery, "_confirm_trash", lambda _: False)
    gallery.trash_button.click()
    assert not service.repository.is_trashed(item.id)
    monkeypatch.setattr(gallery, "_confirm_trash", lambda _: True)
    gallery.trash_button.click()
    assert _wait(application, lambda: gallery.table.rowCount() == 0)
    assert item.file_path.read_bytes() == original_bytes
    assert _service(tmp_path).repository.is_trashed(item.id)
    gallery.trash_toggle.click()
    assert _wait(application, lambda: gallery.selected_id == item.id)
    assert gallery.trash_button.text() == "[ RESTORE ]"
    assert not gallery.name_edit.isEnabled()
    gallery.trash_button.click()
    assert _wait(application, lambda: gallery.table.rowCount() == 0)
    gallery.trash_toggle.click()
    assert _wait(application, lambda: gallery.selected_id == item.id)
    assert gallery.name_edit.isEnabled()
    assert item.file_path.read_bytes() == original_bytes
    window.close()


def test_trash_preserves_missing_files_and_rejects_writes(tmp_path):
    import pytest
    from kernelft.domain.models import GalleryQuery
    service = _service(tmp_path)
    item = service.save(np.zeros((6, 7, 3), np.uint8), SaveGalleryRequest("missing", ImageFormat.PNG, datetime.now().astimezone()))
    item.file_path.unlink()
    service.set_trashed(item.id, True)
    assert service.page(GalleryQuery()).total_items == 0
    assert service.page(GalleryQuery(trashed=True)).total_items == 1
    with pytest.raises(ValueError, match="Restore"):
        service.update_name(item.id, "changed")
    with pytest.raises(ValueError, match="Restore"):
        service.convert_format(item.id, ImageFormat.JPEG)
    service.set_trashed(item.id, False)
    assert service.page(GalleryQuery()).items[0].display_name == "missing"
    assert not item.file_path.exists()


def test_trash_transaction_failure_and_ordered_close(tmp_path, monkeypatch):
    import pytest
    from sqlalchemy.orm import Session
    from kernelft.ui.qt.controllers import QtGalleryCoordinator
    app = create_application(["trash-close"])
    service = _service(tmp_path)
    item = service.save(np.ones((6, 7, 3), np.uint8), SaveGalleryRequest("original", ImageFormat.PNG, datetime.now().astimezone()))
    with monkeypatch.context() as context:
        def fail_commit(self):
            raise OSError("database unavailable")
        context.setattr(Session, "commit", fail_commit)
        with pytest.raises(OSError):
            service.set_trashed(item.id, True)
    assert not service.repository.is_trashed(item.id)
    assert item.file_path.exists()
    entered, release = threading.Event(), threading.Event()
    update = service.update_name
    def slow_update(item_id, name):
        entered.set()
        assert release.wait(3)
        return update(item_id, name)
    monkeypatch.setattr(service, "update_name", slow_update)
    coordinator = QtGalleryCoordinator(service, OpenCVImageProcessor())
    try:
        coordinator.update_name(item.id, "before trash")
        assert entered.wait(3)
        coordinator.set_trashed(item.id, True)
        timer = threading.Timer(.05, release.set)
        timer.start()
        coordinator.close()
        timer.join()
        assert coordinator.pool.waitForDone(3000)
        assert service.repository.is_trashed(item.id)
        assert service.repository.get(item.id).display_name == "before trash"
    finally:
        release.set()
        coordinator.close()
        app.processEvents()


def test_gallery_index_preview_pagination_and_open_in_editor(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    now = datetime.now().astimezone()
    first = service.save(
        np.zeros((20, 30, 3), np.uint8),
        SaveGalleryRequest("first", ImageFormat.PNG, now - timedelta(minutes=1)),
    )
    second = service.save(
        np.ones((12, 18, 3), np.uint8) * 100,
        SaveGalleryRequest("second", ImageFormat.PNG, now),
    )
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.table.rowCount() == 2)
    assert gallery.count_label.text() == "2 IMAGES"
    header = gallery.table.horizontalHeader()
    assert header.sectionSize(1) >= (
        header.fontMetrics().horizontalAdvance("FORMAT") + 20
    )
    assert gallery.selected_id == second.id
    assert _wait(application, lambda: gallery.preview.has_image)
    assert gallery.preview.source_size == (18, 12)
    window.resize(900, 600)
    application.processEvents()
    assert gallery.detail_scroll.verticalScrollBar().maximum() == 0
    assert gallery.open_button.isVisibleTo(gallery.detail_scroll.viewport())
    details_center = gallery.details.rect().center().x()
    assert abs(gallery.open_button.geometry().center().x() - details_center) <= 1
    assert abs(gallery.open_neural_button.geometry().center().x() - details_center) <= 1
    assert gallery.trash_button.geometry().right() == gallery.details.rect().right()
    assert gallery.trash_button.geometry().top() <= gallery.selected_name.geometry().top()

    first_row = next(row for row in range(gallery.table.rowCount()) if gallery.table.item(row, 0).data(0x0100) == first.id)
    gallery.table.selectRow(first_row)
    application.processEvents()
    assert gallery.selected_id == first.id
    opened = QSignalSpy(gallery.open_requested)
    gallery.open_button.click()
    assert opened.count() == 1
    assert opened.at(0)[0].id == first.id
    assert window._current_page == "editor"
    assert _wait(
        application,
        lambda: window.document_controller.document is not None
        and window.document_controller.document.source_path == first.file_path,
    )
    assert window.document_controller.document.current.shape == (20, 30, 3)
    window.close()


def test_gallery_metadata_and_format_actions_reuse_service(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    item = service.save(
        np.zeros((9, 11, 3), np.uint8),
        SaveGalleryRequest("editable", ImageFormat.PNG, datetime.now().astimezone()),
    )
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)
    gallery.name_edit.setText("renamed")
    gallery.name_edit.editingFinished.emit()
    assert _wait(
        application,
        lambda: service.repository.get(item.id).display_name == "renamed"
        and gallery._selected is not None
        and gallery._selected.display_name == "renamed",
    )

    changed_date = datetime.now().astimezone() - timedelta(days=2)
    gallery.date_edit.setText(changed_date.strftime("%Y-%m-%d %H:%M:%S"))
    gallery.date_edit.editingFinished.emit()
    assert _wait(
        application,
        lambda: service.repository.get(item.id).display_date.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
        == changed_date.strftime("%Y-%m-%d %H:%M:%S"),
    )

    target = gallery.item_format.findData(ImageFormat.WEBP.value)
    gallery.item_format.setCurrentIndex(target)
    assert _wait(application, lambda: service.repository.get(item.id).image_format is ImageFormat.WEBP)
    assert service.repository.get(item.id).file_path.suffix == ".webp"
    window.close()


def test_gallery_query_validation_and_name_display_contract(tmp_path):
    assert truncate_gallery_name("line\nbreak") == "line break"
    assert truncate_gallery_name("x" * 40) == ("x" * 27 + "...")
    application, _service_instance, window = _gallery_window(tmp_path)
    gallery = window.gallery_view
    gallery.date_from.setText("not-a-date")
    gallery.reload(force=True)
    assert "YYYY-MM-DD" in gallery.error_label.text()
    window.close()



def test_gallery_pagination_filters_dates_sort_and_selection_persist(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    gallery = window.gallery_view
    now = datetime.now().astimezone()
    items = []
    for index in range(23):
        image_format = ImageFormat.JPEG if index in {7, 22} else ImageFormat.PNG
        items.append(
            service.save(
                np.full((6, 8, 3), index, np.uint8),
                SaveGalleryRequest(
                    f"Picture {index:02}",
                    image_format,
                    now - timedelta(days=22 - index),
                ),
            )
        )

    gallery.reload(force=True)
    assert _wait(
        application,
        lambda: gallery.table.rowCount() == 20
        and gallery.count_label.text() == "23 IMAGES",
    )
    assert gallery.page_label.text() == "1–20 / 23"
    assert not gallery.prev_button.isEnabled()
    assert gallery.next_button.isEnabled()
    assert gallery.selected_id == items[22].id

    loaded = QSignalSpy(gallery.coordinator.page_loaded)
    gallery.next_button.click()
    assert _wait(application, lambda: loaded.count() > 0 and gallery.page_number == 2)
    assert gallery.table.rowCount() == 3
    assert gallery.page_label.text() == "21–23 / 23"

    page_two_selection = gallery.selected_id
    gallery.sort_selector.setCurrentIndex(
        gallery.sort_selector.findData(False)
    )
    assert _wait(
        application,
        lambda: gallery.page_number == 1
        and gallery.selected_id == page_two_selection,
    )

    gallery.format_selector.setCurrentIndex(
        gallery.format_selector.findData(ImageFormat.JPEG.value)
    )
    assert _wait(
        application,
        lambda: gallery.count_label.text() == "2 IMAGES"
        and gallery.table.rowCount() == 2,
    )

    gallery.search_edit.setText("Picture 22")
    assert _wait(
        application,
        lambda: gallery.table.rowCount() == 1
        and gallery.selected_id == items[22].id,
    )
    selected_id = gallery.selected_id
    loaded = QSignalSpy(gallery.coordinator.page_loaded)
    gallery.reload(force=True)
    assert _wait(application, lambda: loaded.count() > 0)
    assert gallery.selected_id == selected_id

    gallery.search_edit.clear()
    gallery.format_selector.setCurrentIndex(
        gallery.format_selector.findData("all")
    )
    target_date = (now - timedelta(days=15)).strftime("%Y-%m-%d")
    gallery.date_from.setText(target_date)
    gallery.date_to.setText(target_date)
    gallery.date_to.returnPressed.emit()
    assert _wait(
        application,
        lambda: gallery.count_label.text() == "1 IMAGE"
        and gallery.selected_id == items[7].id,
    )
    window.close()


def test_stale_metadata_completion_does_not_replace_newer_selection(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    now = datetime.now().astimezone()
    first = service.save(
        np.zeros((8, 10, 3), np.uint8),
        SaveGalleryRequest("first", ImageFormat.PNG, now - timedelta(minutes=1)),
    )
    second = service.save(
        np.ones((8, 10, 3), np.uint8),
        SaveGalleryRequest("second", ImageFormat.PNG, now),
    )
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == second.id)

    started = threading.Event()
    release = threading.Event()
    original_update = service.update_name

    def delayed_update(item_id, value):
        started.set()
        assert release.wait(2.0)
        return original_update(item_id, value)

    service.update_name = delayed_update
    gallery.coordinator.update_name(second.id, "second renamed")
    assert started.wait(1.0)
    gallery._select_item(first)
    release.set()

    assert _wait(
        application,
        lambda: service.repository.get(second.id).display_name == "second renamed"
        and not gallery.coordinator._tasks
        and not gallery._dirty,
    )
    assert gallery.selected_id == first.id
    assert gallery._selected.id == first.id
    window.close()


def test_failed_metadata_write_restores_selected_item_controls(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    item = service.save(
        np.zeros((8, 10, 3), np.uint8),
        SaveGalleryRequest(
            "stable metadata", ImageFormat.PNG, datetime.now().astimezone()
        ),
    )
    gallery = window.gallery_view
    gallery.reload(force=True)
    assert _wait(application, lambda: gallery.selected_id == item.id)

    def fail_conversion(_item_id, _target):
        raise OSError("conversion rejected")

    service.convert_format = fail_conversion
    gallery.item_format.setCurrentIndex(
        gallery.item_format.findData(ImageFormat.WEBP.value)
    )
    assert _wait(
        application,
        lambda: "conversion rejected" in gallery.metadata_status.text(),
    )
    assert gallery.item_format.currentData() == ImageFormat.PNG.value
    assert service.repository.get(item.id).image_format is ImageFormat.PNG
    window.close()


def test_gallery_detail_scroll_keeps_long_metadata_actions_reachable(tmp_path):
    application, service, window = _gallery_window(tmp_path)
    long_name = "N" * 200
    item = service.save(
        np.zeros((24, 32, 3), np.uint8),
        SaveGalleryRequest(
            long_name, ImageFormat.PNG, datetime.now().astimezone()
        ),
    )
    window.resize(900, 600)
    window.gallery_view.reload(force=True)
    assert _wait(application, lambda: window.gallery_view.selected_id == item.id)
    gallery = window.gallery_view
    gallery.metadata_status.setText("VALIDATION " * 20)
    application.processEvents()

    assert gallery.detail_scroll.widget() is gallery.details
    assert gallery.detail_scroll.horizontalScrollBar().maximum() == 0
    gallery.detail_scroll.ensureWidgetVisible(gallery.open_button)
    application.processEvents()
    viewport = gallery.detail_scroll.viewport()
    top = gallery.open_button.mapTo(viewport, QPoint(0, 0))
    bottom = gallery.open_button.mapTo(
        viewport,
        QPoint(gallery.open_button.width() - 1, gallery.open_button.height() - 1),
    )
    assert top.y() >= 0
    assert bottom.y() < viewport.height()
    window.close()
