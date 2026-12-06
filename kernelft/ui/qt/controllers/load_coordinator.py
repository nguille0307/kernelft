"""Qt-threaded image load coordination with latest-result-wins semantics."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot


from .document_controller import QtDocumentController


class _LoadSignals(QObject):
    loaded = Signal(int, object, object)
    failed = Signal(int, object, str)


class _LoadTask(QRunnable):
    def __init__(
        self,
        generation: int,
        path: Path,
        controller: QtDocumentController,
    ) -> None:
        super().__init__()
        self.setAutoDelete(False)
        self.generation = generation
        self.path = path
        self.controller = controller
        self.signals = _LoadSignals()

    @Slot()
    def run(self) -> None:
        try:
            image = self.controller.read_path(self.path)
        except Exception as exc:
            self.signals.failed.emit(
                self.generation,
                self.path,
                f"{type(exc).__name__}: {exc}",
            )
            return
        self.signals.loaded.emit(self.generation, self.path, image)


class QtImageLoadCoordinator(QObject):
    """Run decoding off-thread and install only the newest result."""

    document_loaded = Signal(object, object)
    load_failed = Signal(object, str)

    def __init__(
        self,
        controller: QtDocumentController,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.controller = controller
        self._generation = 0
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(2)
        self._tasks: dict[int, _LoadTask] = {}
        self._closed = False

    @property
    def generation(self) -> int:
        return self._generation

    def load(self, path: Path) -> int:
        if self._closed:
            raise RuntimeError("image load coordinator is closed")
        self._generation += 1
        generation = self._generation
        # Keep both running decode slots, but retain only the newest queued path.
        # Finished wrappers also remain valid until their queued signal arrives.
        self._remove_queued()
        task = _LoadTask(generation, path, self.controller)
        task.signals.loaded.connect(self._accept_loaded)
        task.signals.failed.connect(self._accept_failed)
        self._tasks[generation] = task
        self._pool.start(task)
        return generation

    def _remove_queued(self) -> None:
        for generation, task in tuple(self._tasks.items()):
            if self._pool.tryTake(task):
                self._tasks.pop(generation, None)

    @Slot(int, object, object)
    def _accept_loaded(self, generation: int, path: Path, image: object) -> None:
        self._tasks.pop(generation, None)
        if generation != self._generation:
            return
        try:
            document = self.controller.accept_loaded(path, image)
        except Exception as exc:
            self.load_failed.emit(path, f"{type(exc).__name__}: {exc}")
            return
        self.document_loaded.emit(path, document)

    @Slot(int, object, str)
    def _accept_failed(self, generation: int, path: Path, error: str) -> None:
        self._tasks.pop(generation, None)
        if generation == self._generation:
            self.load_failed.emit(path, error)

    def wait_for_done(self, timeout_ms: int = -1) -> bool:
        return self._pool.waitForDone(timeout_ms)

    def close(self) -> None:
        self._closed = True
        self._generation += 1
        self._remove_queued()


__all__ = ["QtImageLoadCoordinator"]
