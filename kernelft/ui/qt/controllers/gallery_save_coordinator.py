"""Asynchronous adapter for GalleryService.save used by Apply & Save."""

from __future__ import annotations

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot

from kernelft.domain.models import GalleryItem, SaveGalleryRequest
from kernelft.domain.protocols import ImageArray


class _GallerySaveSignals(QObject):
    saved = Signal(object)
    failed = Signal(str)


class _GallerySaveTask(QRunnable):
    def __init__(self, service: object, image: ImageArray, request: SaveGalleryRequest) -> None:
        super().__init__()
        self.service = service
        self.image = image
        self.request = request
        self.signals = _GallerySaveSignals()

    @Slot()
    def run(self) -> None:
        try:
            item = self.service.save(self.image, self.request)
        except Exception as exc:
            self.signals.failed.emit(f"{type(exc).__name__}: {exc}")
            return
        self.signals.saved.emit(item)


class QtGallerySaveCoordinator(QObject):
    """Run gallery encoding/storage off the GUI thread and report one result."""

    saved = Signal(object)
    failed = Signal(str)
    busy_changed = Signal(bool)

    def __init__(self, service: object, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.service = service
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self._busy = False

    @property
    def busy(self) -> bool:
        return self._busy

    def save(self, image: ImageArray, request: SaveGalleryRequest) -> bool:
        if self._busy:
            return False
        self._busy = True
        self.busy_changed.emit(True)
        task = _GallerySaveTask(self.service, image.copy(), request)
        task.signals.saved.connect(self._saved)
        task.signals.failed.connect(self._failed)
        self.pool.start(task)
        return True

    def _saved(self, item: GalleryItem) -> None:
        self._busy = False
        self.busy_changed.emit(False)
        self.saved.emit(item)

    def _failed(self, error: str) -> None:
        self._busy = False
        self.busy_changed.emit(False)
        self.failed.emit(error)

    def close(self) -> None:
        self.pool.clear()
        self.pool.waitForDone(1000)


__all__ = ["QtGallerySaveCoordinator"]
