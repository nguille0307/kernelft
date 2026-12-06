"""Compact native dialog for the existing GalleryService save contract."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout

from kernelft.domain.models import ImageFormat, SaveGalleryRequest

from ..widgets import AsciiActionButton, AsciiSectionLabel
from ..visual_system import AsciiComboBox


class SaveGalleryDialog(QDialog):
    """Collect only SaveGalleryRequest fields; storage remains in GalleryService."""

    def __init__(self, parent=None, *, default_format: ImageFormat = ImageFormat.PNG) -> None:
        super().__init__(parent)
        self.setObjectName("save-gallery-dialog")
        self.setWindowTitle("SAVE TO GALLERY")
        self.setModal(True)
        self._request: SaveGalleryRequest | None = None

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(3)
        root.addWidget(AsciiSectionLabel("SAVE TO GALLERY", object_name="save-dialog-section"))

        name_row = QWidgetRow("NAME", self)
        self.name_edit = name_row.edit
        self.name_edit.setObjectName("gallery-name")
        self.name_edit.setPlaceholderText("kernel result")
        root.addLayout(name_row)

        date_row = QWidgetRow("DATE", self)
        self.date_edit = date_row.edit
        self.date_edit.setObjectName("gallery-date")
        self.date_edit.setText(datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S"))
        root.addLayout(date_row)

        format_row = QHBoxLayout()
        format_row.setContentsMargins(0, 0, 0, 0)
        format_row.setSpacing(4)
        format_label = QLabel("FORMAT")
        format_label.setProperty("role", "parameter-label")
        format_label.setMinimumWidth(76)
        format_row.addWidget(format_label)
        self.format_selector = AsciiComboBox(object_name="gallery-save-format")
        for image_format in ImageFormat:
            self.format_selector.addItem(image_format.value, image_format)
        self.format_selector.setCurrentIndex(self.format_selector.findData(default_format))
        format_row.addWidget(self.format_selector, 1)
        root.addLayout(format_row)

        self.error_label = QLabel()
        self.error_label.setObjectName("save-dialog-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        root.addWidget(self.error_label)

        actions = QHBoxLayout()
        actions.setContentsMargins(0, 2, 0, 0)
        actions.setSpacing(5)
        actions.addStretch(1)
        cancel = AsciiActionButton("CANCEL", object_name="save-cancel")
        cancel.clicked.connect(self.reject)
        save = AsciiActionButton("SAVE", object_name="save-confirm")
        save.setProperty("primary", True)
        save.clicked.connect(self._accept_request)
        actions.addWidget(cancel)
        actions.addWidget(save)
        root.addLayout(actions)

    @property
    def save_request(self) -> SaveGalleryRequest | None:
        return self._request

    def _accept_request(self) -> None:
        name = " ".join(self.name_edit.text().strip().split())
        if not name:
            self._show_error("Name cannot be empty")
            return
        if len(name) > 200:
            self._show_error("Name cannot exceed 200 characters")
            return
        try:
            stamp = datetime.strptime(
                self.date_edit.text().strip(), "%Y-%m-%d %H:%M:%S"
            ).astimezone()
        except ValueError:
            self._show_error("Date must use YYYY-MM-DD HH:MM:SS")
            return
        image_format = self.format_selector.currentData()
        if not isinstance(image_format, ImageFormat):
            image_format = ImageFormat(str(image_format))
        self._request = SaveGalleryRequest(name, image_format, stamp)
        self.accept()

    def _show_error(self, text: str) -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))


class QWidgetRow(QHBoxLayout):
    """Small label + line edit row used by the dialog."""

    def __init__(self, label: str, parent=None) -> None:
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(4)
        title = QLabel(label)
        title.setProperty("role", "parameter-label")
        title.setMinimumWidth(76)
        self.addWidget(title)
        self.edit = QLineEdit(parent)
        self.edit.setProperty("role", "gallery-field")
        self.addWidget(self.edit, 1)


__all__ = ["SaveGalleryDialog"]
