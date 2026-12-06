"""Free-text, full-frame Neural Reconstruction workspace."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PySide6.QtCore import QIODevice, QSaveFile, QSignalBlocker, Signal
from PySide6.QtWidgets import QDialog, QFileDialog, QGraphicsView, QHBoxLayout, QLabel, QPlainTextEdit, QScrollArea, QVBoxLayout, QWidget

from kernelft.application.reconstruction_request_policy import normalize_restoration_prompt
from kernelft.application.image_export import validate_export_destination
from kernelft.infrastructure.instructir import InstructIRFiles
from kernelft.infrastructure.instructir_wordpiece import BertWordPiece

from ..visual_system import AsciiComboBox, AsciiPanel
from ..widgets import AsciiActionButton, AsciiElidedLabel, RasterImageView
from ..widgets.raster_image_view import bgr_to_qimage
from ..widgets.wrapping_layout import WrappingLayout


class ReconstructionView(QWidget):
    open_requested = Signal()
    model_requested = Signal(object)
    preview_requested = Signal(str)
    apply_requested = Signal(str)
    cancel_requested = Signal()
    undo_requested = Signal()
    redo_requested = Signal()
    return_requested = Signal()

    def __init__(self, parent: QWidget | None = None, *, managed_gallery_dir: Path | None = None) -> None:
        super().__init__(parent)
        self._managed_gallery_dir = managed_gallery_dir
        self.setObjectName("reconstruction-page")
        self._original: np.ndarray | None = None
        self._source_path: Path | None = None
        self._result: np.ndarray | None = None
        self._difference: np.ndarray | None = None
        self._history_before: np.ndarray | None = None
        self._history_after: np.ndarray | None = None
        self._history_dialog: QDialog | None = None
        self._metadata: dict | None = None
        self._model_ready = False
        self._token_limit = 200
        self._token_count: int | None = 0
        try:
            self._tokenizer = BertWordPiece(InstructIRFiles.bundled().tokenizer)
        except (OSError, ValueError, KeyError, TypeError):
            self._tokenizer = None
        self._busy = False
        self._actual_size = False
        root = QHBoxLayout(self)
        root.setContentsMargins(5, 4, 5, 4)
        root.setSpacing(5)

        preview = AsciiPanel("NEURAL RECONSTRUCTION", object_name="reconstruction-preview-panel",
                             body_name="reconstruction-preview-body")
        toolbar = WrappingLayout()
        self.open_button = AsciiActionButton("OPEN IMAGE", object_name="reconstruction-open")
        self.open_button.clicked.connect(self.open_requested)
        self.source_label = AsciiElidedLabel("SOURCE --", object_name="reconstruction-source")
        self.compare = AsciiComboBox(object_name="reconstruction-comparison")
        self.compare.addItems(("Original", "Preview", "Difference ×8"))
        self.compare.currentIndexChanged.connect(self._display)
        self.history_button = AsciiActionButton("APPLICATION HISTORY", object_name="reconstruction-history")
        self.history_button.setToolTip("Compare the input and result of the latest Reconstruction application")
        self.history_button.clicked.connect(self._open_history_dialog)
        self.history_button.setEnabled(False)
        self.zoom_button = AsciiActionButton("100%", object_name="reconstruction-zoom")
        self.zoom_button.clicked.connect(self._toggle_zoom)
        for widget in (self.open_button, self.source_label, self.compare, self.history_button, self.zoom_button):
            toolbar.addWidget(widget)
        preview.body_layout.addLayout(toolbar)
        self.image_view = RasterImageView()
        self.image_view.setObjectName("reconstruction-image")
        self.image_view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        preview.body_layout.addWidget(self.image_view, 1)
        self.comparison_stats = QLabel("Change vs original: --")
        self.comparison_stats.setObjectName("reconstruction-comparison-stats")
        self.comparison_stats.setWordWrap(True)
        preview.body_layout.addWidget(self.comparison_stats)
        root.addWidget(preview, 1)

        controls = AsciiPanel("INSTRUCTION", object_name="reconstruction-controls-panel",
                              body_name="reconstruction-controls-body")
        note = QLabel("Experimental · InstructIR-7D + BGE; optional local Qwen3-8B planner for ordered instructions. CPU only.")
        note.setWordWrap(True)
        controls.body_layout.addWidget(note)
        self.prompt = QPlainTextEdit()
        self.prompt.setObjectName("reconstruction-prompt")
        self.prompt.setPlaceholderText("e.g. Remove the noise from this photo.")
        self.prompt.setMaximumHeight(105)
        self.prompt.textChanged.connect(self._prompt_changed)
        controls.body_layout.addWidget(self.prompt)
        self.token_limit_label = QLabel("Tokens 0/200 · 200 remaining · change limit in Settings")
        self.token_limit_label.setObjectName("reconstruction-token-limit")
        self.token_limit_label.setWordWrap(True)
        self.token_limit_label.setToolTip("BGE WordPiece tokens, including [CLS] and [SEP] for a nonempty instruction")
        controls.body_layout.addWidget(self.token_limit_label)
        self.model_selector = AsciiComboBox(object_name="reconstruction-model-select")
        self.model_selector.addItem("Inference off", None)
        self.model_selector.addItem("InstructIR-7D · included", "instructir-7d")
        self.model_selector.addItem("InstructIR-7D + Qwen3-8B · local", "instructir-7d-qwen8")
        self.model_selector.currentIndexChanged.connect(self._model_changed)
        controls.body_layout.addWidget(self.model_selector)
        self.model_status = QLabel("MODEL INFERENCE OFF")
        self.model_status.setObjectName("reconstruction-model-status")
        self.model_status.setWordWrap(True)
        controls.body_layout.addWidget(self.model_status)
        limit = QLabel(
            "Whole-image restoration, up to 2 MP. The 8B planner can run ordered passes; "
            "explicit 2× output is preview/export only until variable-size history is supported. "
            "Check every preview before applying."
        )
        limit.setWordWrap(True)
        controls.body_layout.addWidget(limit)
        self.message = QLabel("Open an image, select the included model, then enter an instruction.")
        self.message.setObjectName("reconstruction-message")
        self.message.setWordWrap(True)
        controls.body_layout.addWidget(self.message)
        controls.body_layout.addStretch(1)
        self.preview_button = AsciiActionButton("RUN PREVIEW", object_name="reconstruction-run-preview")
        self.apply_button = AsciiActionButton("APPLY CHANGE", object_name="reconstruction-apply")
        self.apply_button.setProperty("primary", True)
        self.export_button = AsciiActionButton("EXPORT PREVIEW PNG", object_name="reconstruction-export")
        self.cancel_button = AsciiActionButton("STOP INFERENCE", object_name="reconstruction-cancel")
        self.undo_button = AsciiActionButton("UNDO", object_name="reconstruction-undo")
        self.redo_button = AsciiActionButton("REDO", object_name="reconstruction-redo")
        self.undo_button.clicked.connect(self.undo_requested)
        self.redo_button.clicked.connect(self.redo_requested)
        self.undo_button.setEnabled(False)
        self.redo_button.setEnabled(False)
        self.return_button = AsciiActionButton("BACK TO EDITOR", object_name="reconstruction-return")
        self.preview_button.clicked.connect(lambda: self.preview_requested.emit(self.prompt.toPlainText()))
        self.apply_button.clicked.connect(lambda: self.apply_requested.emit(self.prompt.toPlainText()))
        self.export_button.clicked.connect(self._export)
        self.cancel_button.clicked.connect(lambda: self.message.setText("Stopping inference..."))
        self.cancel_button.clicked.connect(self.cancel_requested)
        self.return_button.clicked.connect(self.return_requested)
        for button in (self.preview_button, self.apply_button, self.export_button,
                       self.cancel_button):
            controls.body_layout.addWidget(button)
        history_actions = QHBoxLayout()
        history_actions.addWidget(self.undo_button)
        history_actions.addWidget(self.redo_button)
        controls.body_layout.addLayout(history_actions)
        controls.body_layout.addWidget(self.return_button)
        scroll = QScrollArea()
        scroll.setObjectName("reconstruction-controls-scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameStyle(0)
        scroll.setMinimumWidth(300)
        scroll.setMaximumWidth(360)
        scroll.setWidget(controls)
        root.addWidget(scroll)
        self._sync()

    def set_document(self, path: Path | None, image_bgr: np.ndarray | None) -> None:
        self._source_path = path
        self._original = image_bgr.copy() if image_bgr is not None else None
        self._result = None
        self._difference = None
        self._metadata = None
        self.comparison_stats.setText("Change vs original: --")
        self.compare.setCurrentIndex(0)
        if image_bgr is None:
            self.image_view.clear_image()
            self.source_label.set_full_text("SOURCE --")
        else:
            self.image_view.set_image(image_bgr)
            height, width = image_bgr.shape[:2]
            self.source_label.set_full_text(f"SOURCE {path.name if path else 'active document'} | {width}x{height}")
        self._sync()

    def clear_history_pair(self) -> None:
        self._history_before = None
        self._history_after = None
        self.history_button.setEnabled(False)
        if self._history_dialog is not None:
            self._history_dialog.close()

    def set_history_pair(self, before: np.ndarray, after: np.ndarray) -> None:
        if before.shape != after.shape or before.dtype != after.dtype:
            raise ValueError("Reconstruction history images must match")
        self._history_before = before.copy()
        self._history_after = after.copy()
        self.history_button.setEnabled(True)
        if self._history_dialog is not None and self._history_dialog.isVisible():
            self._history_before_view.set_image(self._history_before)
            self._history_after_view.set_image(self._history_after)
            self._update_history_stats()

    def set_history_actions(self, can_undo: bool, can_redo: bool) -> None:
        self.undo_button.setEnabled(can_undo)
        self.redo_button.setEnabled(can_redo)

    def _open_history_dialog(self) -> None:
        if self._history_before is None or self._history_after is None:
            return
        if self._history_dialog is None:
            dialog = QDialog(self)
            dialog.setObjectName("reconstruction-history-dialog")
            dialog.setWindowTitle("Application History · latest Reconstruction change")
            layout = QVBoxLayout(dialog)
            panes = QHBoxLayout()
            before_panel = AsciiPanel("BEFORE LAST APPLY", object_name="reconstruction-history-before-panel",
                                      body_name="reconstruction-history-before-body")
            after_panel = AsciiPanel("AFTER LAST APPLY", object_name="reconstruction-history-after-panel",
                                     body_name="reconstruction-history-after-body")
            self._history_before_view = RasterImageView()
            self._history_after_view = RasterImageView()
            before_panel.body_layout.addWidget(self._history_before_view)
            after_panel.body_layout.addWidget(self._history_after_view)
            panes.addWidget(before_panel, 1)
            panes.addWidget(after_panel, 1)
            layout.addLayout(panes, 1)
            self._history_stats = QLabel()
            self._history_stats.setObjectName("reconstruction-history-stats")
            layout.addWidget(self._history_stats)
            close_button = AsciiActionButton("CLOSE", object_name="reconstruction-history-close")
            close_button.clicked.connect(dialog.close)
            layout.addWidget(close_button)
            dialog.resize(1200, 700)
            self._history_dialog = dialog
        self._history_before_view.set_image(self._history_before)
        self._history_after_view.set_image(self._history_after)
        self._update_history_stats()
        self._history_dialog.show()
        self._history_dialog.raise_()

    def _update_history_stats(self) -> None:
        if self._history_before is None or self._history_after is None:
            return
        delta = np.abs(np.subtract(self._history_after, self._history_before, dtype=np.int16))
        self._history_stats.setText(
            f"Latest application vs its input: mean change {float(delta.mean()):.1f}/255 · "
            f"pixels ≥5 levels {float(np.mean(np.any(delta >= 5, axis=2)) * 100):.1f}%"
        )

    def show_preview(self, image_bgr: np.ndarray, metadata: dict) -> None:
        self._result = image_bgr.copy()
        self._metadata = metadata
        self._difference = None
        nearly_unchanged = False
        if self._original is not None and self._original.shape == self._result.shape:
            delta = np.abs(np.subtract(self._result, self._original, dtype=np.int16))
            mean_change = float(delta.mean())
            changed_pct = float(np.mean(np.any(delta >= 5, axis=2)) * 100)
            self._difference = np.minimum(delta * 8, 255).astype(np.uint8)
            self.comparison_stats.setText(
                f"Change vs original: mean {mean_change:.1f}/255 · pixels ≥5 levels {changed_pct:.1f}% · Difference ×8 is display only"
            )
            nearly_unchanged = mean_change < 1 and changed_pct < 1
        elif self._original is not None:
            self.comparison_stats.setText(
                f"Output {self._result.shape[1]}×{self._result.shape[0]} · "
                f"original {self._original.shape[1]}×{self._original.shape[0]} · export only"
            )
        self.compare.setCurrentIndex(1)
        self._display()
        plan = metadata.get("plan")
        plan_text = ""
        if isinstance(plan, dict):
            actions = [step.get("action", "") for step in metadata.get("steps", [])]
            plan_text = "Plan: " + " → ".join(actions) + ". "
        interpreted = metadata.get("interpreted_prompt")
        if isinstance(interpreted, str):
            plan_text = f"Interpreted as: {interpreted}. " + plan_text
        if metadata.get("cache_reused"):
            self.message.setText(plan_text + "Matching preview reused; no new model run.")
        elif nearly_unchanged:
            self.message.setText(
                plan_text + "Preview computed, but the model changed almost no pixels. Inspect before applying."
            )
        elif self._original is not None and self._original.shape != self._result.shape:
            self.message.setText(plan_text + "2× preview ready. Export PNG; Apply requires variable-size history.")
        else:
            self.message.setText(plan_text + "Preview ready at original resolution. Apply uses this exact result.")
        self._sync()

    def _display(self, *_args) -> None:
        selected = self.compare.currentIndex()
        image = self._original if selected == 0 else self._result if selected == 1 else self._difference
        if image is None and selected != 0:
            self.compare.setCurrentIndex(0)
            return
        if image is not None:
            self.image_view.set_image(image)

    def _toggle_zoom(self) -> None:
        self._actual_size = not self._actual_size
        if self._actual_size:
            self.image_view.resetTransform()
        else:
            self.image_view.fit_image()
        self.zoom_button.setText("FIT" if self._actual_size else "100%")

    def _prompt_changed(self) -> None:
        self._clear_preview()
        self._update_token_count()
        self._sync()

    def _model_changed(self) -> None:
        self._model_ready = False
        self._clear_preview()
        self._sync()
        self.model_requested.emit(self.model_selector.currentData())

    def set_model_status(self, ready: bool, message: str) -> None:
        self._model_ready = ready
        self.model_status.setText("MODEL " + message)
        if not ready:
            self._clear_preview()
            if message == "INFERENCE OFF" and self.model_selector.currentIndex() != 0:
                with QSignalBlocker(self.model_selector):
                    self.model_selector.setCurrentIndex(0)
        self._sync()

    def set_token_limit(self, value: int) -> None:
        if value != self._token_limit:
            self._token_limit = value
            self._clear_preview()
        self._update_token_count()
        self._sync()

    def _clear_preview(self) -> None:
        self._result = None
        self._difference = None
        self._metadata = None
        self.comparison_stats.setText("Change vs original: --")
        if self.compare.currentIndex() != 0:
            self.compare.setCurrentIndex(0)

    def _update_token_count(self) -> None:
        prompt = self.prompt.toPlainText()
        if not prompt.strip():
            self._token_count = 0
        elif self._tokenizer is None:
            self._token_count = None
        else:
            self._token_count = len(self._tokenizer.encode(normalize_restoration_prompt(prompt)))
        if len(prompt) > 4096:
            self.token_limit_label.setText(
                f"Tokens {self._token_count if self._token_count is not None else '--'}/{self._token_limit} · instruction exceeds 4096 characters"
            )
        elif self._token_count is None:
            self.token_limit_label.setText(f"Tokens --/{self._token_limit} · tokenizer unavailable")
        elif self._token_count > self._token_limit:
            self.token_limit_label.setText(
                f"Tokens {self._token_count}/{self._token_limit} · limit exceeded · change in Settings"
            )
        else:
            self.token_limit_label.setText(
                f"Tokens {self._token_count}/{self._token_limit} · {self._token_limit - self._token_count} remaining · change limit in Settings"
            )

    def set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.open_button.setEnabled(not busy)
        self.model_selector.setEnabled(not busy)
        self.prompt.setEnabled(not busy)
        self.cancel_button.setEnabled(busy or self.model_selector.currentData() is not None)
        if busy:
            self.message.setText("Inference running. Stop requests termination; the current operation may take a moment to exit.")
        self._sync()

    def show_error(self, message: str) -> None:
        self.message.setText(message)

    def _sync(self) -> None:
        enabled = (not self._busy and self._original is not None and self._model_ready
                   and bool(self.prompt.toPlainText().strip())
                   and len(self.prompt.toPlainText()) <= 4096
                   and self._token_count is not None and self._token_count <= self._token_limit)
        self.preview_button.setEnabled(enabled)
        self.apply_button.setEnabled(enabled and (self._result is None or
            self._original is None or self._result.shape == self._original.shape))
        self.export_button.setEnabled(not self._busy and self._result is not None)
        self.cancel_button.setEnabled(self._busy or self.model_selector.currentData() is not None)

    def _export(self) -> None:
        if self._result is None or self._metadata is None or self._busy:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Neural Reconstruction", "reconstruction.png", "PNG (*.png)")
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
        image.setText("KernelFT.NeuralReconstruction", json.dumps(self._metadata, ensure_ascii=False))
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
        self.message.setText("Preview exported; source image preserved.")
