"""Getting images out: export to disk and save to the managed gallery."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from kernelft.application.image_export import ExportRequest
from kernelft.domain.models import ImageFormat
from kernelft.domain.protocols import ImageArray
from kernelft.ui.messages import MessageCatalog
from kernelft.ui.qt.views import SaveGalleryDialog

from .base import ShellPart

EXPORT_FILTERS = "PNG (*.png);;JPEG (*.jpg *.jpeg);;WebP (*.webp)"


def export_path(value: str, selected_filter: str) -> Path:
    """Add the extension implied by the chosen dialog filter when the user typed none."""
    path = Path(value)
    if not path.suffix:
        extension = (
            ".jpg" if selected_filter.startswith("JPEG")
            else ".webp" if selected_filter.startswith("WebP")
            else ".png"
        )
        path = path.with_suffix(extension)
    return path


class ExportFlow(ShellPart):
    def connect_coordinators(self) -> None:
        w = self.window
        w.export_coordinator.completed.connect(self.completed)
        w.export_coordinator.busy_changed.connect(lambda _busy: self.sync_actions())
        if w.gallery_save_coordinator is not None:
            w.gallery_save_coordinator.saved.connect(self.gallery_saved)
            w.gallery_save_coordinator.failed.connect(self.gallery_save_failed)
            w.gallery_save_coordinator.busy_changed.connect(self.gallery_save_busy)

    def displayed_or_current(self) -> ImageArray | None:
        controller = self.controller
        document = controller.document if controller is not None else None
        if document is None:
            return None
        displayed = self.window._displayed_image
        return displayed if displayed is not None else document.current

    # Export ---------------------------------------------------------------

    def sync_actions(self) -> None:
        w = self.window
        controller = self.controller
        available = controller is not None and controller.document is not None
        busy = w.export_coordinator.busy or (w.edit_coordinator is not None and w.edit_coordinator.busy)
        if hasattr(w, "editor_preview"):
            w.editor_preview.export_button.setEnabled(available and not busy)
        if hasattr(w, "export_action"):
            page = w._current_page
            w.export_action.setEnabled(not busy and (available if page == "editor" else page == "gallery"))

    def export_current(self) -> None:
        w = self.window
        if w.export_coordinator.busy:
            return
        if w._current_page == "gallery":
            w.gallery_view.export_selected()
        elif w._current_page == "editor" and self.controller is not None:
            image = self.displayed_or_current()
            if image is not None and not w.edit_coordinator.busy:
                self.choose_export(image, "KernelFT-export.png")

    def export_gallery_item(self, item) -> None:
        if not self.window.export_coordinator.busy:
            self.choose_export(item.file_path, "KernelFT-export" + item.image_format.extension)

    def choose_export(self, source, filename: str) -> None:
        w = self.window
        value, selected_filter = QFileDialog.getSaveFileName(
            w, "Export displayed image", filename, EXPORT_FILTERS,
            options=QFileDialog.Option.DontConfirmOverwrite,
        )
        if not value:
            return
        path = export_path(value, selected_filter)
        try:
            image_format = ImageFormat.from_path(path)
            managed = getattr(w.gallery_service, "gallery_dir", None)
            if managed is not None and path.resolve().is_relative_to(Path(managed).resolve()):
                raise ValueError("Choose an export folder outside the managed gallery")
        except ValueError as exc:
            self.completed(None, str(exc))
            return
        overwrite = path.exists()
        if overwrite and not self._confirm_replace(path):
            return
        if w.export_coordinator.save(source, ExportRequest(path, image_format, overwrite)):
            w.status.show(MessageCatalog.INFO, self.page_context("Exporting image..."))

    def _confirm_replace(self, path: Path) -> bool:
        from kernelft.ui.qt.views.settings_view import SettingsDecisionDialog

        dialog = SettingsDecisionDialog(
            "Replace file", f"Replace {path}?", (("CANCEL", "cancel"), ("REPLACE", "replace")), self.window
        )
        dialog.exec()
        return dialog.choice == "replace"

    def completed(self, path, error) -> None:
        self.window.status.show(
            MessageCatalog.ERROR if error else MessageCatalog.OK,
            self.page_context(f"Export failed: {error}" if error else f"Exported: {path}"),
        )

    # Gallery save -----------------------------------------------------------

    def save_editor_to_gallery(self) -> None:
        w = self.window
        if w._current_page != "editor" or self.controller is None:
            return
        image = self.displayed_or_current()
        if image is None:
            w.editor.present_warning("Upload or open an image first.")
            return
        w._open_save_dialog(image)

    def open_save_dialog(self, image: ImageArray) -> None:
        w = self.window
        if w.gallery_save_coordinator is None:
            w.editor.present_warning("Gallery service unavailable")
            return
        try:
            default_format = ImageFormat(w.settings.general.default_gallery_format)
        except ValueError:
            default_format = ImageFormat.PNG
        dialog = SaveGalleryDialog(w, default_format=default_format)
        if dialog.exec() != dialog.DialogCode.Accepted or dialog.save_request is None:
            w.status.context(self.history_context("Gallery save cancelled"))
            return
        if not w.gallery_save_coordinator.save(image, dialog.save_request):
            w.editor.present_warning("Gallery save already in progress")
            return
        w.status.show(MessageCatalog.APPLY, self.history_context("Saving to gallery..."))

    def gallery_saved(self, item: object) -> None:
        name = getattr(item, "display_name", "image")
        self.window.status.show(MessageCatalog.OK, self.history_context(f"Saved {name}"))

    def gallery_save_failed(self, error: str) -> None:
        self.window.editor.present_error(f"Gallery save failed: {error}")

    def gallery_save_busy(self, busy: bool) -> None:
        w = self.window
        if w.editor_inspector is not None:
            w.editor_inspector.set_save_available(not busy and w.gallery_service is not None)
