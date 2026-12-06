import os
from pathlib import Path
from threading import Event, Lock, Timer
from types import SimpleNamespace
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6.QtTest import QSignalSpy

from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController, QtImageLoadCoordinator, QtGalleryCoordinator


def until(app, predicate):
    deadline = time.perf_counter() + 3
    while not predicate() and time.perf_counter() < deadline:
        app.processEvents()
        time.sleep(.001)
    assert predicate()


class Reader:
    def __init__(self, fail=False):
        self.calls = []
        self.release = Event()
        self.lock = Lock()
        self.fail = fail

    def read(self, path):
        with self.lock:
            self.calls.append(path.stem)
        if path.stem in {"0", "1"}:
            if not self.release.wait(3):
                raise TimeoutError("test worker not released")
            if self.fail:
                raise ValueError("obsolete failure")
        return np.full((7, 9, 3), int(path.stem), np.uint8)


@pytest.mark.parametrize("fail", [False, True])
def test_load_burst_keeps_two_active_and_only_latest_pending(fail):
    app = create_application(["bounded-loads"])
    reader = Reader(fail)
    controller = QtDocumentController(reader)
    coordinator = QtImageLoadCoordinator(controller)
    loaded, errors = QSignalSpy(coordinator.document_loaded), QSignalSpy(coordinator.load_failed)
    try:
        coordinator.load(Path("0.png"))
        until(app, lambda: len(reader.calls) == 1)
        coordinator.load(Path("1.png"))
        until(app, lambda: len(reader.calls) == 2)
        for i in range(2, 102):
            coordinator.load(Path(f"{i}.png"))
        assert len(coordinator._tasks) == 3
        reader.release.set()
        until(app, lambda: loaded.count() == 1)
        assert coordinator.wait_for_done(3000)
        app.processEvents()
        assert reader.calls == ["0", "1", "101"]
        assert controller.document.source_path == Path("101.png")
        assert np.all(controller.document.current == 101)
        assert errors.count() == 0
        assert coordinator._tasks == {}
    finally:
        reader.release.set()
        coordinator.close()
        coordinator.wait_for_done(3000)
        app.processEvents()


def test_load_close_drops_pending_and_ignores_finished_signals():
    app = create_application(["bounded-load-close"])
    reader = Reader()
    coordinator = QtImageLoadCoordinator(QtDocumentController(reader))
    ready = QSignalSpy(coordinator.document_loaded)
    try:
        for i in range(2):
            coordinator.load(Path(f"{i}.png"))
            until(app, lambda: len(reader.calls) == i + 1)
        coordinator.load(Path("99.png"))
        reader.release.set()
        # Completion wrappers may still be registered when closing.
        coordinator.close()
        assert coordinator.wait_for_done(3000)
        app.processEvents()
        assert ready.count() == 0
        assert coordinator._tasks == {}
        with pytest.raises(RuntimeError, match="closed"):
            coordinator.load(Path("100.png"))
    finally:
        reader.release.set()
        coordinator.close()


def test_latest_load_can_finish_while_previous_decode_is_still_blocked():
    app = create_application(["load-concurrency-preserved"])
    reader = Reader()
    coordinator = QtImageLoadCoordinator(QtDocumentController(reader))
    ready = QSignalSpy(coordinator.document_loaded)
    try:
        coordinator.load(Path("0.png"))
        until(app, lambda: reader.calls == ["0"])
        coordinator.load(Path("2.png"))
        until(app, lambda: ready.count() == 1)
        assert not reader.release.is_set()
        assert coordinator.controller.document.source_path == Path("2.png")
    finally:
        reader.release.set()
        coordinator.close()
        coordinator.wait_for_done(3000)
        app.processEvents()


class Service:
    def __init__(self, reader):
        self.reader = reader
        self.pages = []
        self.writes = []

    def page(self, query):
        self.pages.append(query)
        self.reader.read(Path(f"{query}.png"))
        return query

    def update_name(self, item_id, name):
        self.writes.append((item_id, name))
        return SimpleNamespace(id=item_id, display_name=name)


@pytest.mark.parametrize("fail_first", [False, True])
def test_gallery_orders_same_item_writes_without_blocking_other_items(fail_first):
    app = create_application(["ordered-gallery-writes"])
    entered, release, independent = Event(), Event(), Event()
    calls = []

    class OrderedService:
        def update_name(self, item_id, name):
            calls.append((item_id, name))
            if name == "first":
                entered.set()
                assert release.wait(3)
                if fail_first:
                    raise ValueError("first rejected")
            if item_id == "b":
                independent.set()
            return name

        def update_date(self, item_id, value):
            calls.append((item_id, value))
            return value

        def convert_format(self, item_id, target):
            calls.append((item_id, target))
            return target

    coordinator = QtGalleryCoordinator(OrderedService(), Reader())
    saved = QSignalSpy(coordinator.metadata_saved)
    errors = QSignalSpy(coordinator.metadata_failed)
    try:
        coordinator.update_name("a", "first")
        assert entered.wait(3)
        coordinator.update_date("a", "date")
        coordinator.convert_format("a", "format")
        coordinator.update_name("a", "last")
        coordinator.update_name("b", "independent")
        assert independent.wait(3)
        assert calls == [("a", "first"), ("b", "independent")]
        release.set()
        # Progress must not depend on GUI completion callbacks.
        assert coordinator.pool.waitForDone(3000)
        app.processEvents()
        assert [value for item, value in calls if item == "a"] == ["first", "date", "format", "last"]
        assert saved.count() == 5 - int(fail_first)
        assert errors.count() == int(fail_first)
        assert not coordinator._metadata_queues
        assert not coordinator._tasks
        coordinator.update_name("a", "new batch")
        assert coordinator.pool.waitForDone(3000)
        app.processEvents()
        assert calls[-1] == ("a", "new batch")
    finally:
        release.set()
        coordinator.close()
        app.processEvents()


def test_gallery_close_drains_same_item_queue_without_gui_callbacks():
    app = create_application(["ordered-gallery-close"])
    entered, release = Event(), Event()
    calls = []

    class ClosingService:
        def update_name(self, item_id, name):
            if name == "first":
                entered.set()
                assert release.wait(3)
            calls.append(name)
            return name

    coordinator = QtGalleryCoordinator(ClosingService(), Reader())
    saved = QSignalSpy(coordinator.metadata_saved)
    try:
        coordinator.update_name("a", "first")
        assert entered.wait(3)
        coordinator.update_name("a", "second")
        coordinator.update_name("a", "last")
        timer = Timer(.05, release.set)
        timer.start()
        coordinator.close()
        timer.join()
        assert coordinator.pool.waitForDone(3000)
        assert calls == ["first", "second", "last"]
        app.processEvents()
        assert saved.count() == 0
        assert not coordinator._metadata_queues
        assert not coordinator._tasks
        with pytest.raises(RuntimeError, match="closed"):
            coordinator.update_name("a", "too late")
    finally:
        release.set()
        coordinator.close()
        app.processEvents()


def test_gallery_coalesces_each_read_stream_without_discarding_writes():
    app = create_application(["bounded-gallery"])
    reader = Reader()
    service = Service(reader)
    coordinator = QtGalleryCoordinator(service, reader)
    pages = QSignalSpy(coordinator.page_loaded)
    previews = QSignalSpy(coordinator.preview_loaded)
    writes = QSignalSpy(coordinator.metadata_saved)
    try:
        coordinator.load_page(0)
        until(app, lambda: len(reader.calls) == 1)
        coordinator.load_preview(SimpleNamespace(id="1", file_path=Path("1.png")))
        until(app, lambda: len(reader.calls) == 2)
        for i in range(2, 52):
            coordinator.load_page(i)
            coordinator.load_preview(SimpleNamespace(id=str(i), file_path=Path(f"{i}.png")))
        assert len(coordinator._tasks) == 4
        coordinator.update_name("a", "first")
        coordinator.update_name("b", "second")
        reader.release.set()
        until(app, lambda: pages.count() == previews.count() == 1 and writes.count() == 2)
        assert coordinator.pool.waitForDone(3000)
        app.processEvents()
        assert service.pages == [0, 51]
        assert sorted(reader.calls) == ["0", "1", "51", "51"]
        assert pages.at(0)[0] == 51 and previews.at(0)[0] == "51"
        assert sorted(service.writes) == [("a", "first"), ("b", "second")]
        assert coordinator._tasks == set()
    finally:
        reader.release.set()
        coordinator.close()
        app.processEvents()


def test_gallery_close_keeps_accepted_writes_and_suppresses_late_ui_results():
    app = create_application(["gallery-close-writes"])
    reader = Reader()
    service = Service(reader)
    coordinator = QtGalleryCoordinator(service, reader)
    ready = QSignalSpy(coordinator.preview_loaded)
    saved = QSignalSpy(coordinator.metadata_saved)
    try:
        for i in range(2):
            coordinator.load_preview(SimpleNamespace(id=str(i), file_path=Path(f"{i}.png")))
            until(app, lambda: len(reader.calls) == i + 1)
        coordinator.load_preview(SimpleNamespace(id="99", file_path=Path("99.png")))
        coordinator.update_name("a", "save")
        release = Timer(.05, reader.release.set)
        release.start()
        coordinator.close()
        release.join()
        assert coordinator.pool.waitForDone(3000)
        app.processEvents()
        assert reader.calls == ["0", "1"]
        assert service.writes == [("a", "save")]
        assert ready.count() == saved.count() == 0
        assert coordinator._tasks == set()
    finally:
        reader.release.set()
        coordinator.close()
