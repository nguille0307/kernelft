"""Zone selection: pointer gestures, selection actions, overlay and grid policy."""

from __future__ import annotations

from .base import ShellPart


def _is_point(value: object) -> bool:
    return isinstance(value, tuple) and len(value) == 2


class ZoneInteraction(ShellPart):
    def __init__(self, window) -> None:
        super().__init__(window)
        self.grid_visible = window.settings.zones.grid_visible
        self.rectangle_start: tuple[int, int] | None = None

    def leave_interaction(self) -> None:
        """Called when another page takes over the preview."""
        preview = self.window.editor_preview
        preview.set_selection_enabled(False)
        self.rectangle_start = None
        preview.set_selection_rect(None)

    def update_overlay(self) -> None:
        preview = self.window.editor_preview
        controller = self.controller
        if (
            controller is None or controller.document is None
            or controller.active_mode != "zone" or not self.grid_visible
        ):
            preview.clear_overlay()
            return
        if controller.zone_mode == "pixel":
            preview.set_overlay(mode="pixel", mask=controller.zone_mask())
        else:
            preview.set_overlay(
                mode="grid", cells=controller.zone_cells(), grid_size=controller.zone_grid_size
            )

    def pointer_event(self, action: str, point: object) -> None:
        controller = self.controller
        if controller is None or controller.active_mode != "zone":
            return
        preview = self.window.editor_preview
        if action == "rectangle-start":
            if _is_point(point):
                self.rectangle_start = (int(point[0]), int(point[1]))
                preview.set_selection_rect((*self.rectangle_start, *self.rectangle_start))
            return
        if action == "rectangle-move":
            if self.rectangle_start is not None and _is_point(point):
                preview.set_selection_rect((*self.rectangle_start, int(point[0]), int(point[1])))
            return
        if action == "rectangle-end":
            start, self.rectangle_start = self.rectangle_start, None
            preview.set_selection_rect(None)
            if start is None or not _is_point(point) or not (_is_point(point[0]) and _is_point(point[1])):
                return
            self._after_selection_change(
                lambda: controller.handle_zone_rectangle(
                    (int(point[0][0]), int(point[0][1])), (int(point[1][0]), int(point[1][1]))
                )
            )
            return
        normalized = point if isinstance(point, tuple) else None
        self._after_selection_change(lambda: controller.handle_zone_pointer(action, normalized))

    def _after_selection_change(self, change) -> None:
        w = self.window
        try:
            changed = change()
        except (TypeError, ValueError, IndexError) as exc:
            w.editor.present_error(str(exc))
            return
        if changed:
            if w.editor_inspector is not None:
                w.editor_inspector.zone_editor.sync_selection(self.controller)
            w.editor.schedule_pending_preview()

    def set_grid_visible(self, visible: bool) -> None:
        self.grid_visible = bool(visible)
        self.window._update_zone_overlay()

    def set_mode(self, mode: str) -> None:
        self._update_policy(lambda controller: controller.set_zone_mode(mode))

    def set_custom_size(self, value: int) -> None:
        self._update_policy(lambda controller: controller.set_custom_grid_size(value), show_inline=True)

    def _update_policy(self, change, *, show_inline: bool = False) -> None:
        w = self.window
        controller = self.controller
        if controller is None:
            return
        try:
            change(controller)
        except ValueError as exc:
            if show_inline and w.editor_inspector is not None:
                w.editor_inspector.zone_editor.show_error(str(exc))
            w.editor.present_error(str(exc))
            return
        if w.editor_inspector is not None:
            editor = w.editor_inspector.zone_editor
            editor.sync_from_controller(controller)
            editor.settle_custom_grid_policy(controller.custom_grid_maximum)
            w.editor_inspector.clear_error()
        w.editor.schedule_pending_preview()

    def selection_action(self, action: str) -> None:
        w = self.window
        controller = self.controller
        if controller is None:
            return
        try:
            changed = {
                "clear": controller.clear_zone_selection,
                "all": controller.select_all_zones,
                "invert": controller.invert_zone_selection,
            }[action]()
        except ValueError as exc:
            w.editor.present_warning(str(exc))
            return
        if w.editor_inspector is not None:
            w.editor_inspector.zone_editor.sync_selection(controller)
            w.editor_inspector.zone_editor.clear_error()
        if changed or action == "invert":
            w.editor.schedule_pending_preview()
        else:
            w._update_zone_overlay()

    def apply_settings(self, settings: object) -> None:
        zones = getattr(settings, "zones", None)
        if zones is None:
            return
        w = self.window
        controller = self.controller
        if controller is not None:
            controller.configure_zone_policy(zones.custom_grid_maximum, zones.custom_grid_default)
        self.grid_visible = bool(zones.grid_visible)
        if w.editor_inspector is not None and controller is not None:
            editor = w.editor_inspector.zone_editor
            editor.set_custom_grid_policy(zones.custom_grid_maximum, controller.custom_grid_size)
            editor.set_grid_visible(zones.grid_visible)
        w._update_zone_overlay()
