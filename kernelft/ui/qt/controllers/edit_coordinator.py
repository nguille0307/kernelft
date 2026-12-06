"""Qt worker coordination for previewing and committing shared operations."""

from __future__ import annotations

from threading import Event

from PySide6.QtCore import QObject, QRunnable, QThreadPool, QTimer, Signal, Slot

from kernelft.application.document import (
    HistoryRenderCancelled, HistoryRenderPlan, HistoryRenderResult, ImageDocument,
)
from kernelft.domain.operations import EditOperation
from kernelft.domain.protocols import ImageArray, ImageProcessor

from .document_controller import QtDocumentController


class _OperationSignals(QObject):
    completed = Signal(str, int, object, int, object, object)
    failed = Signal(str, int, object, int, object, str)


class _OperationTask(QRunnable):
    def __init__(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        revision: int,
        operation: EditOperation,
        image: ImageArray,
        source: ImageArray,
        processor: ImageProcessor,
    ) -> None:
        super().__init__()
        # The coordinator keeps runnable wrappers so queued work can be removed.
        # Qt must not delete their C++ side before the queued completion signal
        # has removed the corresponding Python object from ``_tasks``.
        self.setAutoDelete(False)
        self.mode = mode
        self.generation = generation
        self.document = document
        self.revision = revision
        self.operation = operation
        self.image = image
        self.source = source
        self.processor = processor
        self.signals = _OperationSignals()

    @Slot()
    def run(self) -> None:
        try:
            result = self.operation.apply(
                self.image,
                self.source,
                self.processor,
            )
        except Exception as exc:
            self.signals.failed.emit(
                self.mode,
                self.generation,
                self.document,
                self.revision,
                self.operation,
                f"{type(exc).__name__}: {exc}",
            )
            return
        self.signals.completed.emit(
            self.mode,
            self.generation,
            self.document,
            self.revision,
            self.operation,
            result,
        )


class _HistoryTask(QRunnable):
    def __init__(self, generation: int, document: ImageDocument, plan: HistoryRenderPlan) -> None:
        super().__init__()
        self.setAutoDelete(False)
        self.generation = generation
        self.document = document
        self.plan = plan
        self.cancel = Event()
        self.signals = _OperationSignals()

    @Slot()
    def run(self) -> None:
        try:
            result = self.plan.render(self.document.processor, self.cancel)
        except HistoryRenderCancelled:
            result = None
        except Exception as exc:
            self.signals.failed.emit(
                "history", self.generation, self.document, self.plan.revision,
                self.plan, f"{type(exc).__name__}: {exc}",
            )
            return
        self.signals.completed.emit(
            "history", self.generation, self.document, self.plan.revision, self.plan, result,
        )


class QtEditCoordinator(QObject):
    """Debounce previews, run core operations, and enforce latest-result-wins."""

    preview_ready = Signal(object, object)
    preview_failed = Signal(str)
    commit_started = Signal(str)
    commit_succeeded = Signal(object, object)
    commit_failed = Signal(str)
    history_started = Signal(str)
    history_succeeded = Signal(object, str)
    history_failed = Signal(str)
    busy_changed = Signal(bool)

    def __init__(
        self,
        controller: QtDocumentController,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.controller = controller
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(2)
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.timeout.connect(self._start_pending_preview)
        self._preview_generation = 0
        self._commit_generation = 0
        self._pending_preview: tuple[
            int, ImageDocument, int, EditOperation
        ] | None = None
        self._tasks: dict[tuple[str, int], _OperationTask | _HistoryTask] = {}
        self._busy = False

    @property
    def busy(self) -> bool:
        return self._busy

    @property
    def preview_generation(self) -> int:
        return self._preview_generation

    def _set_busy(self, busy: bool) -> None:
        if busy == self._busy:
            return
        self._busy = busy
        self.busy_changed.emit(busy)

    def _remove_queued_previews(self) -> None:
        for key, task in tuple(self._tasks.items()):
            if key[0] == "preview" and self._pool.tryTake(task):
                self._tasks.pop(key, None)

    def cancel_previews(self) -> None:
        self._preview_generation += 1
        self._preview_timer.stop()
        self._pending_preview = None
        self._remove_queued_previews()

    def schedule_preview(
        self,
        operation: EditOperation | None,
        *,
        delay_ms: int = 150,
    ) -> bool:
        self.cancel_previews()
        document = self.controller.document
        if operation is None or document is None or self._busy:
            return False
        generation = self._preview_generation
        self._pending_preview = (
            generation,
            document,
            document.revision,
            operation,
        )
        self._preview_timer.start(max(0, delay_ms))
        return True

    @Slot()
    def _start_pending_preview(self) -> None:
        pending = self._pending_preview
        self._pending_preview = None
        if pending is None or self._busy:
            return
        generation, document, revision, operation = pending
        if (
            generation != self._preview_generation
            or document is not self.controller.document
            or revision != document.revision
        ):
            return
        self._start_task(
            "preview",
            generation,
            document,
            revision,
            operation,
        )

    def request_commit(self, operation: EditOperation) -> bool:
        document = self.controller.document
        if document is None or self._busy:
            return False
        self.cancel_previews()
        self._commit_generation += 1
        generation = self._commit_generation
        self._set_busy(True)
        self.commit_started.emit(operation.label)
        self._start_task(
            "commit",
            generation,
            document,
            document.revision,
            operation,
        )
        return True

    def request_history(self, direction: str) -> bool:
        if direction not in {"undo", "redo"}:
            raise ValueError("history direction must be undo or redo")
        document = self.controller.document
        if document is None or self._busy:
            return False
        target = document.cursor + (-1 if direction == "undo" else 1)
        if not 0 <= target <= len(document.operations):
            return False
        self.cancel_previews()
        plan = document.prepare_history_render(target)
        self._commit_generation += 1
        generation = self._commit_generation
        task = _HistoryTask(generation, document, plan)
        task.signals.completed.connect(self._accept_completed)
        task.signals.failed.connect(self._accept_failed)
        self._tasks[("history", generation)] = task
        self._set_busy(True)
        self.history_started.emit(plan.label)
        # Reuse the bounded edit pool; pending history outranks queued previews.
        self._pool.start(task, 1)
        return True

    def _start_task(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        revision: int,
        operation: EditOperation,
    ) -> None:
        task = _OperationTask(
            mode,
            generation,
            document,
            revision,
            operation,
            document.current.copy(),
            document.source.copy(),
            self.controller.processor,
        )
        task.signals.completed.connect(self._accept_completed)
        task.signals.failed.connect(self._accept_failed)
        self._tasks[(mode, generation)] = task
        self._pool.start(task)

    @Slot(str, int, object, int, object, object)
    def _accept_completed(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        revision: int,
        operation: EditOperation | HistoryRenderPlan,
        result: ImageArray | HistoryRenderResult | None,
    ) -> None:
        self._tasks.pop((mode, generation), None)
        if mode == "preview":
            if (
                generation == self._preview_generation
                and not self._busy
                and document is self.controller.document
                and revision == document.revision
            ):
                self.preview_ready.emit(operation, result)
            return

        if generation != self._commit_generation:
            return
        if mode == "history":
            try:
                accepted = (
                    document is self.controller.document
                    and isinstance(operation, HistoryRenderPlan)
                    and isinstance(result, HistoryRenderResult)
                    and document.accept_history_render(operation, result)
                )
            except Exception as exc:
                self._set_busy(False)
                self.history_failed.emit(f"{type(exc).__name__}: {exc}")
                return
            self._set_busy(False)
            if accepted:
                self.history_succeeded.emit(document, operation.label)
            return
        try:
            accepted = self.controller.accept_edit_result(
                document,
                revision,
                operation,
                result,
            )
        except Exception as exc:
            self._set_busy(False)
            self.commit_failed.emit(f"{type(exc).__name__}: {exc}")
            return
        self._set_busy(False)
        if accepted is not None:
            self.commit_succeeded.emit(accepted, operation)

    @Slot(str, int, object, int, object, str)
    def _accept_failed(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        revision: int,
        operation: EditOperation,
        error: str,
    ) -> None:
        del operation
        self._tasks.pop((mode, generation), None)
        if mode == "preview":
            if generation == self._preview_generation and not self._busy:
                self.preview_failed.emit(error)
            return
        if generation == self._commit_generation:
            self._set_busy(False)
            if mode == "history":
                if document is self.controller.document and revision == document.revision:
                    self.history_failed.emit(error)
                return
            self.commit_failed.emit(error)

    def cancel_all(self) -> None:
        self.cancel_previews()
        self._commit_generation += 1
        for key, task in tuple(self._tasks.items()):
            if isinstance(task, _HistoryTask):
                task.cancel.set()
            if self._pool.tryTake(task):
                self._tasks.pop(key, None)
        self._set_busy(False)

    def wait_for_done(self, timeout_ms: int = -1) -> bool:
        return self._pool.waitForDone(timeout_ms)

    def close(self) -> None:
        self.cancel_all()
        self._pool.clear()


__all__ = ["QtEditCoordinator"]
