"""Qt workers for Gallery queries, previews, and metadata operations."""

from __future__ import annotations

from datetime import datetime
from collections import deque
from threading import Lock
from typing import Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot

from kernelft.domain.models import GalleryItem, GalleryPage, GalleryQuery, ImageFormat
from kernelft.domain.protocols import ImageArray, ImageProcessor
from kernelft.infrastructure.preview_cache import PreviewCache


class _GalleryTaskSignals(QObject):
    completed = Signal(object, object)
    failed = Signal(object, str)
    finished = Signal(object)


class _GalleryTask(QRunnable):
    def __init__(self, function: Callable[[], object], kind: str, generation: int = 0, item_id: str = "") -> None:
        super().__init__()
        self.setAutoDelete(False)
        self.function = function
        self.kind = kind
        self.generation = generation
        self.item_id = item_id
        self.signals = _GalleryTaskSignals()

    @Slot()
    def run(self) -> None:
        try:
            self.signals.completed.emit(self, self.function())
        except Exception as exc:
            self.signals.failed.emit(self, f"{type(exc).__name__}: {exc}")


class QtGalleryCoordinator(QObject):
    """Keep gallery I/O off the GUI thread and discard stale page/preview work."""

    page_loaded = Signal(object, int)
    page_failed = Signal(str, int)
    preview_loaded = Signal(str, int, object)
    preview_failed = Signal(str, int, str)
    metadata_saved = Signal(object)
    metadata_failed = Signal(str)
    trash_changed = Signal(object)
    item_deleted = Signal(str)
    mutation_failed = Signal(str, str)

    def __init__(self, service: object, processor: ImageProcessor, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.service = service
        self.processor = processor
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(2)
        self._page_generation = 0
        self._preview_generation = 0
        self._tasks: set[_GalleryTask] = set()
        self._closed = False
        self.preview_cache = PreviewCache()
        self._metadata_lock = Lock()
        self._metadata_queues: dict[str, deque[Callable[[], object]]] = {}

    def _start(self, task: _GalleryTask) -> None:
        if self._closed:
            raise RuntimeError("gallery coordinator is closed")
        self._tasks.add(task)
        task.signals.completed.connect(self._completed)
        task.signals.failed.connect(self._failed)
        task.signals.finished.connect(self._finished)
        self.pool.start(task)

    @Slot(object)
    def _finished(self, task: _GalleryTask) -> None:
        self._tasks.discard(task)

    def _remove_queued(self, kind: str) -> None:
        for task in tuple(self._tasks):
            if task.kind == kind and self.pool.tryTake(task):
                self._tasks.discard(task)

    @Slot(object, object)
    def _completed(self, task: _GalleryTask, result: object) -> None:
        if task.kind != "metadata":
            self._tasks.discard(task)
        if task.kind == "metadata":
            if not self._closed:
                if isinstance(result, _TrashResult):
                    self.trash_changed.emit(result.item)
                elif isinstance(result, _DeleteResult):
                    self.preview_cache.clear()
                    self.item_deleted.emit(result.item_id)
                elif isinstance(result, _MutationFailure):
                    self.mutation_failed.emit(result.item_id, result.error)
                else:
                    self.metadata_saved.emit(result)
        elif not self._closed and task.kind == "page":
            self._page_done(result, task.generation)
        elif not self._closed:
            self._preview_done(task.item_id, task.generation, result)

    @Slot(object, str)
    def _failed(self, task: _GalleryTask, error: str) -> None:
        if task.kind != "metadata":
            self._tasks.discard(task)
        if self._closed:
            return
        if task.kind == "metadata":
            self.metadata_failed.emit(error)
        elif task.kind == "page":
            self._page_error(error, task.generation)
        else:
            self._preview_error(task.item_id, task.generation, error)

    def load_page(self, query: GalleryQuery) -> int:
        self._page_generation += 1
        generation = self._page_generation
        self._remove_queued("page")
        self._start(_GalleryTask(lambda: self.service.page(query), "page", generation))
        return generation

    def _page_done(self, page: GalleryPage, generation: int) -> None:
        if generation == self._page_generation:
            self.page_loaded.emit(page, generation)

    def _page_error(self, error: str, generation: int) -> None:
        if generation == self._page_generation:
            self.page_failed.emit(error, generation)

    def load_preview(self, item: GalleryItem) -> int:
        self._preview_generation += 1
        generation = self._preview_generation
        self._remove_queued("preview")
        self._start(_GalleryTask(
            lambda: self.preview_cache.read(item.file_path, self.processor.read), "preview", generation, item.id,
        ))
        return generation

    def _preview_done(self, item_id: str, generation: int, image: ImageArray) -> None:
        if generation == self._preview_generation:
            self.preview_loaded.emit(item_id, generation, image)

    def _preview_error(self, item_id: str, generation: int, error: str) -> None:
        if generation == self._preview_generation:
            self.preview_failed.emit(item_id, generation, error)

    def update_name(self, item_id: str, name: str) -> None:
        self._start_metadata(item_id, lambda: self.service.update_name(item_id, name))

    def set_trashed(self, item_id: str, trashed: bool) -> None:
        self._start_mutation(item_id, lambda: _TrashResult(self.service.set_trashed(item_id, trashed)))

    def delete_permanently(self, item_id: str) -> None:
        def remove():
            self.service.delete_permanently(item_id)
            return _DeleteResult(item_id)
        self._start_mutation(item_id, remove)

    def _start_mutation(self, item_id, function):
        def guarded():
            try:
                return function()
            except Exception as exc:
                return _MutationFailure(item_id, f"{type(exc).__name__}: {exc}")
        self._start_metadata(item_id, guarded)

    def update_date(self, item_id: str, value: datetime) -> None:
        self._start_metadata(item_id, lambda: self.service.update_date(item_id, value))

    def convert_format(self, item_id: str, target: ImageFormat) -> None:
        self._start_metadata(item_id, lambda: self.service.convert_format(item_id, target))

    def _start_metadata(self, item_id: str, function: Callable[[], object]) -> None:
        if self._closed:
            raise RuntimeError("gallery coordinator is closed")
        with self._metadata_lock:
            if item_id in self._metadata_queues:
                self._metadata_queues[item_id].append(function)
                return
            self._metadata_queues[item_id] = deque([function])
        self._start(_MetadataTask(self, item_id))

    def close(self) -> None:
        self._closed = True
        self.preview_cache.close()
        self._page_generation += 1
        self._preview_generation += 1
        self._remove_queued("page")
        self._remove_queued("preview")
        # Already accepted writes must run even when the view is closing.
        self.pool.waitForDone(1000)


class _TrashResult:
    def __init__(self, item):
        self.item = item


class _DeleteResult:
    def __init__(self, item_id):
        self.item_id = item_id


class _MutationFailure:
    def __init__(self, item_id, error):
        self.item_id, self.error = item_id, error


class _MetadataTask(_GalleryTask):
    """Drain one item's writes without blocking another pool worker on a lock."""

    def __init__(self, owner: QtGalleryCoordinator, item_id: str) -> None:
        super().__init__(lambda: None, "metadata", item_id=item_id)
        self.owner = owner

    @Slot()
    def run(self) -> None:
        while True:
            with self.owner._metadata_lock:
                queue = self.owner._metadata_queues[self.item_id]
                if not queue:
                    del self.owner._metadata_queues[self.item_id]
                    break
                function = queue.popleft()
            try:
                result = function()
            except Exception as exc:
                self.signals.failed.emit(self, f"{type(exc).__name__}: {exc}")
            else:
                self.signals.completed.emit(self, result)
        self.signals.finished.emit(self)


__all__ = ["QtGalleryCoordinator"]
