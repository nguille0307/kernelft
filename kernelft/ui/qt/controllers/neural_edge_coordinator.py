"""Cancelable Qt coordination for full-resolution Neural Edge inference."""

from __future__ import annotations

from threading import Event
from dataclasses import asdict
import hashlib

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot

from kernelft.application.document import ImageDocument
from kernelft.domain.neural_edge import NeuralEdgeOperation, NeuralEdgeParameters
from kernelft.infrastructure.neural_edge import (
    PREPROCESSING_ID,
    NeuralEdgeCancelled,
    OnnxNeuralEdgeRuntime,
)
from kernelft.infrastructure.inference_stop import InferenceStop

from .document_controller import QtDocumentController


class _NeuralSignals(QObject):
    completed = Signal(str, int, object, int, object, str, object)
    failed = Signal(str, int, str)
    progress = Signal(int, int, int)


class _NeuralTask(QRunnable):
    def __init__(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        parameters: NeuralEdgeParameters,
        runtime: OnnxNeuralEdgeRuntime,
        cancel_event: Event,
    ) -> None:
        super().__init__()
        self.setAutoDelete(False)
        self.mode = mode
        self.generation = generation
        self.document = document
        self.revision = document.revision
        self.image = document.current  # Pin the immutable document raster; copy in the worker.
        self.digest = runtime.active_model_sha256
        self.parameters = parameters
        self.runtime = runtime
        self.cancel_event = cancel_event
        self.tile_size = runtime.tile_size
        self.metadata: dict[str, object] = {}
        self.signals = _NeuralSignals()

    @Slot()
    def run(self) -> None:
        digest = self.digest
        if not digest:
            self.signals.failed.emit(
                self.mode, self.generation,
                "No validated Neural Edge model is selected",
            )
            return
        image = self.image
        preview = self.mode == "preview"
        try:
            if self.cancel_event.is_set():
                raise NeuralEdgeCancelled()
            image = image.copy()
            result = self.runtime.process(
                image,
                self.parameters,
                model_sha256=digest,
                preview=preview,
                cancel_event=self.cancel_event,
                progress=lambda done, total: self.signals.progress.emit(
                    self.generation, done, total
                ),
            )
            if self.cancel_event.is_set():
                raise NeuralEdgeCancelled()
            if preview:
                contract = self.runtime.manager.resolve(digest).contract
                self.metadata = {
                    "model_sha256": digest,
                    "model_id": contract.model_id,
                    "model_version": contract.version,
                    "preprocessing_id": getattr(contract, "preprocessing_id", PREPROCESSING_ID),
                    "parameters": asdict(self.parameters),
                    "tile": 512 if self.parameters.refinement == "thin-v2" else
                        (self.tile_size or contract.recommended_tile),
                    "overlap": contract.overlap,
                    "stride": contract.stride,
                    "support_threshold": contract.support_threshold,
                    "preset_id": self.parameters.preset_id,
                    "preset_version": self.parameters.preset_version,
                    "low_ratio": self.parameters.weak_ratio,
                    "min_length": 1,
                    "orientation_sigma": .8,
                    "source_shape": list(image.shape),
                    "source_bgr_sha256": hashlib.sha256(memoryview(image)).hexdigest(),
                    "output": "source RGB copied exactly on binary mask; black background",
                }
        except NeuralEdgeCancelled:
            self.signals.failed.emit(self.mode, self.generation, "CANCELLED")
            return
        except Exception as exc:
            self.signals.failed.emit(
                self.mode, self.generation, f"{type(exc).__name__}: {exc}"
            )
            return
        self.signals.completed.emit(
            self.mode,
            self.generation,
            self.document,
            self.revision,
            self.parameters,
            digest,
            result,
        )


class _PreparationSignals(QObject):
    completed = Signal(int, bool, str)


class _PreparationTask(QRunnable):
    def __init__(self, runtime, generation, configuration):
        super().__init__()
        self.setAutoDelete(False)
        self.runtime = runtime
        self.generation = generation
        self.configuration = configuration
        self.signals = _PreparationSignals()

    @Slot()
    def run(self):
        digest, threads, tile_size, enabled = self.configuration
        try:
            available, message = self.runtime.prepare(
                digest if enabled else None, threads=threads, tile_size=tile_size,
            )
            if not enabled:
                message = "DISABLED IN SETTINGS"
        except Exception as exc:
            available, message = False, f"{type(exc).__name__}: {exc}"
        self.signals.completed.emit(self.generation, available, message)


class QtNeuralEdgeCoordinator(QObject):
    model_status_changed = Signal(bool, str)
    preview_ready = Signal(object)
    commit_succeeded = Signal(object, object)
    failed = Signal(str)
    progress_changed = Signal(int, int)
    busy_changed = Signal(bool)

    def __init__(
        self,
        controller: QtDocumentController,
        runtime: OnnxNeuralEdgeRuntime,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.controller = controller
        self.runtime = runtime
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._generation = 0
        self._task: _NeuralTask | None = None
        self._cancel_event: Event | None = None
        self.preview_metadata: dict[str, object] = {}
        self.model_status = (False, "NO VALIDATED MODEL")
        self._configuration = None
        self._configuration_generation = 0
        self._task_configuration_generation = 0
        self._preparation_task = None
        self._pending_preparation = None
        self._closed = False

    @property
    def busy(self) -> bool:
        return self._task is not None

    @property
    def preparing(self) -> bool:
        return self._preparation_task is not None or self._pending_preparation is not None

    def configure(self, digest: str | None, *, threads: int, tile_size: int,
                  enabled: bool = True, force: bool = False) -> None:
        configuration = (digest, threads, tile_size, enabled)
        if self._closed or (configuration == self._configuration and not force):
            return
        self._configuration = configuration
        self._configuration_generation += 1
        self.cancel()
        self.preview_metadata = {}
        self._pending_preparation = (self._configuration_generation, configuration)
        self.model_status = (False, "PREPARING MODEL..." if enabled else "DISABLED IN SETTINGS")
        self.model_status_changed.emit(*self.model_status)
        self._start_preparation()

    def _start_preparation(self) -> None:
        if self._closed or self._task is not None or self._preparation_task is not None:
            return
        if self._pending_preparation is None:
            return
        generation, configuration = self._pending_preparation
        self._pending_preparation = None
        task = _PreparationTask(self.runtime, generation, configuration)
        task.signals.completed.connect(self._prepared)
        self._preparation_task = task
        self._pool.start(task)

    @Slot(int, bool, str)
    def _prepared(self, generation: int, available: bool, message: str) -> None:
        self._preparation_task = None
        if not self._closed and generation == self._configuration_generation:
            self.model_status = (available, message)
            self.model_status_changed.emit(available, message)
        self._start_preparation()

    def request(self, mode: str, parameters: NeuralEdgeParameters) -> bool:
        if mode not in {"preview", "apply"}:
            raise ValueError("mode must be preview or apply")
        document = self.controller.document
        if document is None or self.busy or self._closed:
            return False
        available, message = self.model_status
        if not available:
            self.failed.emit(message)
            return False
        self._generation += 1
        event = InferenceStop()
        task = _NeuralTask(
            mode, self._generation, document, parameters, self.runtime, event
        )
        task.signals.completed.connect(self._completed)
        task.signals.failed.connect(self._failed)
        task.signals.progress.connect(self._progress)
        self._task_configuration_generation = self._configuration_generation
        self._task = task
        self._cancel_event = event
        self.busy_changed.emit(True)
        self._pool.start(task)
        return True

    def cancel(self) -> None:
        if self._cancel_event is not None:
            self._cancel_event.set()

    @Slot(int, int, int)
    def _progress(self, generation: int, done: int, total: int) -> None:
        if (generation == self._generation and not self._closed
                and self._task_configuration_generation == self._configuration_generation):
            self.progress_changed.emit(done, total)

    @Slot(str, int, object, int, object, str, object)
    def _completed(
        self,
        mode: str,
        generation: int,
        document: ImageDocument,
        revision: int,
        parameters: NeuralEdgeParameters,
        digest: str,
        result: object,
    ) -> None:
        if generation != self._generation:
            return
        cancelled = self._cancel_event is not None and self._cancel_event.is_set()
        task = self._task
        self._task = None
        self._cancel_event = None
        self.busy_changed.emit(False)
        stale = self._closed or self._task_configuration_generation != self._configuration_generation
        self._start_preparation()
        if stale:
            return
        if cancelled:
            self.failed.emit("CANCELLED")
            return
        if document is not self.controller.document or revision != document.revision:
            self.failed.emit("The image changed while Neural Edge was running")
            return
        if mode == "preview":
            self.preview_metadata = task.metadata if task is not None else {}
            self.preview_ready.emit(result)
            return
        # Learned by the runtime on the worker; never hash/resolve on the GUI thread.
        preprocessing = getattr(self.runtime, "preprocessing_id", lambda _digest: PREPROCESSING_ID)(digest)
        operation = NeuralEdgeOperation(self.runtime, digest, parameters, preprocessing)
        try:
            accepted = self.controller.accept_edit_result(
                document,
                revision,
                operation,
                result,  # type: ignore[arg-type]
                force_checkpoint=True,
            )
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")
            return
        if accepted is not None:
            self.commit_succeeded.emit(accepted, operation)

    @Slot(str, int, str)
    def _failed(self, mode: str, generation: int, error: str) -> None:
        del mode
        if generation != self._generation:
            return
        self._task = None
        self._cancel_event = None
        self.busy_changed.emit(False)
        stale = self._closed or self._task_configuration_generation != self._configuration_generation
        self._start_preparation()
        if not stale:
            self.failed.emit(error)

    def wait_for_done(self, timeout_ms: int = -1) -> bool:
        return self._pool.waitForDone(timeout_ms)

    def close(self) -> None:
        self._closed = True
        self._pending_preparation = None
        self.cancel()
        self._pool.clear()
        self._pool.waitForDone()


__all__ = ["QtNeuralEdgeCoordinator"]
