"""Native Qt inspector pages for editor, zone, and kernel drafts."""

from __future__ import annotations

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLayout,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..widgets.wrapping_layout import WrappingLayout
from ..controllers import QtDocumentController
from ..visual_system import AsciiComboBox, AsciiPanel
from ..widgets import (
    AsciiActionButton,
    AsciiFilterControls,
    AsciiToneControls,
)
from .kernel_editor import KernelEditorPane
from .zone_editor import ZoneEditorPane, ZoneEditorScroll


class EditorInspectorPane(QWidget):
    """Compose native controls without owning processing or document state."""

    mode_changed = Signal(str)
    filter_changed = Signal(str)
    filter_parameter_changed = Signal(str, object)
    reset_filter_requested = Signal()
    tone_parameter_changed = Signal(str, object)
    apply_filter_requested = Signal()
    apply_tone_requested = Signal()
    discard_tone_requested = Signal()
    tone_retention_changed = Signal(bool)
    save_gallery_requested = Signal()
    zone_mode_changed = Signal(str)
    zone_custom_size_requested = Signal(int)
    zone_filter_changed = Signal(str)
    zone_filter_parameter_changed = Signal(str, object)
    zone_reset_filter_requested = Signal()
    zone_clear_requested = Signal()
    zone_select_all_requested = Signal()
    zone_invert_requested = Signal()
    zone_grid_visibility_changed = Signal(bool)
    apply_zone_requested = Signal(bool)
    kernel_size_changed = Signal(int)
    kernel_preset_changed = Signal(str)
    kernel_cell_changed = Signal(int, int, object)
    kernel_cell_selected = Signal(int, int)
    kernel_parameter_changed = Signal(str, object)
    apply_kernel_requested = Signal(bool)

    def __init__(self, controller: QtDocumentController, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("editor-inspector-pane")
        self.setProperty("role", "editor-inspector-pane")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(16)

        self.mode_selector = AsciiComboBox(object_name="inspector-mode-selector")
        self.mode_selector.setAccessibleName("Inspector mode")
        self.mode_selector.setMinimumHeight(36)
        for key, title in (("editor", "EDITOR"), ("zone", "ZONES"), ("kernel", "KERNEL")):
            self.mode_selector.addItem(title, key)
        layout.addWidget(self.mode_selector)

        self.pages = QStackedWidget()
        self.pages.setObjectName("inspector-pages")
        self.pages.setProperty("role", "technical-stack")
        self.editor_page = self._build_editor_page(controller)
        self.pages.addWidget(self.editor_page)

        self.zone_editor = ZoneEditorPane(controller)
        self.zone_editor.mode_changed.connect(self.zone_mode_changed)
        self.zone_editor.custom_size_requested.connect(self.zone_custom_size_requested)
        self.zone_editor.filter_changed.connect(self.zone_filter_changed)
        self.zone_editor.filter_parameter_changed.connect(self.zone_filter_parameter_changed)
        self.zone_editor.reset_filter_requested.connect(self.zone_reset_filter_requested)
        self.zone_editor.clear_requested.connect(self.zone_clear_requested)
        self.zone_editor.select_all_requested.connect(self.zone_select_all_requested)
        self.zone_editor.invert_requested.connect(self.zone_invert_requested)
        self.zone_editor.grid_visibility_changed.connect(
            self.zone_grid_visibility_changed
        )
        self.zone_editor.apply_requested.connect(self.apply_zone_requested)
        self.zone_scroll = ZoneEditorScroll(self.zone_editor)
        self.pages.addWidget(self.zone_scroll)

        self.kernel_editor = KernelEditorPane(controller)
        self.kernel_editor.matrix_size_changed.connect(self.kernel_size_changed)
        self.kernel_editor.preset_changed.connect(self.kernel_preset_changed)
        self.kernel_editor.cell_changed.connect(self.kernel_cell_changed)
        self.kernel_editor.cell_selected.connect(self.kernel_cell_selected)
        self.kernel_editor.parameter_changed.connect(self.kernel_parameter_changed)
        self.kernel_editor.apply_requested.connect(self.apply_kernel_requested)
        self.kernel_scroll = QScrollArea()
        self.kernel_scroll.setObjectName("kernel-scroll")
        self.kernel_scroll.setProperty("role", "technical-scroll")
        self.kernel_scroll.setWidgetResizable(True)
        self.kernel_scroll.setFrameStyle(0)
        self.kernel_scroll.setHorizontalScrollBarPolicy(
            self.kernel_scroll.horizontalScrollBarPolicy().ScrollBarAlwaysOff
        )
        # Hide the oversized handle when all kernel controls already fit. Qt
        # still allocates a gutter whenever scrolling is actually needed.
        self.kernel_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.kernel_scroll.setWidget(self.kernel_editor)
        self.pages.addWidget(self.kernel_scroll)
        layout.addWidget(self.pages, 1)
        self.mode_selector.currentIndexChanged.connect(lambda _index: self.set_mode(self.mode_selector.currentData()))

        self._document_available = False
        self._busy = False
        self._save_available = False
        self._sync_enabled()

    def _build_editor_page(self, controller: QtDocumentController) -> QWidget:
        scroll = QScrollArea()
        scroll.setObjectName("inspector-scroll")
        scroll.setProperty("role", "technical-scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameStyle(0)
        scroll.setHorizontalScrollBarPolicy(
            scroll.horizontalScrollBarPolicy().ScrollBarAlwaysOff
        )
        self.scroll = scroll

        content = QWidget()
        content.setObjectName("inspector-scroll-content")
        content.setProperty("role", "inspector-scroll-content")
        content.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        content_layout = QVBoxLayout(content)
        # Filters vary in parameter count. Preserve their complete size hint and
        # let the inspector scroll instead of compressing adjacent controls.
        content_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        content_layout.setContentsMargins(4, 0, 4, 8)
        content_layout.setSpacing(12)

        self.filter_panel = AsciiPanel("FILTER", object_name="filter-section", body_name="filter-group-body")
        self.filter_panel.body_layout.setContentsMargins(12, 8, 12, 12)
        self.filter_panel.body_layout.setSpacing(10)
        content_layout.addWidget(self.filter_panel)
        self.filter_controls = AsciiFilterControls(
            controller.enabled_filter_specs("editor"), controller.filter_values,
            controller.selected_filter_for("editor"),
            show_parameters=controller.parameters_visible("editor"),
        )
        self.filter_controls.filter_changed.connect(self.filter_changed)
        self.filter_controls.parameter_changed.connect(self.filter_parameter_changed)
        self.filter_controls.reset_requested.connect(self.reset_filter_requested)
        self.filter_panel.body_layout.addWidget(self.filter_controls)

        self.apply_filter_button = AsciiActionButton("APPLY FILTER", object_name="apply-filter")
        self.apply_filter_button.setProperty("primary", True)
        self.apply_filter_button.clicked.connect(self.apply_filter_requested)
        self.filter_panel.body_layout.addWidget(self.apply_filter_button)

        self.tone_panel = AsciiPanel("RGB AND TONE", object_name="tone-section", body_name="tone-group-body")
        self.tone_panel.body_layout.setContentsMargins(12, 8, 12, 12)
        self.tone_panel.body_layout.setSpacing(10)
        content_layout.addWidget(self.tone_panel)
        self.tone_controls = AsciiToneControls(controller.tone_values)
        self.tone_controls.parameter_changed.connect(self.tone_parameter_changed)
        self.tone_panel.body_layout.addWidget(self.tone_controls)

        action_row = QWidget()
        action_row.setProperty("role", "inspector-action-row")
        action_layout = WrappingLayout(action_row, centered=True)
        action_layout.setContentsMargins(0, 6, 0, 0)
        action_layout.setSpacing(18)
        self.apply_tone_button = AsciiActionButton("APPLY CHANGES", object_name="apply-tone")
        self.apply_tone_button.setProperty("primary", True)
        self.apply_tone_button.clicked.connect(self.apply_tone_requested)
        self.discard_tone_button = AsciiActionButton("DISCARD", object_name="discard-tone")
        self.discard_tone_button.clicked.connect(self.discard_tone_requested)
        action_layout.addWidget(self.apply_tone_button)
        action_layout.addWidget(self.discard_tone_button)
        self.tone_panel.body_layout.addWidget(action_row)

        preference_row = QWidget()
        preference_row.setObjectName("editor-preference-row")
        preference_row.setProperty("role", "inspector-action-row")
        preference_layout = QHBoxLayout(preference_row)
        preference_layout.setContentsMargins(0, 2, 0, 0)
        preference_layout.setSpacing(4)
        self.keep_tone_button = AsciiActionButton(
            "KEEP RGB/TONE: OFF", object_name="keep-tone-parameters"
        )
        self.keep_tone_button.setProperty("role", "ascii-toggle")
        self.keep_tone_button.setCheckable(True)
        self.keep_tone_button.toggled.connect(self._keep_tone_toggled)
        preference_layout.addWidget(self.keep_tone_button, 1)
        content_layout.addWidget(preference_row)

        self.save_gallery_button = AsciiActionButton(
            "SAVE TO GALLERY", object_name="save-editor-gallery"
        )
        self.save_gallery_button.setProperty("primary", True)
        self.save_gallery_button.clicked.connect(self.save_gallery_requested)
        content_layout.addWidget(self.save_gallery_button)

        self.error_label = QLabel()
        self.error_label.setObjectName("inspector-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        content_layout.addWidget(self.error_label)
        content_layout.addStretch(1)
        scroll.setWidget(content)
        return scroll

    def _keep_tone_toggled(self, checked: bool) -> None:
        state = "ON" if checked else "OFF"
        self.keep_tone_button.setText(f"[ KEEP RGB/TONE: {state} ]")
        self.keep_tone_button.setProperty("active", bool(checked))
        self.keep_tone_button.style().unpolish(self.keep_tone_button)
        self.keep_tone_button.style().polish(self.keep_tone_button)
        self.tone_retention_changed.emit(bool(checked))

    @property
    def keep_tone_parameters(self) -> bool:
        return self.keep_tone_button.isChecked()

    def set_mode(self, mode: str) -> None:
        indexes = {"editor": 0, "zone": 1, "kernel": 2}
        if mode not in indexes or (mode == "zone" and not self._document_available):
            return
        self.pages.setCurrentIndex(indexes[mode])
        blocker = QSignalBlocker(self.mode_selector)
        self.mode_selector.setCurrentIndex(indexes[mode])
        del blocker
        self.mode_changed.emit(mode)

    @property
    def mode(self) -> str:
        return ("editor", "zone", "kernel")[self.pages.currentIndex()]

    def set_document_available(self, available: bool) -> None:
        self._document_available = available
        self.zone_editor.set_document_available(available)
        self.kernel_editor.set_document_available(available)
        self._sync_enabled()

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.zone_editor.set_busy(busy)
        self.kernel_editor.set_busy(busy)
        self._sync_enabled()

    def set_save_available(self, available: bool) -> None:
        self._save_available = bool(available)
        self.zone_editor.set_save_available(available)
        self.kernel_editor.set_save_available(available)
        self._sync_enabled()

    def _sync_enabled(self) -> None:
        actions_enabled = self._document_available and not self._busy
        self.apply_filter_button.setEnabled(actions_enabled and self.filter_controls.selector.count() > 0)
        self.apply_tone_button.setEnabled(actions_enabled)
        self.discard_tone_button.setEnabled(actions_enabled)
        self.save_gallery_button.setEnabled(actions_enabled and self._save_available)
        self.keep_tone_button.setEnabled(self._document_available and not self._busy)
        self.filter_controls.setEnabled(not self._busy)
        self.mode_selector.setEnabled(not self._busy)
        for index in (1, 2):
            self.mode_selector.model().item(index).setEnabled(self._document_available)

    def sync_from_controller(self, controller: QtDocumentController) -> None:
        self.filter_controls.set_selected(controller.selected_filter_for("editor"))
        self.filter_controls.sync_current()
        self.tone_controls.sync_values()
        self.zone_editor.sync_from_controller(controller)
        self.kernel_editor.sync_from_controller(controller)
        self.clear_error()

    def apply_filter_settings(self, controller: QtDocumentController) -> None:
        self.filter_controls.set_available(
            controller.enabled_filter_specs("editor"), controller.selected_filter_for("editor"),
            show_parameters=controller.parameters_visible("editor"),
        )
        self.zone_editor.filter_controls.set_available(
            controller.enabled_filter_specs("zone"), controller.selected_filter_for("zone"),
            show_parameters=controller.parameters_visible("zone"),
        )
        self.kernel_editor.set_available_presets(
            controller.enabled_kernel_presets, controller.selected_preset
        )
        self.kernel_editor.set_parameters_visible(controller.parameters_visible("kernel"))
        self._sync_enabled()
        self.zone_editor._sync_enabled()

    def show_error(self, text: str) -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))
        self.zone_editor.show_error(text)
        self.kernel_editor.show_error(text)

    def clear_error(self) -> None:
        self.show_error("")
        self.filter_controls.set_error()


__all__ = ["EditorInspectorPane"]
