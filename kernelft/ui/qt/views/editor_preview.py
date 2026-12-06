"""Native editor preview composition shared by Qt editing iterations."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from ..widgets.wrapping_layout import WrappingLayout
from ..widgets import AsciiActionButton, AsciiElidedLabel, RasterImageView


class EditorPreviewPane(QWidget):
    """Compose a native raster view and visual-only source metadata."""

    open_requested = Signal()
    export_requested = Signal()
    pointer_event = Signal(str, object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("editor-preview-pane")
        self.setProperty("role", "editor-preview-pane")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        toolbar = QWidget()
        toolbar.setObjectName("preview-toolbar")
        toolbar.setProperty("role", "preview-toolbar")
        toolbar_layout = WrappingLayout(toolbar)
        toolbar_layout.setContentsMargins(2, 0, 2, 0)
        toolbar_layout.setSpacing(7)

        self.open_button = AsciiActionButton(
            "OPEN IMAGE", object_name="open-image-button"
        )
        self.open_button.clicked.connect(self.open_requested)
        self.export_button = AsciiActionButton("EXPORT", object_name="export-editor-button")
        self.export_button.setToolTip("Export the displayed image as PNG, JPEG or WebP (Alt+E)")
        self.export_button.clicked.connect(self.export_requested)
        self.source_label = AsciiElidedLabel(
            "SOURCE --", object_name="preview-source"
        )
        self.fit_label = QLabel("[ FIT ]")
        self.fit_label.setObjectName("preview-fit")
        toolbar_layout.addWidget(self.open_button)
        toolbar_layout.addWidget(self.export_button)
        toolbar_layout.addWidget(self.source_label, 1)
        toolbar_layout.addWidget(self.fit_label)
        layout.addWidget(toolbar)

        self.image_view = RasterImageView()
        self.image_view.pointer_event.connect(self.pointer_event)
        layout.addWidget(self.image_view, 1)

    def _set_preview_state(self, preview: bool) -> None:
        self.fit_label.setProperty("preview", preview)
        self.fit_label.setText("[ PREVIEW ]" if preview else "[ FIT ]")
        self.fit_label.style().unpolish(self.fit_label)
        self.fit_label.style().polish(self.fit_label)

    def set_loading(self, path: Path) -> None:
        self.source_label.set_full_text(f"SOURCE {path.name} | LOADING")
        self.source_label.setToolTip(str(path))
        self._set_preview_state(False)

    def show_image(self, path: Path, image_bgr: np.ndarray) -> None:
        height, width = image_bgr.shape[:2]
        self.image_view.set_image(image_bgr)
        self.source_label.set_full_text(
            f"SOURCE {path.name} | {width}x{height} | BGR"
        )
        self.source_label.setToolTip(str(path))
        self._set_preview_state(False)

    def show_committed(self, image_bgr: np.ndarray) -> None:
        self.image_view.set_image(image_bgr)
        self._set_preview_state(False)

    def show_preview(self, image_bgr: np.ndarray) -> None:
        self.image_view.set_image(image_bgr)
        self._set_preview_state(True)

    def set_selection_enabled(self, enabled: bool) -> None:
        self.image_view.set_selection_enabled(enabled)

    def set_overlay(
        self, *, mode: str | None = None, cells=(), grid_size: int = 0, mask=None
    ) -> None:
        self.image_view.set_overlay(
            mode=mode, cells=cells, grid_size=grid_size, mask=mask
        )

    def set_selection_rect(
        self,
        rectangle: tuple[int, int, int, int] | None,
    ) -> None:
        self.image_view.set_selection_rect(rectangle)

    def clear_overlay(self) -> None:
        self.image_view.clear_overlay()

    def show_error(self, path: Path) -> None:
        self.source_label.set_full_text(f"SOURCE {path.name} | ERROR")
        self.source_label.setToolTip(str(path))
        self._set_preview_state(False)


__all__ = ["EditorPreviewPane"]
