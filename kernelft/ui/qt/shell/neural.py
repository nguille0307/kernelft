"""Neural Edge and Neural Reconstruction pages: requests, results and exclusivity."""

from __future__ import annotations

from kernelft.application.document import ImageDocument
from kernelft.domain.neural_edge import NeuralEdgeParameters
from kernelft.domain.operations import EditOperation
from kernelft.domain.protocols import ImageArray
from kernelft.ui.messages import MessageCatalog

from .base import ShellPart
from .status import neural_edge_context


def _failure_level(error: str) -> str:
    return MessageCatalog.INFO if error == "CANCELLED" else MessageCatalog.ERROR


class NeuralEdgePresenter(ShellPart):
    def __init__(self, window) -> None:
        super().__init__(window)
        self._defaults_sha256: str | None = None

    @property
    def coordinator(self):
        return self.window.neural_edge_coordinator

    def connect(self, view) -> None:
        w = self.window
        view.open_requested.connect(w.documents.choose_image)
        view.preview_requested.connect(self.preview_requested)
        view.apply_requested.connect(w._neural_apply_requested)
        view.cancel_requested.connect(self.cancel_requested)
        view.return_requested.connect(lambda: w._request_page("editor"))

    def connect_coordinator(self, coordinator) -> None:
        coordinator.model_status_changed.connect(self.model_status_changed)
        coordinator.preview_ready.connect(self.preview_ready)
        coordinator.commit_succeeded.connect(self.commit_succeeded)
        coordinator.failed.connect(self.failed)
        coordinator.progress_changed.connect(self.window.neural_edge_view.set_progress)
        coordinator.busy_changed.connect(self.busy_changed)

    def context(self, detail: str | None = None) -> str:
        controller = self.controller
        document = controller.document if controller is not None else None
        return neural_edge_context(document, detail)

    def sync_runtime(self, settings: object) -> None:
        w = self.window
        warnings = getattr(settings, "warnings", None)
        if warnings is not None and hasattr(w, "neural_edge_view"):
            w.neural_edge_view.cpu_warning.setVisible(not warnings.suppress_ai_cpu_warning)
            w.neural_edge_view.fidelity_warning.setVisible(not warnings.suppress_ai_fidelity_warning)
        ai = getattr(settings, "ai", None)
        performance = getattr(settings, "performance", None)
        if w.neural_edge_runtime is None or ai is None or performance is None:
            if hasattr(w, "neural_edge_view"):
                w.neural_edge_view.set_model_status(False, "RUNTIME NOT CONFIGURED")
            return
        if self.coordinator is not None:
            self.coordinator.configure(
                ai.model_sha256, threads=performance.ai_threads,
                tile_size=performance.ai_tile_size, enabled=ai.inference_enabled,
            )
        self.refresh()

    def refresh(self) -> None:
        w = self.window
        if not hasattr(w, "neural_edge_view"):
            return
        controller = self.controller
        document = controller.document if controller is not None else None
        w.neural_edge_view.set_document(
            document.source_path if document is not None else None,
            document.current if document is not None else None,
        )
        if w.neural_edge_runtime is None:
            w.neural_edge_view.set_model_status(False, "RUNTIME NOT CONFIGURED")
            return
        if not w.settings.ai.inference_enabled:
            w.neural_edge_view.set_model_status(False, "DISABLED IN SETTINGS")
            return
        coordinator = self.coordinator
        if coordinator is not None:
            if not coordinator.model_status[0] and not coordinator.preparing:
                # A repaired/reinstalled artifact may keep the same settings.
                coordinator.configure(
                    w.settings.ai.model_sha256,
                    threads=w.settings.performance.ai_threads,
                    tile_size=w.settings.performance.ai_tile_size,
                    enabled=True, force=True,
                )
            self.model_status_changed(*coordinator.model_status)

    def model_status_changed(self, available: bool, message: str) -> None:
        w = self.window
        w.neural_edge_view.set_model_status(available, message)
        digest = w.settings.ai.model_sha256
        if available and digest and digest != self._defaults_sha256:
            runtime = getattr(w.neural_edge_coordinator, "runtime", None)
            # Cached by the runtime while preparing on a worker (no hashing on the GUI).
            table = getattr(runtime, "preset_table", lambda _digest: None)(digest)
            w.neural_edge_view.set_preset_table(table)
            w.neural_edge_view.set_defaults(NeuralEdgeParameters.preset("balanced", table))
            self._defaults_sha256 = digest

    def _request(self, kind: str, parameters: object, status: str) -> None:
        w = self.window
        if w.edit_coordinator is not None and w.edit_coordinator.busy:
            return
        if w.reconstruction_coordinator is not None and w.reconstruction_coordinator.busy:
            self.failed("Wait for Neural Reconstruction to finish")
            return
        if not isinstance(parameters, NeuralEdgeParameters):
            return
        coordinator = self.coordinator
        if coordinator is None or not coordinator.request(kind, parameters):
            if coordinator is None:
                self.failed("Neural Edge runtime is not configured")
            return
        w.status.show(MessageCatalog.APPLY, self.context(status))

    def preview_requested(self, parameters: object) -> None:
        self._request("preview", parameters, "Generating full-resolution preview...")

    def apply_requested(self, parameters: object) -> None:
        self._request("apply", parameters, "Applying at original resolution...")

    def cancel_requested(self) -> None:
        if self.coordinator is not None:
            self.coordinator.cancel()

    def preview_ready(self, image: ImageArray) -> None:
        w = self.window
        metadata = self.coordinator.preview_metadata if self.coordinator is not None else None
        w.neural_edge_view.show_preview(image, metadata)
        w.status.show(MessageCatalog.PREVIEW, self.context("Preview ready"))

    def commit_succeeded(self, document: ImageDocument, operation: EditOperation) -> None:
        w = self.window
        w.neural_edge_view.set_document(document.source_path, document.current)
        w._show_page("editor")
        w.editor.commit_succeeded(document, operation)

    def failed(self, error: str) -> None:
        w = self.window
        w.neural_edge_view.show_error(error)
        w.status.show(_failure_level(error), self.context(error))

    def busy_changed(self, busy: bool) -> None:
        self.window.neural_edge_view.set_busy(busy)
        self.window._sync_history_actions()


class ReconstructionPresenter(ShellPart):
    @property
    def coordinator(self):
        return self.window.reconstruction_coordinator

    def connect(self, view) -> None:
        w = self.window
        view.open_requested.connect(w.documents.choose_image)
        view.model_requested.connect(self.model_requested)
        view.preview_requested.connect(self.preview_requested)
        view.apply_requested.connect(self.apply_requested)
        view.cancel_requested.connect(self.cancel_requested)
        view.undo_requested.connect(lambda: w.editor.request_history("undo", from_button=True))
        view.redo_requested.connect(lambda: w.editor.request_history("redo", from_button=True))
        view.return_requested.connect(lambda: w._request_page("editor"))

    def connect_coordinator(self, coordinator) -> None:
        coordinator.model_status_changed.connect(self.window.reconstruction_view.set_model_status)
        coordinator.preview_ready.connect(self.preview_ready)
        coordinator.commit_succeeded.connect(self.commit_succeeded)
        coordinator.failed.connect(self.failed)
        coordinator.busy_changed.connect(self.busy_changed)

    def sync_settings(self, settings: object) -> None:
        coordinator = self.coordinator
        if coordinator is None:
            return
        limit = settings.ai.text_token_limit
        coordinator.configure_token_limit(limit)
        coordinator.threads = settings.performance.ai_threads
        self.window.reconstruction_view.set_token_limit(limit)

    def refresh(self) -> None:
        controller = self.controller
        document = controller.document if controller is not None else None
        self.window.reconstruction_view.set_document(
            document.source_path if document is not None else None,
            document.current if document is not None else None,
        )

    def model_requested(self, model_id: object) -> None:
        if self.coordinator is None:
            self.failed("Open an image in the editor first")
            return
        self.coordinator.select_model(model_id if isinstance(model_id, str) else None)

    def _blocked(self) -> bool:
        w = self.window
        if w.edit_coordinator is not None and w.edit_coordinator.busy:
            return True
        if w.neural_edge_coordinator is not None and w.neural_edge_coordinator.busy:
            self.failed("Wait for Neural Edge to finish")
            return True
        return False

    def preview_requested(self, prompt: str) -> None:
        coordinator = self.coordinator
        if self._blocked() or coordinator is None or not coordinator.request("preview", prompt):
            return
        if not coordinator.busy:  # A matching preview was reused synchronously.
            return
        self.window.status.show(MessageCatalog.APPLY, self.page_context("Running full-frame preview..."))

    def apply_requested(self, prompt: str) -> None:
        coordinator = self.coordinator
        if self._blocked() or coordinator is None or not coordinator.request("apply", prompt):
            return
        if self.window._current_page != "reconstruction":
            return  # A ready preview may have committed synchronously.
        self.window.status.show(MessageCatalog.APPLY, self.page_context("Processing reconstruction..."))

    def cancel_requested(self) -> None:
        if self.coordinator is not None:
            self.coordinator.cancel()

    def preview_ready(self, image: ImageArray, metadata: dict) -> None:
        self.window.reconstruction_view.show_preview(image, metadata)
        self.window.status.show(MessageCatalog.PREVIEW, self.page_context("Preview ready"))

    def commit_succeeded(self, document: ImageDocument, operation: EditOperation, before: ImageArray) -> None:
        w = self.window
        w.reconstruction_view.set_document(document.source_path, document.current)
        w.reconstruction_view.set_history_pair(before, document.current)
        w.editor.commit_succeeded(document, operation)
        w.status.context(self.page_context("Reconstruction applied"))

    def failed(self, error: str) -> None:
        self.window.reconstruction_view.show_error(error)
        self.window.status.show(_failure_level(error), self.page_context(error))

    def busy_changed(self, busy: bool) -> None:
        self.window.reconstruction_view.set_busy(busy)
        self.window._sync_history_actions()
