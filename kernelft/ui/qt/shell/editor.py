"""Editor page workflow: filter, tone and kernel drafts, previews, commits and history."""

from __future__ import annotations

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import (
    CompositeOperation, EditOperation, KernelOperation, MaskFilterOperation,
    ToneOperation, ZoneFilterOperation,
)
from kernelft.domain.protocols import ImageArray
from kernelft.ui.messages import MessageCatalog

from .base import ShellPart

_WORKSPACE_TITLES = {
    "editor": "EDITOR PREVIEW",
    "zone": "ZONE SELECT PREVIEW",
    "kernel": "KERNEL EDITOR PREVIEW",
}


def operation_contains_tone(operation: EditOperation) -> bool:
    if isinstance(operation, ToneOperation):
        return True
    if isinstance(operation, CompositeOperation):
        return any(operation_contains_tone(child) for child in operation.operations)
    return False


class EditorWorkflow(ShellPart):
    def __init__(self, window) -> None:
        super().__init__(window)
        # "Keep RGB/tone" retention across commits.
        self.keep_tone_parameters = False
        self.retained_tone_values: dict[str, float] | None = None
        self.tone_values_for_commit: dict[str, float] | None = None
        # Kernel/zone "Apply + Save" opens the gallery dialog once the commit lands.
        self.save_kernel_after_commit = False
        self.save_zone_after_commit = False

    def connect_inspector(self, inspector) -> None:
        w = self.window
        zone = w.zone
        inspector.filter_changed.connect(self.filter_changed)
        inspector.filter_parameter_changed.connect(self.filter_parameter_changed)
        inspector.reset_filter_requested.connect(self.reset_filter_parameters)
        inspector.tone_parameter_changed.connect(self.tone_parameter_changed)
        inspector.apply_filter_requested.connect(self.apply_filter)
        inspector.apply_tone_requested.connect(self.apply_tone)
        inspector.discard_tone_requested.connect(self.discard_tone)
        inspector.tone_retention_changed.connect(self.tone_retention_changed)
        inspector.save_gallery_requested.connect(w.export.save_editor_to_gallery)
        inspector.mode_changed.connect(w._mode_changed)
        inspector.kernel_size_changed.connect(self.kernel_size_changed)
        inspector.kernel_preset_changed.connect(self.kernel_preset_changed)
        inspector.kernel_cell_changed.connect(self.kernel_cell_changed)
        inspector.kernel_cell_selected.connect(self.kernel_cell_selected)
        inspector.kernel_parameter_changed.connect(self.kernel_parameter_changed)
        inspector.apply_kernel_requested.connect(self.apply_kernel)
        inspector.zone_mode_changed.connect(zone.set_mode)
        inspector.zone_custom_size_requested.connect(zone.set_custom_size)
        inspector.zone_filter_changed.connect(self.filter_changed)
        inspector.zone_filter_parameter_changed.connect(self.filter_parameter_changed)
        inspector.zone_reset_filter_requested.connect(self.reset_filter_parameters)
        inspector.zone_clear_requested.connect(lambda: zone.selection_action("clear"))
        inspector.zone_select_all_requested.connect(lambda: zone.selection_action("all"))
        inspector.zone_invert_requested.connect(lambda: zone.selection_action("invert"))
        inspector.zone_grid_visibility_changed.connect(zone.set_grid_visible)
        inspector.apply_zone_requested.connect(self.apply_zone)
        inspector.kernel_editor.zone_requested.connect(lambda: inspector.set_mode("zone"))
        inspector.zone_editor.kernel_requested.connect(lambda: inspector.set_mode("kernel"))

    def connect_coordinator(self, coordinator) -> None:
        coordinator.preview_ready.connect(self.present_preview)
        coordinator.preview_failed.connect(self.present_error)
        coordinator.commit_started.connect(self.commit_started)
        coordinator.commit_succeeded.connect(self.commit_succeeded)
        coordinator.commit_failed.connect(self.present_error)
        coordinator.history_started.connect(self.history_started)
        coordinator.history_succeeded.connect(self.history_succeeded)
        coordinator.history_failed.connect(self.present_error)
        coordinator.busy_changed.connect(self.busy_changed)

    def reset_tone_retention(self) -> None:
        self.retained_tone_values = None
        self.tone_values_for_commit = None

    # Previews ---------------------------------------------------------------

    def schedule_pending_preview(self) -> None:
        w = self.window
        controller = self.controller
        if controller is None:
            return
        # Refresh selection once, even if a draft cannot produce a preview.
        w._update_zone_overlay()
        if w.edit_coordinator is None:
            return
        try:
            operation = controller.pending_preview_operation()
        except Exception as exc:
            self.present_error(f"{type(exc).__name__}: {exc}")
            return
        if operation is None:
            document = controller.document
            if document is not None:
                w.editor_preview.show_committed(document.current)
                w.status.context(self.history_context())
            return
        w.edit_coordinator.schedule_preview(operation)

    def present_preview(self, operation: EditOperation, image: ImageArray) -> None:
        w = self.window
        w.editor_preview.show_preview(image)
        w._displayed_image = image.copy()
        w._update_zone_overlay()
        w.status.show(MessageCatalog.PREVIEW, self.history_context(operation.label))

    # Filter, tone and kernel drafts ----------------------------------------

    def _run(self, change, on_error=None) -> bool:
        """Apply a controller change; report ValueError through the editor."""
        try:
            change()
        except ValueError as exc:
            if on_error is not None:
                on_error(str(exc))
            self.present_error(str(exc))
            return False
        return True

    def filter_changed(self, name: str) -> None:
        controller = self.controller
        if controller is None or not self._run(lambda: controller.set_filter(name)):
            return
        inspector = self.window.editor_inspector
        if inspector is not None:
            controls = (
                inspector.zone_editor.filter_controls
                if controller.active_mode == "zone"
                else inspector.filter_controls
            )
            controls.set_selected(controller.selected_filter)
            controls.sync_current()
            inspector.clear_error()
        self.schedule_pending_preview()

    def _both_filter_controls(self):
        inspector = self.window.editor_inspector
        if inspector is None:
            return ()
        return (inspector.filter_controls, inspector.zone_editor.filter_controls)

    def filter_parameter_changed(self, key: str, value: object) -> None:
        controller = self.controller
        if controller is None:
            return

        def show_inline(message: str) -> None:
            for controls in self._both_filter_controls():
                controls.set_error(message)
                controls.sync_current()

        if not self._run(lambda: controller.set_filter_parameter(key, value), show_inline):
            return
        for controls in self._both_filter_controls():
            controls.set_error()
            controls.sync_current()
        self.schedule_pending_preview()

    def reset_filter_parameters(self) -> None:
        controller = self.controller
        if controller is None or not self._run(controller.reset_filter_parameters):
            return
        for controls in self._both_filter_controls():
            controls.sync_current()
            controls.set_error()
        self.schedule_pending_preview()

    def tone_parameter_changed(self, key: str, value: object) -> None:
        controller = self.controller
        if controller is None:
            return
        inspector = self.window.editor_inspector

        def change() -> None:
            if self.keep_tone_parameters and self.retained_tone_values is not None and not controller.tone_dirty:
                controller.seed_tone_values(self.retained_tone_values)
            controller.set_tone_value(key, value)

        def resync(_message: str) -> None:
            if inspector is not None:
                inspector.tone_controls.sync_values()

        if not self._run(change, resync):
            return
        if inspector is not None:
            inspector.clear_error()
            inspector.tone_controls.sync_values()
        self.schedule_pending_preview()

    def tone_retention_changed(self, enabled: bool) -> None:
        controller = self.controller
        self.keep_tone_parameters = bool(enabled)
        if enabled and controller is not None:
            self.retained_tone_values = dict(controller.tone_values)
        elif not enabled:
            self.retained_tone_values = None
            inspector = self.window.editor_inspector
            if controller is not None and not controller.tone_dirty and inspector is not None:
                inspector.tone_controls.sync_values()

    def mode_changed(self, mode: str) -> None:
        w = self.window
        controller = self.controller
        if controller is None or not self._run(lambda: controller.set_active_mode(mode)):
            return
        w.editor_preview.set_selection_enabled(mode == "zone")
        w.workspace_panel.set_title(_WORKSPACE_TITLES.get(mode, "EDITOR PREVIEW"))
        inspector = w.editor_inspector
        if inspector is not None:
            inspector.clear_error()
            if mode == "zone":
                inspector.zone_editor.sync_from_controller(controller)
            elif mode == "editor":
                inspector.filter_controls.set_selected(controller.selected_filter_for("editor"))
                inspector.filter_controls.sync_current()
        self.schedule_pending_preview()

    def _kernel_changed(self, change, *, inline_error: bool, resize_editor: bool) -> None:
        controller = self.controller
        if controller is None:
            return
        inspector = self.window.editor_inspector

        def show_inline(message: str) -> None:
            if inline_error and inspector is not None:
                inspector.kernel_editor.show_error(message)

        if not self._run(lambda: change(controller), show_inline):
            return
        if inspector is not None:
            if resize_editor:
                inspector.kernel_editor.set_size(
                    controller.kernel_size, controller.kernel_matrix(), controller.selected_kernel_cell
                )
                inspector.clear_error()
            else:
                inspector.kernel_editor.clear_error()
        self.schedule_pending_preview()

    def kernel_size_changed(self, size: int) -> None:
        self._kernel_changed(lambda c: c.set_kernel_size(size), inline_error=False, resize_editor=True)

    def kernel_preset_changed(self, name: str) -> None:
        self._kernel_changed(lambda c: c.set_kernel_preset(name), inline_error=False, resize_editor=True)

    def kernel_cell_changed(self, row: int, column: int, value: object) -> None:
        self._kernel_changed(
            lambda c: c.set_kernel_cell(row, column, value), inline_error=True, resize_editor=False
        )

    def kernel_parameter_changed(self, key: str, value: object) -> None:
        self._kernel_changed(
            lambda c: c.set_kernel_parameter(key, value), inline_error=True, resize_editor=False
        )

    def kernel_cell_selected(self, row: int, column: int) -> None:
        if self.controller is not None:
            self.controller.selected_kernel_cell = (row, column)

    # Commits ----------------------------------------------------------------

    def _commit_operation(self, build, *, save: bool = False) -> EditOperation | None:
        """Build the operation to commit, or report why it cannot be committed."""
        w = self.window
        controller = self.controller
        if controller is None or w.edit_coordinator is None:
            return None
        if save and w.gallery_service is None:
            self.present_warning("Gallery service unavailable")
            return None
        try:
            return build(controller)
        except ValueError as exc:
            self.present_warning(str(exc))
            return None

    def apply_kernel(self, save: bool = False) -> None:
        operation = self._commit_operation(lambda c: c.kernel_commit_operation(), save=save)
        if operation is None:
            return
        self.save_kernel_after_commit = bool(save)
        if not self.window.edit_coordinator.request_commit(operation):
            self.save_kernel_after_commit = False

    def apply_zone(self, save: bool = False) -> None:
        operation = self._commit_operation(lambda c: c.zone_commit_operation(), save=save)
        if operation is None:
            return
        self.save_zone_after_commit = bool(save)
        if not self.window.edit_coordinator.request_commit(operation):
            self.save_zone_after_commit = False

    def apply_filter(self) -> None:
        operation = self._commit_operation(lambda c: c.filter_commit_operation())
        if operation is not None:
            self.window.edit_coordinator.request_commit(operation)

    def apply_tone(self) -> None:
        operation = self._commit_operation(lambda c: c.tone_commit_operation())
        if operation is None:
            return
        self.tone_values_for_commit = (
            dict(self.controller.tone_values) if self.keep_tone_parameters else None
        )
        if not self.window.edit_coordinator.request_commit(operation):
            self.tone_values_for_commit = None

    def discard_tone(self) -> None:
        w = self.window
        controller = self.controller
        if controller is None or w.edit_coordinator is None:
            return
        w.edit_coordinator.cancel_previews()
        controller.reset_tone()
        if w.editor_inspector is not None:
            w.editor_inspector.tone_controls.sync_values()
            w.editor_inspector.clear_error()
        document = controller.document
        if document is not None:
            w.editor_preview.show_committed(document.current)
            w._displayed_image = document.current.copy()
        w.status.show(MessageCatalog.PREVIEW, self.history_context("RGB and tone discarded"))
        if controller.main_filter_dirty:
            self.schedule_pending_preview()

    def commit_started(self, label: str) -> None:
        self.window.status.show(MessageCatalog.APPLY, self.history_context(f"Applying {label}..."))

    def commit_succeeded(self, document: ImageDocument, operation: EditOperation) -> None:
        w = self.window
        controller = self.controller
        w.editor_preview.show_committed(document.current)
        w._displayed_image = document.current.copy()
        if (
            self.keep_tone_parameters
            and self.tone_values_for_commit is not None
            and operation_contains_tone(operation)
        ):
            self.retained_tone_values = dict(self.tone_values_for_commit)
        if w.editor_inspector is not None and controller is not None:
            w.editor_inspector.sync_from_controller(controller)
            if self.keep_tone_parameters and self.retained_tone_values is not None:
                w.editor_inspector.tone_controls.set_values(self.retained_tone_values)
        self.tone_values_for_commit = None
        w.status.show(MessageCatalog.OK, self.history_context(f"Applied {operation.label}"))
        w._sync_history_actions()
        save_after = (
            isinstance(operation, KernelOperation) and self.save_kernel_after_commit
        ) or (
            isinstance(operation, (ZoneFilterOperation, MaskFilterOperation)) and self.save_zone_after_commit
        )
        self.save_kernel_after_commit = False
        self.save_zone_after_commit = False
        if save_after:
            w._open_save_dialog(document.current)
        elif controller.active_mode == "editor" and controller.main_filter_dirty:
            self.schedule_pending_preview()
        elif controller.active_mode == "zone":
            w._update_zone_overlay()

    # History ----------------------------------------------------------------

    def request_history(self, direction: str, *, from_button: bool = False) -> None:
        w = self.window
        if w._current_page not in {"editor", "reconstruction"} or (not from_button and w._typing_focus()):
            return
        if w.neural_edge_coordinator is not None and w.neural_edge_coordinator.busy:
            return
        if w.reconstruction_coordinator is not None and w.reconstruction_coordinator.busy:
            return
        if w.edit_coordinator is not None:
            w.edit_coordinator.request_history(direction)

    def history_started(self, label: str) -> None:
        w = self.window
        context = (
            self.page_context(f"{label}...")
            if w._current_page == "reconstruction"
            else self.history_context(f"{label}...")
        )
        w.status.show(MessageCatalog.APPLY, context)

    def history_succeeded(self, document: ImageDocument, label: str) -> None:
        w = self.window
        w.editor_preview.show_committed(document.current)
        w._displayed_image = document.current.copy()
        if w.editor_inspector is not None:
            w.editor_inspector.sync_from_controller(self.controller)
        w._update_zone_overlay()
        w._sync_history_actions()
        if w._current_page == "reconstruction":
            w.reconstruction_view.set_document(document.source_path, document.current)
            w.status.show(MessageCatalog.OK, self.page_context(label))
        elif w._current_page == "editor":
            w.status.show(MessageCatalog.OK, self.history_context(label))

    def sync_history_actions(self) -> None:
        w = self.window
        w.export.sync_actions()
        controller = self.controller
        state = controller.document.state if controller is not None and controller.document is not None else None
        busy = w.edit_coordinator.busy if w.edit_coordinator is not None else False
        busy = busy or bool(w.neural_edge_coordinator is not None and w.neural_edge_coordinator.busy)
        busy = busy or bool(w.reconstruction_coordinator is not None and w.reconstruction_coordinator.busy)
        page = w._current_page
        history_page = page in {"editor", "reconstruction"}
        can_undo = bool(history_page and state is not None and state.can_undo and not busy)
        can_redo = bool(history_page and state is not None and state.can_redo and not busy)
        if hasattr(w, "undo_action"):
            w.undo_action.setEnabled(can_undo)
            w.redo_action.setEnabled(can_redo)
        if hasattr(w, "status_bar"):
            w.status_bar.undo_button.setEnabled(can_undo)
            w.status_bar.redo_button.setEnabled(can_redo)
        if hasattr(w, "reconstruction_view"):
            w.reconstruction_view.set_history_actions(
                can_undo and page == "reconstruction", can_redo and page == "reconstruction"
            )

    # Busy state and feedback -------------------------------------------------

    def busy_changed(self, busy: bool) -> None:
        w = self.window
        if w.editor_inspector is not None:
            w.editor_inspector.set_busy(busy)
        w.editor_preview.open_button.setEnabled(not busy and w.load_coordinator is not None)
        w._sync_history_actions()

    def present_warning(self, warning: str) -> None:
        w = self.window
        if w.editor_inspector is not None:
            w.editor_inspector.show_error(warning)
        w.status.show(MessageCatalog.WARN, self.history_context(warning))

    def present_error(self, error: str) -> None:
        w = self.window
        if w.editor_inspector is not None:
            w.editor_inspector.show_error(error)
        controller = self.controller
        if controller is not None and controller.document is not None:
            w.editor_preview.show_committed(controller.document.current)
            w._displayed_image = controller.document.current.copy()
        w.status.show(MessageCatalog.ERROR, self.history_context(error))
