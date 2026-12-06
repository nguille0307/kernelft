"""Cancelable, revision-safe coordination for optional InstructIR reconstruction."""
from __future__ import annotations

from pathlib import Path
from threading import Event

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot

from kernelft.application.document import ImageDocument
from kernelft.application.reconstruction_pipeline import execute_plan
from kernelft.application.reconstruction_request_policy import (check_request,
    normalize_restoration_prompt, requests_resolution)
from kernelft.domain.instructir import InstructIROperation
from kernelft.infrastructure.instructir import InstructIRFiles, InstructIRRuntime, ReconstructionCancelled, TOKEN_LIMITS
from kernelft.infrastructure.inference_stop import InferenceStop
from kernelft.infrastructure.reconstruction_planner import PlannerFiles, QwenPlanner

from .document_controller import QtDocumentController


class _Signals(QObject):
    completed = Signal(int, str, object, object, object, object)


class _Task(QRunnable):
    def __init__(self, generation: int, mode: str, directory: Path | None,
                 document: ImageDocument | None, prompt: str, runtime: InstructIRRuntime | None,
                 planner: QwenPlanner | None, model_id: str | None,
                 threads: int, token_limit: int, cancel: Event):
        super().__init__()
        self.setAutoDelete(False)
        self.generation = generation
        self.mode = mode
        self.directory = directory
        self.document = document
        self.revision = document.revision if document is not None else -1
        self.image = document.current if document is not None else None
        self.prompt = prompt
        self.effective_prompt = normalize_restoration_prompt(prompt)
        self.runtime = runtime
        self.planner = planner
        self.model_id = model_id
        self.threads = threads
        self.token_limit = token_limit
        self.cancel = cancel
        self.signals = _Signals()

    @Slot()
    def run(self) -> None:
        created_planner = None
        try:
            if self.cancel.is_set():
                raise ReconstructionCancelled()
            if self.mode == "prepare":
                runtime = self.runtime
                if runtime is None:
                    files = InstructIRFiles.bundled() if self.directory is None else InstructIRFiles.from_directory(self.directory)
                    runtime = InstructIRRuntime(files, threads=self.threads)
                planner = None
                if self.model_id == "instructir-7d-qwen8":
                    planner = QwenPlanner(PlannerFiles.bundled(), threads=self.threads)
                    created_planner = planner
                    planner.start(self.cancel)
                payload = (runtime, planner)
                metadata = {}
            else:
                assert self.runtime is not None and self.image is not None
                if self.planner is None:
                    result, timing = self.runtime.restore(self.image.copy(), self.effective_prompt,
                                                          cancel=self.cancel, token_limit=self.token_limit)
                    plan = None
                    steps = None
                else:
                    plan, planning_s = self.planner.plan(self.effective_prompt, cancel=self.cancel)
                    result, steps = execute_plan(self.runtime, self.image, plan,
                                                 cancel=self.cancel, token_limit=self.token_limit)
                    timing = {"planning_s": planning_s,
                              "network_total_s": planning_s + sum(step["seconds"] for step in steps)}
                payload = result
                metadata = {"model": "InstructIR-7D", "encoder": "BGE-micro-v2",
                            "prompt": self.prompt, "full_frame": True,
                            "shape": list(result.shape), **timing}
                if self.effective_prompt != self.prompt:
                    metadata["interpreted_prompt"] = self.effective_prompt
                if plan is not None:
                    metadata.update({"planner": "Qwen3-8B Q4_K_M", "plan": plan,
                                     "steps": steps})
            if self.cancel.is_set():
                raise ReconstructionCancelled()
            self.signals.completed.emit(self.generation, self.mode, payload,
                                        metadata, self, "")
        except ReconstructionCancelled:
            if created_planner is not None:
                created_planner.close()
            self.signals.completed.emit(self.generation, self.mode, None, None,
                                        self, "CANCELLED")
        except Exception as exc:
            if created_planner is not None:
                created_planner.close()
            self.signals.completed.emit(self.generation, self.mode, None, None,
                                        self, f"{type(exc).__name__}: {exc}")


class QtReconstructionCoordinator(QObject):
    model_status_changed = Signal(bool, str)
    preview_ready = Signal(object, object)
    commit_succeeded = Signal(object, object, object)
    failed = Signal(str)
    busy_changed = Signal(bool)

    def __init__(self, controller: QtDocumentController, *, threads: int = 6,
                 token_limit: int = 200, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.controller = controller
        self.threads = threads
        if token_limit not in TOKEN_LIMITS:
            raise ValueError("Invalid text token limit")
        self.token_limit = token_limit
        self.runtime: InstructIRRuntime | None = None
        self.planner: QwenPlanner | None = None
        self.active_model_id: str | None = None
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._task: _Task | None = None
        self._cancel: InferenceStop | None = None
        self._generation = 0
        self._closed = False
        self._stop_after_task = False
        self._preview: tuple[ImageDocument, int, str, int, object, object] | None = None

    @property
    def busy(self) -> bool:
        return self._task is not None

    def select_model(self, model_id: str | None) -> bool:
        if self._closed or self.busy:
            return False
        if model_id not in {None, "instructir-7d", "instructir-7d-qwen8"}:
            self.failed.emit("Unknown reconstruction model")
            return False
        if model_id == self.active_model_id and self.runtime is not None:
            return True
        self._preview = None
        if self.planner is not None:
            self.planner.close()
            self.planner = None
        if model_id is None:
            self._unload()
            return True
        self.active_model_id = model_id
        if model_id == "instructir-7d" and self.runtime is not None:
            self.model_status_changed.emit(True, "INCLUDED INSTRUCTIR-7D · CPU FP32 · KEPT LOADED")
            return True
        self.model_status_changed.emit(False, "VERIFYING INCLUDED MODEL...")
        self._start("prepare", None, None, "")
        return True

    def _unload(self) -> None:
        if self.planner is not None:
            self.planner.close()
            self.planner = None
        self.runtime = None
        self.active_model_id = None
        self._preview = None
        self.model_status_changed.emit(False, "INFERENCE OFF")

    def configure_token_limit(self, value: int) -> None:
        if value not in TOKEN_LIMITS:
            raise ValueError("Invalid text token limit")
        if value != self.token_limit:
            self.token_limit = value
            self._preview = None

    def request(self, mode: str, prompt: str) -> bool:
        if mode not in {"preview", "apply"}:
            raise ValueError("mode must be preview or apply")
        document = self.controller.document
        if self._closed or self.busy or document is None:
            return False
        if self.runtime is None:
            self.failed.emit("Select the included InstructIR-7D model first")
            return False
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 4096:
            self.failed.emit("Enter an instruction of at most 4096 characters")
            return False
        effective_prompt = normalize_restoration_prompt(prompt)
        decision = check_request(effective_prompt)
        if decision.status != "continue":
            self.failed.emit("No inference ran. " + decision.message)
            return False
        if self.planner is None and requests_resolution(effective_prompt):
            self.failed.emit("Select InstructIR-7D + Qwen3-8B for a real 2× preview/export")
            return False
        validate_tokens = getattr(self.runtime, "token_ids", None)
        if validate_tokens is not None:
            try:
                validate_tokens(effective_prompt, self.token_limit)
            except ValueError as exc:
                self.failed.emit(str(exc))
                return False
        cached = self._preview
        if mode == "preview" and cached is not None and cached[:4] == (document, document.revision, prompt, self.token_limit):
            self.preview_ready.emit(cached[4], {**cached[5], "cache_reused": True})
            return True
        if mode == "apply" and cached is not None and cached[:4] == (document, document.revision, prompt, self.token_limit):
            self._commit(document, document.revision, prompt, self.token_limit, cached[4])
            return True
        self._start(mode, None, document, prompt)
        return True

    def _start(self, mode: str, directory: Path | None,
               document: ImageDocument | None, prompt: str) -> None:
        self._generation += 1
        self._cancel = InferenceStop()
        task = _Task(self._generation, mode, directory, document, prompt,
                     self.runtime, self.planner, self.active_model_id,
                     self.threads, self.token_limit, self._cancel)
        task.signals.completed.connect(self._completed)
        self._task = task
        self.busy_changed.emit(True)
        self._pool.start(task)

    def cancel(self) -> None:
        if self._task is None:
            self._unload()
            return
        self._stop_after_task = True
        if self._cancel is not None:
            self._cancel.set()
        if self.planner is not None and self.busy:
            self.planner.close()

    @Slot(int, str, object, object, object, str)
    def _completed(self, generation: int, mode: str, payload: object,
                   metadata: object, task: _Task, error: str) -> None:
        try:
            self._accept_completion(generation, mode, payload, metadata, task, error)
        finally:
            # QThreadPool/Qt may retain the QRunnable after its signal fires.
            # A finished task must never pin an ONNX session or old raster.
            task.runtime = None
            task.planner = None
            task.image = None
            task.document = None

    def _accept_completion(self, generation: int, mode: str, payload: object,
                           metadata: object, task: _Task, error: str) -> None:
        if generation != self._generation:
            return
        cancelled = self._cancel is not None and self._cancel.is_set()
        self._task = None
        self._cancel = None
        self.busy_changed.emit(False)
        if self._stop_after_task:
            self._stop_after_task = False
            self._unload()
        if self._closed:
            return
        if cancelled or error:
            self.failed.emit("CANCELLED" if cancelled else error)
            if mode == "prepare" and not cancelled:
                self._unload()
                self.model_status_changed.emit(False, "NOT AVAILABLE")
            return
        if mode == "prepare":
            self.runtime, self.planner = payload
            description = ("INSTRUCTIR-7D + QWEN3-8B · CPU · KEPT LOADED"
                           if self.planner is not None else
                           "INCLUDED INSTRUCTIR-7D · CPU FP32 · KEPT LOADED")
            self.model_status_changed.emit(True, description)
            return
        document = task.document
        if (document is None or document is not self.controller.document
                or document.revision != task.revision):
            self.failed.emit("The image changed during reconstruction")
            return
        if task.token_limit != self.token_limit:
            self.failed.emit("Instruction limit changed during reconstruction")
            return
        if mode == "preview":
            self._preview = (document, task.revision, task.prompt, task.token_limit, payload, metadata)
            self.preview_ready.emit(payload, metadata)
        else:
            if payload.shape != document.current.shape:
                self._preview = (document, task.revision, task.prompt, task.token_limit, payload, metadata)
                self.preview_ready.emit(payload, metadata)
                self.failed.emit("2× result is ready for PNG export; Apply cannot change document dimensions yet")
                return
            self._commit(document, task.revision, task.prompt, task.token_limit, payload)

    def _commit(self, document: ImageDocument, revision: int, prompt: str, token_limit: int,
                result: object) -> None:
        assert self.runtime is not None
        before = document.current.copy()
        if result.shape != before.shape:
            self.failed.emit("2× result is export-only until variable-size Undo/Redo is supported")
            return
        operation = InstructIROperation(prompt, result.copy(), token_limit)
        try:
            accepted = self.controller.accept_edit_result(
                document, revision, operation, result, force_checkpoint=True
            )
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")
            return
        if accepted is None:
            self.failed.emit("The image changed during reconstruction")
            return
        self._preview = None
        self.commit_succeeded.emit(accepted, operation, before)

    def close(self) -> None:
        self._closed = True
        self.cancel()
        self._pool.clear()
        self._pool.waitForDone()
        self._unload()
