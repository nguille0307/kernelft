"""Native Qt Gallery view backed by the existing GalleryService contracts."""

from __future__ import annotations

from datetime import datetime, time

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..widgets.wrapping_layout import WrappingLayout

from kernelft.domain.models import GalleryItem, GalleryPage, GalleryQuery, ImageFormat

from ..controllers import QtGalleryCoordinator
from ..widgets import AsciiActionButton, AsciiCheckBox, RasterImageView
from ..visual_system import AsciiComboBox, AsciiPanel


GALLERY_NAME_WIDTH = 30


def truncate_gallery_name(value: str, width: int = GALLERY_NAME_WIDTH) -> str:
    """Return a single-line display label without changing the stored name."""
    label = " ".join(str(value).splitlines())
    if len(label) <= width:
        return label
    return f"{label[:max(0, width - 3)].rstrip()}..."


class GalleryView(QWidget):
    """Dense keyboard-friendly Gallery index, preview, metadata, and pager."""

    PAGE_SIZE = 20
    open_requested = Signal(object)
    open_neural_requested = Signal(object)
    open_reconstruction_requested = Signal(object)
    export_requested = Signal(object)
    status_message = Signal(str)

    def __init__(
        self,
        service: object | None,
        processor,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("gallery-page")
        self.setProperty("role", "gallery-page")
        self.service = service
        self.processor = processor
        self.coordinator = (
            QtGalleryCoordinator(service, processor, self)
            if service is not None
            else None
        )
        self.page_number = 1
        self.selected_id: str | None = None
        self._selected: GalleryItem | None = None
        self._items: dict[str, GalleryItem] = {}
        self.checked_items: dict[str, GalleryItem] = {}
        self._batch_ids: set[str] = set()
        self._batch_errors: list[str] = []
        self._last_query: GalleryQuery | None = None
        self._populating = False
        self._dirty = True
        self._metadata_timer = QTimer(self)
        self._metadata_timer.setSingleShot(True)
        self._metadata_field: str | None = None
        self._query_timer = QTimer(self)
        self._query_timer.setSingleShot(True)
        self._query_timer.setInterval(300)
        self._build_ui()
        self._connect_ui()
        if self.coordinator is not None:
            self.coordinator.page_loaded.connect(self._page_loaded)
            self.coordinator.page_failed.connect(self._page_failed)
            self.coordinator.preview_loaded.connect(self._preview_loaded)
            self.coordinator.preview_failed.connect(self._preview_failed)
            self.coordinator.metadata_saved.connect(self._metadata_saved)
            self.coordinator.metadata_failed.connect(self._metadata_failed)
            self.coordinator.item_deleted.connect(self._item_deleted)
            self.coordinator.mutation_failed.connect(self._mutation_failed)
        else:
            self._show_error("Gallery service unavailable")

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(5, 4, 5, 4)
        root.setSpacing(3)

        toolbar = QWidget()
        toolbar.setObjectName("gallery-toolbar")
        toolbar.setProperty("role", "gallery-toolbar")
        toolbar_layout = WrappingLayout(toolbar)
        toolbar_layout.setContentsMargins(2, 0, 2, 0)
        toolbar_layout.setSpacing(5)
        self.count_label = QLabel("0 IMAGES")
        self.count_label.setObjectName("gallery-count")
        self.search_edit = QLineEdit()
        self.search_edit.setObjectName("gallery-search")
        self.search_edit.setProperty("role", "gallery-field")
        self.search_edit.setPlaceholderText("Search images...")
        self.search_edit.setMinimumWidth(100)
        self.sort_selector = AsciiComboBox(object_name="gallery-sort")
        self.sort_selector.addItem("NEWEST FIRST", True)
        self.sort_selector.addItem("OLDEST FIRST", False)
        self.trash_toggle = AsciiActionButton("TRASH", object_name="gallery-show-trash")
        self.trash_toggle.setCheckable(True)
        toolbar_layout.addWidget(self.trash_toggle)
        self.refresh_button = AsciiActionButton("REFRESH", object_name="gallery-refresh")
        toolbar_layout.addWidget(self.count_label)
        toolbar_layout.addWidget(self.search_edit, 1)
        toolbar_layout.addWidget(self.sort_selector)
        toolbar_layout.addWidget(self.refresh_button)
        root.addWidget(toolbar)

        filters = QWidget()
        filters.setObjectName("gallery-filters")
        filters.setProperty("role", "gallery-filters")
        filter_layout = WrappingLayout(filters)
        filter_layout.setContentsMargins(2, 0, 2, 0)
        filter_layout.setSpacing(5)
        filter_label = QLabel("FILTERS")
        filter_label.setProperty("role", "parameter-label")
        filter_layout.addWidget(filter_label)
        self.format_selector = AsciiComboBox(object_name="gallery-format")
        self.format_selector.addItem("ALL FORMATS", "all")
        for image_format in ImageFormat:
            self.format_selector.addItem(image_format.value, image_format.value)
        self.date_from = QLineEdit()
        self.date_from.setObjectName("gallery-from")
        self.date_from.setProperty("role", "gallery-field")
        self.date_from.setPlaceholderText("From YYYY-MM-DD")
        self.date_to = QLineEdit()
        self.date_to.setObjectName("gallery-to")
        self.date_to.setProperty("role", "gallery-field")
        self.date_to.setPlaceholderText("To YYYY-MM-DD")
        filter_layout.addWidget(self.format_selector)
        filter_layout.addWidget(self.date_from)
        filter_layout.addWidget(self.date_to)
        root.addWidget(filters)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setObjectName("gallery-splitter")
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(5)

        index_panel = AsciiPanel("INDEX", object_name="gallery-index-panel", body_name="gallery-index-body")
        index_panel.body_layout.setContentsMargins(3, 1, 3, 2)
        self.table = QTableWidget(0, 3)
        self.table.setObjectName("gallery-table")
        self.table.setProperty("role", "gallery-table")
        self.table.setHorizontalHeaderLabels(("NAME", "FORMAT", "SELECT"))
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.setFrameStyle(0)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setMinimumSectionSize(
            self.table.fontMetrics().horizontalAdvance("FORMAT") + 20
        )
        index_panel.body_layout.addWidget(self.table)
        batch_row = QWidget()
        batch_layout = WrappingLayout(batch_row)
        self.select_page_button = AsciiActionButton("SELECT PAGE", object_name="gallery-select-page")
        self.clear_checks_button = AsciiActionButton("CLEAR", object_name="gallery-clear-checks")
        self.checked_label = QLabel("0 SELECTED")
        self.checked_label.setToolTip("Selection is kept across pages; changing filters or Trash clears it.")
        self.batch_trash_button = AsciiActionButton("MOVE TO TRASH", object_name="gallery-batch-trash")
        self.batch_delete_button = AsciiActionButton("DELETE PERMANENTLY", object_name="gallery-batch-delete")
        for control in (self.checked_label, self.select_page_button, self.clear_checks_button, self.batch_trash_button, self.batch_delete_button):
            batch_layout.addWidget(control)
        index_panel.body_layout.addWidget(batch_row)
        self.batch_trash_button.setEnabled(False)
        self.batch_delete_button.hide()
        self.select_page_button.clicked.connect(self._select_page_checks)
        self.clear_checks_button.clicked.connect(self._clear_checks)
        self.batch_trash_button.clicked.connect(lambda: self._change_checked(False))
        self.batch_delete_button.clicked.connect(lambda: self._change_checked(True))
        self.splitter.addWidget(index_panel)

        detail_panel = AsciiPanel("SELECTED IMAGE", object_name="gallery-detail-panel", body_name="gallery-detail-body")
        detail_panel.body_layout.setContentsMargins(3, 1, 3, 2)
        self.detail_content = QWidget()
        self.detail_content.setObjectName("gallery-detail-content")
        self.detail_content.setProperty("role", "gallery-detail-content")
        self.detail_content.setMinimumWidth(0)
        self.detail_content.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding
        )
        detail_layout = QVBoxLayout(self.detail_content)
        detail_layout.setContentsMargins(0, 0, 0, 0)
        detail_layout.setSpacing(3)
        self.preview = RasterImageView()
        self.preview.setObjectName("gallery-preview")
        self.preview.setMinimumHeight(160)
        detail_layout.addWidget(self.preview, 2)
        self.empty_label = QLabel("SELECT AN IMAGE FROM THE INDEX")
        self.empty_label.setObjectName("gallery-empty")
        self.empty_label.setProperty("role", "empty-state")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        detail_layout.addWidget(self.empty_label)
        self.details = QWidget()
        self.details.setObjectName("gallery-details")
        self.details.setMinimumWidth(0)
        self.details.setSizePolicy(
            QSizePolicy.Ignored, QSizePolicy.Preferred
        )
        details_layout = QVBoxLayout(self.details)
        details_layout.setContentsMargins(0, 0, 0, 0)
        # Keep the metadata pane comfortably inside its compact 600 px layout
        # now that every selector shares the slightly taller Theme control.
        details_layout.setSpacing(0)
        self._trash_pending = set()
        self.selected_name = QLabel()
        self.selected_name.setObjectName("gallery-selected-name")
        self.selected_name.setProperty("role", "gallery-title")
        self.selected_name.setWordWrap(True)
        self.selected_name.setMinimumWidth(0)
        self.selected_name.setSizePolicy(
            QSizePolicy.Ignored, QSizePolicy.Preferred
        )
        self.trash_button = AsciiActionButton("DELETE", object_name="gallery-trash")
        self.trash_button.setToolTip("Move selected image to recoverable trash")
        self.trash_button.setAccessibleName("Move image to trash")
        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(5)
        title_row.addWidget(self.selected_name, 1)
        title_row.addWidget(self.trash_button, 0, Qt.AlignmentFlag.AlignTop)
        details_layout.addLayout(title_row)
        meta = QWidget()
        meta_layout = QHBoxLayout(meta)
        meta_layout.setContentsMargins(0, 0, 0, 0)
        meta_layout.setSpacing(5)
        self.created_label = self._meta_cell(meta_layout, "CREATED")
        self.size_label = self._meta_cell(meta_layout, "SIZE")
        self.format_value_label = self._meta_cell(meta_layout, "FORMAT")
        details_layout.addWidget(meta)
        self.file_info = QLabel()
        self.file_info.setObjectName("gallery-info")
        self.file_info.setProperty("role", "gallery-info")
        self.file_info.setWordWrap(True)
        details_layout.addWidget(self.file_info)

        form = QFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(2)
        self.name_edit = QLineEdit()
        self.name_edit.setObjectName("gallery-name")
        self.name_edit.setProperty("role", "gallery-field")
        self.date_edit = QLineEdit()
        self.date_edit.setObjectName("gallery-date")
        self.date_edit.setProperty("role", "gallery-field")
        self.item_format = AsciiComboBox(object_name="gallery-item-format")
        for image_format in ImageFormat:
            self.item_format.addItem(image_format.value, image_format.value)
        form.addRow(self._form_label("NAME"), self.name_edit)
        date_row = QWidget()
        date_layout = QHBoxLayout(date_row)
        date_layout.setContentsMargins(0, 0, 0, 0)
        date_layout.setSpacing(3)
        date_layout.addWidget(self.date_edit, 1)
        date_layout.addWidget(self.item_format)
        form.addRow(self._form_label("DATE"), date_row)
        details_layout.addLayout(form)
        self.metadata_status = QLabel()
        self.metadata_status.setObjectName("gallery-metadata-status")
        self.metadata_status.setProperty("role", "inline-error")
        self.metadata_status.setWordWrap(True)
        details_layout.addWidget(self.metadata_status)
        self.open_button = AsciiActionButton("OPEN IN EDITOR", object_name="gallery-open")
        self.open_button.setProperty("primary", True)
        details_layout.addWidget(
            self.open_button, 0, Qt.AlignmentFlag.AlignHCenter
        )
        self.open_neural_button = AsciiActionButton("OPEN IN NEURAL EDGE", object_name="gallery-open-neural")
        self.open_neural_button.setToolTip("Open the original image in Neural Edge")
        details_layout.addWidget(
            self.open_neural_button, 0, Qt.AlignmentFlag.AlignHCenter
        )
        self.open_reconstruction_button = AsciiActionButton(
            "OPEN IN RECONSTRUCTION", object_name="gallery-open-reconstruction"
        )
        self.open_reconstruction_button.setToolTip("Open the original image in Neural Reconstruction")
        self.export_button = AsciiActionButton("EXPORT", object_name="gallery-export")
        self.export_button.setToolTip("Export the original selected image (Alt+E)")
        self.export_button.clicked.connect(self.export_selected)
        reconstruction_row = QHBoxLayout()
        reconstruction_row.setContentsMargins(0, 0, 0, 0)
        reconstruction_row.setSpacing(5)
        reconstruction_row.addStretch(1)
        reconstruction_row.addWidget(self.open_reconstruction_button)
        reconstruction_row.addWidget(self.export_button)
        reconstruction_row.addStretch(1)
        details_layout.addLayout(reconstruction_row)
        self.delete_button = AsciiActionButton("DELETE PERMANENTLY", object_name="gallery-delete-permanently")
        self.delete_button.clicked.connect(self._delete_selected)
        self.delete_button.hide()
        details_layout.addWidget(self.delete_button, 0, Qt.AlignmentFlag.AlignHCenter)
        self.detail_scroll = QScrollArea()
        self.detail_scroll.setObjectName("gallery-detail-scroll")
        self.detail_scroll.setProperty("role", "gallery-detail-scroll")
        self.detail_scroll.viewport().setProperty("role", "gallery-detail-viewport")
        self.detail_scroll.setWidgetResizable(True)
        self.detail_scroll.setFrameStyle(0)
        self.detail_scroll.setMinimumHeight(160)
        self.detail_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.detail_scroll.setWidget(self.details)
        detail_layout.addWidget(self.detail_scroll, 3)
        detail_panel.body_layout.addWidget(self.detail_content)
        self.splitter.addWidget(detail_panel)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        self.splitter.setSizes([520, 320])
        root.addWidget(self.splitter, 1)

        pager = QWidget()
        pager_layout = QHBoxLayout(pager)
        pager_layout.setContentsMargins(2, 0, 2, 0)
        pager_layout.setSpacing(5)
        self.page_label = QLabel("0–0 / 0")
        self.prev_button = AsciiActionButton("← PREV", object_name="gallery-prev")
        self.next_button = AsciiActionButton("NEXT →", object_name="gallery-next")
        pager_layout.addWidget(self.page_label)
        pager_layout.addStretch(1)
        pager_layout.addWidget(self.prev_button)
        pager_layout.addWidget(self.next_button)
        root.addWidget(pager)
        self.error_label = QLabel()
        self.error_label.setObjectName("gallery-error")
        self.error_label.setProperty("role", "inline-error")
        self.error_label.setWordWrap(True)
        root.addWidget(self.error_label)
        self._set_details_visible(False)

    def _meta_cell(self, layout: QHBoxLayout, title: str) -> QLabel:
        cell = QWidget()
        cell_layout = QVBoxLayout(cell)
        cell_layout.setContentsMargins(0, 0, 0, 0)
        cell_layout.setSpacing(0)
        heading = QLabel(title)
        heading.setProperty("role", "gallery-meta-label")
        value = QLabel("—")
        value.setProperty("role", "gallery-meta-value")
        cell_layout.addWidget(heading)
        cell_layout.addWidget(value)
        layout.addWidget(cell, 1)
        return value

    @staticmethod
    def _form_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setProperty("role", "gallery-meta-label")
        return label

    def _connect_ui(self) -> None:
        self.table.itemSelectionChanged.connect(self._table_selection_changed)
        self.refresh_button.clicked.connect(lambda: self.reload(force=True))
        self.prev_button.clicked.connect(self._previous_page)
        self.next_button.clicked.connect(self._next_page)
        self.open_button.clicked.connect(self._open_selected)
        self.trash_button.clicked.connect(self._trash_selected)
        self.trash_toggle.toggled.connect(self._trash_view_changed)
        if self.coordinator is not None:
            self.coordinator.trash_changed.connect(self._trash_changed)
        self.open_neural_button.clicked.connect(self._open_selected_neural)
        self.open_reconstruction_button.clicked.connect(self._open_selected_reconstruction)
        self.search_edit.textChanged.connect(self._schedule_query)
        self.date_from.returnPressed.connect(self._query_now)
        self.date_to.returnPressed.connect(self._query_now)
        self.format_selector.currentIndexChanged.connect(self._query_now)
        self.sort_selector.currentIndexChanged.connect(self._query_now)
        self.name_edit.editingFinished.connect(lambda: self._schedule_metadata("name"))
        self.date_edit.editingFinished.connect(lambda: self._schedule_metadata("date"))
        self.item_format.currentIndexChanged.connect(self._format_changed)
        self._query_timer.timeout.connect(self._query_now)
        self._metadata_timer.timeout.connect(self._metadata_save)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        if self._dirty:
            self.reload()

    def _schedule_query(self) -> None:
        self._clear_checks()
        self._dirty = True
        self.page_number = 1
        self._query_timer.start()

    def _query_now(self) -> None:
        self._clear_checks()
        self._dirty = True
        self.page_number = 1
        self.reload()

    def _parse_query(self) -> GalleryQuery:
        date_from = date_to = None
        raw_from = self.date_from.text().strip()
        raw_to = self.date_to.text().strip()
        if raw_from:
            parsed = datetime.strptime(raw_from, "%Y-%m-%d").date()
            date_from = datetime.combine(parsed, time.min).astimezone()
        if raw_to:
            parsed = datetime.strptime(raw_to, "%Y-%m-%d").date()
            date_to = datetime.combine(parsed, time.max).astimezone()
        selected = self.format_selector.currentData()
        formats = () if selected in {None, "all"} else (ImageFormat(str(selected)),)
        return GalleryQuery(
            text=self.search_edit.text(), formats=formats,
            date_from=date_from, date_to=date_to,
            newest_first=bool(self.sort_selector.currentData()),
            page=self.page_number, page_size=self.PAGE_SIZE,
            trashed=self.trash_toggle.isChecked(),
        )

    def reload(self, *, force: bool = False) -> None:
        if self.coordinator is None:
            self._show_error("Gallery service unavailable")
            return
        try:
            query = self._parse_query()
        except (TypeError, ValueError):
            self._show_error("Dates must use YYYY-MM-DD.")
            return
        if not force and not self._dirty and query == self._last_query:
            return
        self._show_error("")
        self._last_query = query
        self.coordinator.load_page(query)

    def _page_loaded(self, page: GalleryPage, _generation: int) -> None:
        self._dirty = False
        self.page_number = page.page
        self._items = {item.id: item for item in page.items}
        self.table.setRowCount(0)
        for row, item in enumerate(page.items):
            self.table.insertRow(row)
            name = QTableWidgetItem(truncate_gallery_name(item.display_name))
            name.setData(Qt.ItemDataRole.UserRole, item.id)
            name.setToolTip(item.display_name)
            self.table.setItem(row, 0, name)
            self.table.setItem(row, 1, QTableWidgetItem(item.image_format.value))
            check = AsciiCheckBox("", object_name=f"gallery-check-{item.id}")
            check.setAccessibleName(f"Select {item.display_name}")
            check.setChecked(item.id in self.checked_items)
            check.setEnabled(item.id not in self._trash_pending)
            check.toggled.connect(lambda checked, entry=item: self._check_item(entry, checked))
            self.table.setCellWidget(row, 2, check)
        self._sync_batch_controls()
        image_word = "IMAGE" if page.total_items == 1 else "IMAGES"
        self.count_label.setText(f"{page.total_items} {image_word}")
        first = (page.page - 1) * page.page_size + 1 if page.items else 0
        last = first + len(page.items) - 1 if page.items else 0
        self.page_label.setText(f"{first}–{last} / {page.total_items}")
        self.prev_button.setEnabled(page.page > 1)
        self.next_button.setEnabled(page.page < page.total_pages)
        if not page.items:
            self._clear_selection()
            self.status_message.emit("No gallery images match these filters")
            return
        selected = self._items.get(self.selected_id or "", page.items[0])
        self._select_item(selected)

    def _page_failed(self, error: str, _generation: int) -> None:
        self._show_error(error)

    def _table_selection_changed(self) -> None:
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return
        item_id = self.table.item(rows[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        item = self._items.get(str(item_id))
        if item is not None:
            self._select_item(item)

    def _select_item(self, item: GalleryItem) -> None:
        self._selected = item
        self.selected_id = item.id
        self._set_details_visible(True)
        self._populating = True
        self.name_edit.setText(item.display_name)
        self.date_edit.setText(item.display_date.astimezone().strftime("%Y-%m-%d %H:%M:%S"))
        blocker = QSignalBlocker(self.item_format)
        self.item_format.setCurrentIndex(self.item_format.findData(item.image_format.value))
        del blocker
        self._populating = False
        self.selected_name.setText(item.display_name)
        self.selected_name.setToolTip(item.display_name)
        self.created_label.setText(item.created_at.astimezone().strftime("%Y-%m-%d · %H:%M:%S"))
        self.size_label.setText(f"{item.width}×{item.height}")
        self.format_value_label.setText(item.image_format.value)
        self.file_info.setText(f"FILE · {item.file_path.name}")
        self.file_info.setToolTip(str(item.file_path))
        self.metadata_status.clear()
        self._select_table_id(item.id)
        if self.coordinator is not None:
            self.coordinator.load_preview(item)

    def _select_table_id(self, item_id: str) -> None:
        blocker = QSignalBlocker(self.table)
        self.table.clearSelection()
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).data(Qt.ItemDataRole.UserRole) == item_id:
                self.table.selectRow(row)
                break
        del blocker

    def _preview_loaded(self, item_id: str, _generation: int, image) -> None:
        if self._selected is not None and self._selected.id == item_id:
            self.preview.set_image(image)

    def _preview_failed(self, item_id: str, _generation: int, error: str) -> None:
        if self._selected is not None and self._selected.id == item_id:
            self.preview.clear_image()
            self.metadata_status.setText(error)

    def _set_details_visible(self, visible: bool) -> None:
        self.empty_label.setVisible(not visible)
        self.detail_scroll.setVisible(visible)
        self.details.setVisible(visible)
        self.open_button.setEnabled(visible)
        self.open_neural_button.setEnabled(visible)
        self.open_reconstruction_button.setEnabled(visible)
        self.export_button.setEnabled(visible and self.selected_id not in self._trash_pending)
        self.delete_button.setEnabled(visible and self.selected_id not in self._trash_pending)
        editable = visible and not self.trash_toggle.isChecked() and self.selected_id not in self._trash_pending
        for control in (self.name_edit, self.date_edit, self.item_format):
            control.setEnabled(editable)
        self.trash_button.setEnabled(visible and self.selected_id not in self._trash_pending)
        if not visible:
            self.preview.clear_image()

    def _clear_selection(self) -> None:
        self._selected = None
        self.selected_id = None
        self._set_details_visible(False)
        self.selected_name.clear()
        self.created_label.setText("—")
        self.size_label.setText("—")
        self.format_value_label.setText("—")
        self.file_info.clear()
        self.metadata_status.clear()

    def _previous_page(self) -> None:
        if self.page_number > 1:
            self.page_number -= 1
            self._dirty = True
            self.reload(force=True)

    def _next_page(self) -> None:
        self.page_number += 1
        self._dirty = True
        self.reload(force=True)

    def _open_selected(self) -> None:
        if self._selected is not None:
            self.open_requested.emit(self._selected)

    def _trash_view_changed(self, checked: bool) -> None:
        self._metadata_timer.stop()
        self._metadata_save()
        self.trash_button.setText("[ RESTORE ]" if checked else "[ DELETE ]")
        self.trash_button.setToolTip("Restore selected image" if checked else "Move selected image to recoverable trash")
        self.trash_button.setAccessibleName(self.trash_button.toolTip())
        self.delete_button.setVisible(checked)
        self._clear_selection()
        self._query_now()

    def _confirm_trash(self, item: GalleryItem) -> bool:
        from .settings_view import SettingsDecisionDialog
        dialog = SettingsDecisionDialog("Move to trash", f"Move {item.display_name} to trash? The file is kept and can be restored from TRASH.", (("CANCEL", "cancel"), ("MOVE TO TRASH", "trash")), self)
        dialog.exec()
        return dialog.choice == "trash"

    def _trash_selected(self) -> None:
        item = self._selected
        if item is None or self.coordinator is None or item.id in self._trash_pending:
            return
        trashed = not self.trash_toggle.isChecked()
        if trashed and not self._confirm_trash(item):
            return
        self._metadata_timer.stop()
        self._metadata_save()
        self._trash_pending.add(item.id)
        self._batch_errors = []
        self._sync_batch_controls()
        self._set_details_visible(True)
        self.coordinator.set_trashed(item.id, trashed)

    def _trash_changed(self, item: GalleryItem) -> None:
        self.checked_items.pop(item.id, None)
        if self.selected_id == item.id:
            self._clear_selection()
        self._finish_mutation(item.id)

    def export_selected(self):
        if self._selected is not None and self.selected_id not in self._trash_pending:
            self.export_requested.emit(self._selected)

    def _check_item(self, item, checked):
        if checked:
            self.checked_items[item.id] = item
        else:
            self.checked_items.pop(item.id, None)
        self._sync_batch_controls()

    def _select_page_checks(self):
        for row in range(self.table.rowCount()):
            check = self.table.cellWidget(row, 2)
            if check.isEnabled():
                check.setChecked(True)

    def _clear_checks(self):
        self.checked_items.clear()
        for row in range(self.table.rowCount()):
            check = self.table.cellWidget(row, 2)
            if check is not None:
                check.setChecked(False)
        self._sync_batch_controls()

    def _sync_batch_controls(self):
        count = len(self.checked_items)
        busy = bool(self._trash_pending)
        self.checked_label.setText(f"{count} SELECTED")
        self.batch_trash_button.setText("[ RESTORE SELECTED ]" if self.trash_toggle.isChecked() else "[ MOVE TO TRASH ]")
        self.batch_trash_button.setEnabled(count > 0 and not busy)
        self.batch_delete_button.setVisible(self.trash_toggle.isChecked())
        self.batch_delete_button.setEnabled(count > 0 and not busy)
        self.select_page_button.setEnabled(not busy)
        for row in range(self.table.rowCount()):
            check = self.table.cellWidget(row, 2)
            if check is not None:
                check.setEnabled(not busy)

    def _confirm_batch(self, items, permanent):
        from .settings_view import SettingsDecisionDialog
        action = "DELETE PERMANENTLY" if permanent else "MOVE TO TRASH"
        names = "\n".join(item.display_name for item in items[:5])
        if len(items) > 5:
            names += f"\n…and {len(items) - 5} more"
        detail = "Files will be removed and cannot be restored." if permanent else "These images can be restored from Trash."
        dialog = SettingsDecisionDialog(action, f"{action}: {len(items)} image(s)?\n{names}\n\n{detail}", (("CANCEL", "cancel"), (action, "confirm")), self)
        dialog.exec()
        return dialog.choice == "confirm"

    def _delete_selected(self):
        if self._selected is not None:
            self._change_items([self._selected], True)

    def _change_checked(self, permanent):
        self._change_items(list(self.checked_items.values()), permanent)

    def _change_items(self, items, permanent):
        if not items or self.coordinator is None or self._trash_pending:
            return
        in_trash = self.trash_toggle.isChecked()
        if permanent and not in_trash:
            return
        if (permanent or not in_trash) and not self._confirm_batch(items, permanent):
            return
        self._metadata_timer.stop()
        self._metadata_save()
        self._batch_ids = {item.id for item in items}
        self._batch_errors = []
        self._trash_pending.update(self._batch_ids)
        self._sync_batch_controls()
        self._set_details_visible(self._selected is not None)
        for item in items:
            if permanent:
                self.coordinator.delete_permanently(item.id)
            else:
                self.coordinator.set_trashed(item.id, not in_trash)

    def _item_deleted(self, item_id):
        self.checked_items.pop(item_id, None)
        if self.selected_id == item_id:
            self._clear_selection()
        self._finish_mutation(item_id)

    def _mutation_failed(self, item_id, error):
        self._batch_errors.append(error)
        self._metadata_failed(error)
        self._finish_mutation(item_id)

    def _finish_mutation(self, item_id):
        self._trash_pending.discard(item_id)
        self._batch_ids.discard(item_id)
        if self._batch_ids:
            return
        self._sync_batch_controls()
        self._set_details_visible(self._selected is not None)
        message = "Gallery updated" if not self._batch_errors else f"Some images could not be updated ({len(self._batch_errors)}): {self._batch_errors[0]}"
        self.status_message.emit(message)
        self.reload(force=True)
        self._show_error("\n".join(self._batch_errors))

    def _open_selected_neural(self) -> None:
        if self._selected is not None:
            self.open_neural_requested.emit(self._selected)

    def _open_selected_reconstruction(self) -> None:
        if self._selected is not None:
            self.open_reconstruction_requested.emit(self._selected)

    def _schedule_metadata(self, field: str) -> None:
        if self._populating or self._selected is None or self.coordinator is None:
            return
        self._metadata_field = field
        self._metadata_timer.start(400)

    def _metadata_save(self) -> None:
        if self._selected is None or self.coordinator is None or self._metadata_field is None:
            return
        field = self._metadata_field
        self._metadata_field = None
        self.metadata_status.setText("[ SAVE ] SAVING...")
        if field == "name":
            self.coordinator.update_name(self._selected.id, self.name_edit.text())
            return
        try:
            value = datetime.strptime(
                self.date_edit.text().strip(), "%Y-%m-%d %H:%M:%S"
            ).astimezone()
        except ValueError:
            self.metadata_status.setText("Date must use YYYY-MM-DD HH:MM:SS")
            return
        self.coordinator.update_date(self._selected.id, value)

    def _format_changed(self, _index: int) -> None:
        if self._populating or self._selected is None or self.coordinator is None:
            return
        target = self.item_format.currentData()
        if target is None or str(target) == self._selected.image_format.value:
            return
        self.metadata_status.setText("[ SAVE ] CONVERTING...")
        self.coordinator.convert_format(self._selected.id, ImageFormat(str(target)))

    def _metadata_saved(self, item: GalleryItem) -> None:
        # A completed save must not pull selection back from a newer item.
        if self._selected is not None and self._selected.id == item.id:
            self._selected = item
            self.selected_id = item.id
            self.metadata_status.setText("SAVED AUTOMATICALLY")
        self.status_message.emit(f"Gallery metadata updated: {item.display_name}")
        self._dirty = True
        self.reload(force=True)

    def _metadata_failed(self, error: str) -> None:
        self._set_details_visible(self._selected is not None)
        # Restore controls from the selected shared item after a rejected write.
        item = self._selected
        if item is not None:
            self._populating = True
            self.name_edit.setText(item.display_name)
            self.date_edit.setText(
                item.display_date.astimezone().strftime("%Y-%m-%d %H:%M:%S")
            )
            blocker = QSignalBlocker(self.item_format)
            self.item_format.setCurrentIndex(
                self.item_format.findData(item.image_format.value)
            )
            del blocker
            self._populating = False
        self.metadata_status.setText(error)

    def _show_error(self, text: str) -> None:
        self.error_label.setText(text)
        self.error_label.setVisible(bool(text))

    def close(self) -> None:
        self._query_timer.stop()
        self._metadata_timer.stop()
        self._metadata_save()
        if self.coordinator is not None:
            self.coordinator.close()


__all__ = ["GalleryView", "truncate_gallery_name"]
