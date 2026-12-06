"""Opening images: file dialog, asynchronous load, and fan-out to every page."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from kernelft.application.document import ImageDocument
from kernelft.ui.messages import MessageCatalog

from .base import ShellPart

IMAGE_FILTER = "Images (*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff);;All files (*)"


class DocumentLifecycle(ShellPart):
    def connect_coordinator(self, coordinator) -> None:
        coordinator.document_loaded.connect(self.present_document)
        coordinator.load_failed.connect(self.present_load_error)

    def choose_image(self) -> None:
        w = self.window
        initial = self._initial_folder()
        selected, _filter = QFileDialog.getOpenFileName(w, "Open image", str(initial), IMAGE_FILTER)
        if not selected:
            return
        self._remember_folder(Path(selected).parent)
        self.request_load(Path(selected))

    def _initial_folder(self) -> Path:
        settings = self.window.settings
        if settings.general.remember_last_folders:
            stored = settings.extra.get("last_open_dir")
            candidate = Path(str(stored)) if stored else None
            if candidate is not None and candidate.is_dir():
                return candidate
        return Path.cwd()

    def _remember_folder(self, folder: Path) -> None:
        w = self.window
        if not w.settings.general.remember_last_folders:
            return
        extra = dict(w.settings.extra)
        extra["last_open_dir"] = str(folder)
        updated = replace(w.settings, extra=extra)
        try:
            w.settings_service.repository.save(updated)
        except OSError:
            return
        w.settings_service.current = updated
        w.settings = updated

    def show_loading(self, path: Path) -> None:
        w = self.window
        if w.edit_coordinator is not None:
            w.edit_coordinator.cancel_all()
        w.editor_preview.set_loading(path)
        if hasattr(w, "neural_edge_view"):
            w.neural_edge_view.show_error(f"Loading {path.name}...")
        w.status.show(
            MessageCatalog.LOAD, f"| MODE {w._current_page.upper()} | LOADING {path.name} | HISTORY --"
        )

    def request_load(self, path: Path) -> bool:
        """Queue interactive decoding without blocking the Qt event loop."""
        w = self.window
        if w.load_coordinator is None:
            return False
        self.show_loading(path)
        w.load_coordinator.load(path)
        return True

    def load_path(self, path: Path) -> bool:
        """Synchronous load/display seam for tests and screenshot composition."""
        controller = self.controller
        if controller is None:
            return False
        self.show_loading(path)
        try:
            document = controller.load_path(path)
        except Exception as exc:
            self.present_load_error(path, f"{type(exc).__name__}: {exc}")
            return False
        self.window._present_document(path, document)
        return True

    def present_document(self, path: Path, document: ImageDocument) -> None:
        w = self.window
        if w.edit_coordinator is not None:
            w.edit_coordinator.cancel_all()
        w.editor_preview.show_image(path, document.current)
        if hasattr(w, "neural_edge_view"):
            w.neural_edge_view.set_document(path, document.current)
        if hasattr(w, "reconstruction_view"):
            w.reconstruction_view.set_document(path, document.current)
            w.reconstruction_view.clear_history_pair()
        w._displayed_image = document.current.copy()
        w.editor.reset_tone_retention()
        w.editor_preview.set_selection_enabled(False)
        w.editor_preview.clear_overlay()
        w.workspace_panel.set_title("EDITOR PREVIEW")
        controller = self.controller
        if w.editor_inspector is not None and controller is not None:
            w.editor_inspector.sync_from_controller(controller)
            w.editor_inspector.set_document_available(True)
            w.editor_inspector.set_mode("editor")
        w.status.show(MessageCatalog.OK, self.page_context())
        w._sync_history_actions()

    def present_load_error(self, path: Path, error: str) -> None:
        w = self.window
        w.editor_preview.show_error(path)
        if hasattr(w, "neural_edge_view"):
            w.neural_edge_view.show_error(error)
        if hasattr(w, "reconstruction_view"):
            w.reconstruction_view.show_error(error)
        w.status.show(MessageCatalog.ERROR, self.page_context(MessageCatalog.single_line(error)))
