"""Independent Neural Edge workspace sharing the active editor document."""

from __future__ import annotations

from pathlib import Path
import json

import numpy as np
from kernelft.application.image_export import validate_export_destination
from PySide6.QtCore import Signal, QSaveFile, QIODevice
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QScrollArea,
    QSpinBox,
    QFileDialog,
    QGraphicsView,
    QWidget,
)

from kernelft.domain.neural_edge import (
    NEURAL_EDGE_INTERPRETATIONS_ENABLED,
    NeuralEdgeParameters,
)

from ..widgets.wrapping_layout import WrappingLayout
from ..visual_system import AsciiComboBox, AsciiPanel
from ..widgets import AsciiActionButton, AsciiElidedLabel, RasterImageView
from ..widgets.raster_image_view import bgr_to_qimage


class _NeuralRasterView(RasterImageView):
    actual_size = False

    def fit_image(self) -> None:
        if not self.actual_size:
            super().fit_image()


class NeuralEdgeView(QWidget):
    open_requested = Signal()
    preview_requested = Signal(object)
    apply_requested = Signal(object)
    cancel_requested = Signal()
    return_requested = Signal()

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        interpretations_enabled: bool = NEURAL_EDGE_INTERPRETATIONS_ENABLED,
        managed_gallery_dir: Path | None = None,
    ) -> None:
        super().__init__(parent)
        self._interpretations_enabled = interpretations_enabled
        self._managed_gallery_dir = managed_gallery_dir
        self._source_path: Path | None = None
        self.setObjectName("neural-edge-page")
        self._original = None
        self._result = None
        self._metadata = None
        self._zoom_actual = False
        root = QHBoxLayout(self)
        root.setContentsMargins(5, 4, 5, 4)
        root.setSpacing(5)

        preview_panel = AsciiPanel(
            "NEURAL EDGE PREVIEW",
            object_name="neural-edge-preview-panel",
            body_name="neural-edge-preview-body",
        )
        preview_panel.body_layout.setContentsMargins(4, 1, 4, 1)
        toolbar = WrappingLayout()
        toolbar.setObjectName("neural-preview-toolbar")
        self.open_button = AsciiActionButton(
            "OPEN IMAGE", object_name="neural-edge-open"
        )
        self.open_button.clicked.connect(self.open_requested)
        self.source_label = AsciiElidedLabel(
            "SOURCE --", object_name="neural-edge-source"
        )
        toolbar.addWidget(self.open_button)
        toolbar.addWidget(self.source_label, 1)
        self.compare = AsciiComboBox(object_name="neural-edge-comparison")
        self.compare.addItems(["Original", "Result"])
        self.compare.currentIndexChanged.connect(self._display_comparison)
        toolbar.addWidget(self.compare)
        self.zoom_button = AsciiActionButton("100%", object_name="neural-edge-zoom")
        self.zoom_button.clicked.connect(self._toggle_zoom)
        toolbar.addWidget(self.zoom_button)
        preview_panel.body_layout.addLayout(toolbar)
        self.image_view = _NeuralRasterView()
        self.image_view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.image_view.setObjectName("neural-edge-image")
        preview_panel.body_layout.addWidget(self.image_view, 1)
        root.addWidget(preview_panel, 1)

        controls = AsciiPanel(
            "RGB EDGE CONTROLS",
            object_name="neural-edge-controls-panel",
            body_name="neural-edge-controls-body",
        )
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint)
        form.setContentsMargins(5, 5, 5, 5)
        form.setVerticalSpacing(8)
        self.interpretation = AsciiComboBox(object_name="neural-edge-interpretation")
        self.interpretation.addItem("Structural", "structural")
        self.interpretation.addItem("Balanced", "balanced")
        self.interpretation.addItem("Texture", "texture")
        self.interpretation.setCurrentIndex(self.interpretation.findData("balanced"))
        self.detail = QSpinBox()
        self.detail.setObjectName("neural-edge-detail")
        self.detail.setRange(0, 100)
        self.detail.setSuffix(" %")
        self.detail.setValue(50)
        self.detail.hide()  # Legacy API only; fusion is not part of the approved preset.
        self.threshold = QSpinBox()
        self.threshold.setObjectName("neural-edge-threshold")
        self.threshold.setRange(1, 100)
        self.threshold.setSuffix(" %")
        self.threshold.setValue(20)
        self.width = AsciiComboBox(object_name="neural-edge-width")
        for width in (1, 3, 5):
            self.width.addItem(f"{width} px", width)
        if self._interpretations_enabled:
            form.addRow("Interpretation", self.interpretation)
        form.addRow("Sensitivity", self.threshold)
        form.addRow("Nominal width", self.width)
        self.threshold.setToolTip("Higher sensitivity retains weaker edges. Approved default: 20% (high threshold 0.80).")
        controls.body_layout.addLayout(form)
        self.preset_description = QLabel()
        self.preset_description.setObjectName("neural-edge-preset-description")
        self.preset_description.setWordWrap(True)
        if self._interpretations_enabled:
            controls.body_layout.addWidget(self.preset_description)
        self.preset_button = AsciiActionButton(
            "RESET MODE VALUES" if self._interpretations_enabled else "RESET APPROVED PRESET",
            object_name="neural-edge-preset",
        )
        self.preset_button.clicked.connect(self._reset_current_preset)
        controls.body_layout.addWidget(self.preset_button)
        if self._interpretations_enabled:
            self.interpretation.currentIndexChanged.connect(self._select_preset)
        self.threshold.valueChanged.connect(self._manual_controls_changed)
        self.width.currentIndexChanged.connect(self._manual_controls_changed)
        note = QLabel("EXPERIMENTAL · Thin v2 · 512px tiles")
        note.setWordWrap(True)
        controls.body_layout.addWidget(note)
        self.cpu_warning = QLabel("CPU processing can take time on large images.")
        self.cpu_warning.setObjectName("neural-edge-cpu-warning")
        self.fidelity_warning = QLabel("No detail fusion. Width is nominal; junctions may be wider.")
        self.fidelity_warning.setObjectName("neural-edge-fidelity-warning")
        for warning in (self.cpu_warning, self.fidelity_warning):
            warning.setWordWrap(True)
            controls.body_layout.addWidget(warning)
        self.model_status = QLabel("MODEL --")
        self.model_status.setObjectName("neural-edge-model-status")
        self.model_status.setWordWrap(True)
        controls.body_layout.addWidget(self.model_status)
        self.progress = QProgressBar()
        self.progress.setObjectName("neural-edge-progress")
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        controls.body_layout.addWidget(self.progress)
        self.message = QLabel("Open an image and install a validated model in Settings.")
        self.message.setObjectName("neural-edge-message")
        self.message.setWordWrap(True)
        controls.body_layout.addWidget(self.message)
        controls.body_layout.addStretch(1)
        self.preview_button = AsciiActionButton(
            "RUN PREVIEW", object_name="neural-edge-run-preview"
        )
        self.apply_button = AsciiActionButton(
            "APPLY TO EDITOR", object_name="neural-edge-apply"
        )
        self.apply_button.setProperty("primary", True)
        self.export_button = AsciiActionButton("EXPORT PNG + CONFIG", object_name="neural-edge-export")
        self.export_button.clicked.connect(self._export_png)
        self.export_button.setEnabled(False)
        self.cancel_button = AsciiActionButton(
            "STOP INFERENCE", object_name="neural-edge-cancel"
        )
        self.cancel_button.setEnabled(False)
        self.return_button = AsciiActionButton(
            "BACK TO EDITOR", object_name="neural-edge-return"
        )
        self.preview_button.clicked.connect(
            lambda: self.preview_requested.emit(self.parameters())
        )
        self.apply_button.clicked.connect(
            lambda: self.apply_requested.emit(self.parameters())
        )
        self.cancel_button.clicked.connect(lambda: self.message.setText("Stopping inference..."))
        self.cancel_button.clicked.connect(self.cancel_requested)
        self.return_button.clicked.connect(self.return_requested)
        for button in (
            self.preview_button,
            self.apply_button,
            self.export_button,
            self.cancel_button,
            self.return_button,
        ):
            controls.body_layout.addWidget(button)
        self.controls_scroll = QScrollArea()
        self.controls_scroll.setObjectName("neural-edge-controls-scroll")
        self.controls_scroll.setWidgetResizable(True)
        self.controls_scroll.setFrameStyle(0)
        self.controls_scroll.setMinimumWidth(300)
        self.controls_scroll.setMaximumWidth(340)
        self.controls_scroll.setWidget(controls)
        root.addWidget(self.controls_scroll)
        self._preset_table: dict[str, tuple[float, float]] | None = None
        self._document_available = False
        self._model_available = False
        self._busy = False
        self._show_preset_description("balanced")
        self._sync_enabled()

    def parameters(self) -> NeuralEdgeParameters:
        preset_id = (
            self.interpretation.currentData()
            if self._interpretations_enabled else "balanced"
        ) or "balanced"
        preset = NeuralEdgeParameters.preset(preset_id, self._preset_table)
        return NeuralEdgeParameters.refined(
            threshold=round(1 - self.threshold.value() / 100.0, 2),
            width=self.width.currentData(),
            preset_id=preset.preset_id,
            preset_version=preset.preset_version,
            weak_ratio=preset.weak_ratio,
        )

    def set_defaults(self, parameters: NeuralEdgeParameters) -> None:
        controls = (self.interpretation, self.threshold, self.width)
        previous = tuple(control.blockSignals(True) for control in controls)
        try:
            preset_index = self.interpretation.findData(parameters.preset_id)
            if preset_index >= 0:
                self.interpretation.setCurrentIndex(preset_index)
            self.threshold.setValue(round((1 - parameters.threshold) * 100))
            index = self.width.findData(parameters.width)
            self.width.setCurrentIndex(max(0, index))
        finally:
            for control, blocked in zip(controls, previous):
                control.blockSignals(blocked)
        self._show_preset_description(parameters.preset_id)

    def _preset_defaults(self) -> NeuralEdgeParameters:
        preset_id = (
            self.interpretation.currentData()
            if self._interpretations_enabled else "balanced"
        ) or "balanced"
        return NeuralEdgeParameters.preset(preset_id, self._preset_table)

    def set_preset_table(self, table: dict[str, tuple[float, float]] | None) -> None:
        """Use the active model's calibrated interpretations (None = 1.x calibration)."""
        self._preset_table = table

    def _reset_current_preset(self) -> None:
        self.set_defaults(self._preset_defaults())
        self._invalidate_result()

    def _select_preset(self, *_args) -> None:
        refresh_ready_preview = bool(self._metadata)
        self.set_defaults(self._preset_defaults())
        self._invalidate_result()
        if refresh_ready_preview and self._document_available and self._model_available:
            self.preview_requested.emit(self.parameters())

    def _show_preset_description(self, preset_id: str) -> None:
        descriptions = {
            "structural": "Main contours with fewer secondary edges.",
            "balanced": "Current Thin v2 result, preserved pixel for pixel.",
            "texture": "More weak edges for hair, fabric and surface detail.",
        }
        self.preset_description.setText(descriptions.get(preset_id, "Custom values."))

    def _manual_controls_changed(self, *_args) -> None:
        self._invalidate_result()
        if self._interpretations_enabled:
            self.preset_description.setText(
                f"{self.interpretation.currentText()} with adjusted values."
            )

    def set_document(self, path: Path | None, image_bgr: np.ndarray | None) -> None:
        self._source_path = path
        self._document_available = image_bgr is not None
        self._original = image_bgr.copy() if image_bgr is not None else None
        self._result = None
        self._metadata = None
        self.export_button.setEnabled(False)
        self.compare.setCurrentIndex(0)
        if image_bgr is None:
            self.image_view.clear_image()
            self.source_label.set_full_text("SOURCE --")
        else:
            self.image_view.set_image(image_bgr)
            height, width = image_bgr.shape[:2]
            name = path.name if path is not None else "active document"
            self.source_label.set_full_text(f"SOURCE {name} | {width}x{height} | BGR")
            self.source_label.setToolTip(str(path) if path is not None else name)
        self._sync_enabled()

    def show_preview(self, image_bgr: np.ndarray, metadata: dict | None = None) -> None:
        self._result = image_bgr.copy()
        self._metadata = metadata
        self.compare.setCurrentIndex(1)
        self._display_comparison()
        self.export_button.setEnabled(bool(metadata) and not self._busy)
        self.message.setText("Full-resolution preview ready. Apply/export use the same processing.")

    def _display_comparison(self, *_args) -> None:
        image = self._original if self.compare.currentIndex() == 0 else self._result
        if image is not None:
            transform = self.image_view.transform()
            center = self.image_view.mapToScene(self.image_view.viewport().rect().center())
            self.image_view.set_image(image)
            if self._zoom_actual:
                self.image_view.setTransform(transform)
                self.image_view.centerOn(center)

    def _toggle_zoom(self) -> None:
        self._zoom_actual = not self._zoom_actual
        self.image_view.actual_size = self._zoom_actual
        if self._zoom_actual:
            self.image_view.resetTransform()
        else:
            self.image_view.fit_image()
        self.zoom_button.setText("FIT" if self._zoom_actual else "100%")

    def _invalidate_result(self, *_args) -> None:
        self._metadata = None
        self.export_button.setEnabled(False)
        self.message.setText("Controls changed. Run preview to update (probabilities are cached).")

    def _export_png(self) -> None:
        if self._result is None or not self._metadata or self._busy:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Neural Edge", "neural-edge.png", "PNG (*.png)")
        if not path:
            return
        if not path.lower().endswith(".png"):
            path += ".png"
        try:
            validate_export_destination(Path(path), source_path=self._source_path,
                                        managed_gallery_dir=self._managed_gallery_dir)
        except ValueError as exc:
            self.show_error(str(exc))
            return
        image = bgr_to_qimage(self._result)
        image.setText("KernelFT.NeuralEdge", json.dumps(self._metadata, sort_keys=True))
        output = QSaveFile(path)
        if not output.open(QIODevice.WriteOnly):
            self.show_error(output.errorString())
            return
        if not image.save(output, "PNG"):
            output.cancelWriting()
            self.show_error("Could not encode PNG")
            return
        if not output.commit():
            self.show_error(output.errorString())
            return
        self.message.setText("PNG exported with embedded model/configuration metadata and exact RGB.")

    def set_model_status(self, available: bool, message: str) -> None:
        self._model_available = available
        self.model_status.setText(f"MODEL {message}")
        if not available:
            self._metadata = None
            self.export_button.setEnabled(False)
            self.message.setText(message)
        self._sync_enabled()

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.open_button.setEnabled(not busy)
        self.detail.setEnabled(not busy)
        self.interpretation.setEnabled(not busy)
        self.threshold.setEnabled(not busy)
        self.width.setEnabled(not busy)
        self.preset_button.setEnabled(not busy)
        self.export_button.setEnabled(not busy and bool(self._metadata))
        self.cancel_button.setEnabled(busy)
        if not busy:
            self._sync_enabled()
        else:
            self.preview_button.setEnabled(False)
            self.apply_button.setEnabled(False)

    def set_progress(self, done: int, total: int) -> None:
        self.progress.setRange(0, max(1, total))
        self.progress.setValue(min(done, max(1, total)))
        self.message.setText(f"Inference tile {done}/{total}")

    def show_error(self, message: str) -> None:
        self.message.setText(message)

    def _sync_enabled(self) -> None:
        enabled = self._document_available and self._model_available and not self._busy
        self.preview_button.setEnabled(enabled)
        self.apply_button.setEnabled(enabled)


__all__ = ["NeuralEdgeView"]
