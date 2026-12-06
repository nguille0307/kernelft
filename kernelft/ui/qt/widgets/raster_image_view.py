"""Native Qt raster surface with a persistent, non-destructive zone overlay."""

from __future__ import annotations

import numpy as np
from PySide6.QtCore import Property, QPoint, QPointF, QRect, QRectF, Qt, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QImage,
    QPainter,
    QPen,
    QPixmap,
    QResizeEvent,
    QShowEvent,
)
from PySide6.QtWidgets import (
    QGraphicsObject,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QWidget,
)


def bgr_to_qimage(image_bgr: np.ndarray) -> QImage:
    """Return an owning RGB QImage without changing the uint8 BGR source."""
    source = np.asarray(image_bgr)
    if source.dtype != np.uint8:
        raise ValueError("Qt preview expects a uint8 BGR image")
    if source.ndim != 3 or source.shape[2] != 3 or source.size == 0:
        raise ValueError("Qt preview expects a non-empty HxWx3 BGR image")

    source = np.ascontiguousarray(source)
    height, width, _channels = source.shape
    image = QImage(
        source.data, width, height, int(source.strides[0]), QImage.Format.Format_BGR888,
    )
    # Conversion allocates owning storage and uses Qt's native channel swap.
    # Preserve the public RGB888 format as well as independence from the source.
    return image.convertToFormat(QImage.Format.Format_RGB888)


class ZoneOverlayItem(QGraphicsObject):
    """Draw selection geometry above the pixmap without changing raster pixels."""

    GRID_COLOR = QColor(0, 215, 255, 190)
    SELECTED_COLOR = QColor(255, 193, 7, 78)
    SELECTED_EDGE = QColor(255, 193, 7, 220)
    MASK_COLOR = QColor(255, 193, 7, 92)
    RECTANGLE_COLOR = QColor(255, 193, 7, 235)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._source_size = (0, 0)
        self._mode: str | None = None
        self._cells: frozenset[tuple[int, int]] = frozenset()
        self._grid_size = 0
        self._mask_image: QImage | None = None
        self._grid_cache_image: QImage | None = None
        self._selection_rect: tuple[int, int, int, int] | None = None
        self.setZValue(10.0)
        self.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        self.hide()

    @property
    def source_size(self) -> tuple[int, int]:
        return self._source_size

    def boundingRect(self) -> QRectF:  # noqa: N802
        width, height = self._source_size
        return QRectF(0.0, 0.0, float(width), float(height))

    def set_source_size(self, width: int, height: int) -> None:
        next_size = (int(width), int(height))
        if next_size == self._source_size:
            return
        self.prepareGeometryChange()
        self._source_size = next_size
        self._rebuild_grid_cache()
        self.update()

    def set_overlay(
        self,
        mode: str | None = None,
        cells: frozenset[tuple[int, int]] | set[tuple[int, int]] = frozenset(),
        grid_size: int = 0,
        mask: np.ndarray | None = None,
    ) -> None:
        self._mode = mode
        self._cells = frozenset(cells)
        self._grid_size = int(grid_size)
        self._mask_image = self._mask_to_image(mask) if mode == "pixel" else None
        self._rebuild_grid_cache()
        if mode is None:
            self._selection_rect = None
        visible = bool(mode and self._source_size[0] > 0 and self._source_size[1] > 0)
        self.setVisible(visible)
        self.update()

    def set_selection_rect(
        self,
        rectangle: tuple[int, int, int, int] | None,
    ) -> None:
        self._selection_rect = rectangle
        visible = bool(
            rectangle is not None
            and self._source_size[0] > 0
            and self._source_size[1] > 0
        )
        if visible:
            self.setVisible(True)
        elif self._mode is None:
            self.setVisible(False)
        self.update()

    @staticmethod
    def _mask_to_image(mask: np.ndarray | None) -> QImage | None:
        if mask is None:
            return None
        array = np.asarray(mask, dtype=np.bool_)
        if array.ndim != 2 or not array.size:
            return None
        image = QImage(
            int(array.shape[1]), int(array.shape[0]), QImage.Format.Format_ARGB32,
        )
        if not array.any():
            image.fill(Qt.GlobalColor.transparent)
            return image
        # Write directly into owning QImage storage. ARGB32 is a native-endian
        # 0xAARRGGBB word; one linear pass replaces four boolean-index scans.
        pixels = np.ndarray(
            array.shape, dtype=np.uint32, buffer=image.bits(),
            strides=(image.bytesPerLine(), 4),
        )
        np.multiply(array, np.uint32(ZoneOverlayItem.MASK_COLOR.rgba()), out=pixels)
        return image

    def _rebuild_grid_cache(self) -> None:
        """Rasterize dense overlays once so repaints stay cheap at grids above 48."""
        self._grid_cache_image = None
        width, height = self._source_size
        size = self._grid_size
        if self._mode != "grid" or size <= 48 or width < 1 or height < 1:
            return
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        cell_width = width / size
        cell_height = height / size
        painter.setPen(QPen(self.GRID_COLOR, 0.0))
        for index in range(size + 1):
            x = min(float(width), index * cell_width)
            y = min(float(height), index * cell_height)
            painter.drawLine(QPointF(x, 0.0), QPointF(x, float(height)))
            painter.drawLine(QPointF(0.0, y), QPointF(float(width), y))
        for row, column in self._cells:
            if not (0 <= row < size and 0 <= column < size):
                continue
            rectangle = QRectF(
                column * cell_width, row * cell_height, cell_width, cell_height
            )
            painter.fillRect(rectangle, self.SELECTED_COLOR)
            painter.setPen(QPen(self.SELECTED_EDGE, 0.0))
            painter.drawRect(rectangle)
        painter.end()
        self._grid_cache_image = image

    def paint(self, painter: QPainter, _option, _widget=None) -> None:
        width, height = self._source_size
        if width < 1 or height < 1 or (
            self._mode is None and self._selection_rect is None
        ):
            return
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        if self._mode == "pixel":
            if self._mask_image is not None:
                painter.drawImage(QPointF(0.0, 0.0), self._mask_image)
        else:
            size = self._grid_size
            if self._grid_cache_image is not None:
                painter.drawImage(QPointF(0.0, 0.0), self._grid_cache_image)
            elif size > 0:
                cell_width = width / size
                cell_height = height / size
                painter.setPen(QPen(self.GRID_COLOR, 0.0))
                for index in range(size + 1):
                    x = min(float(width), index * cell_width)
                    y = min(float(height), index * cell_height)
                    painter.drawLine(QPointF(x, 0.0), QPointF(x, float(height)))
                    painter.drawLine(QPointF(0.0, y), QPointF(float(width), y))
                for row, column in self._cells:
                    if not (0 <= row < size and 0 <= column < size):
                        continue
                    rect = QRectF(
                        column * cell_width, row * cell_height, cell_width, cell_height,
                    )
                    painter.fillRect(rect, self.SELECTED_COLOR)
                    painter.setPen(QPen(self.SELECTED_EDGE, 0.0))
                    painter.drawRect(rect)
        if self._selection_rect is not None:
            x0, y0, x1, y1 = self._selection_rect
            rectangle = QRectF(
                min(x0, x1), min(y0, y1),
                max(1, abs(x1 - x0) + 1), max(1, abs(y1 - y0) + 1),
            )
            pen = QPen(self.RECTANGLE_COLOR, 0.0, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rectangle)


class RasterImageView(QGraphicsView):
    """FIT-only native renderer with persistent pixmap and overlay items."""

    pointer_event = Signal(str, object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._empty_color = QColor("#7690ad")
        self._source_size: tuple[int, int] | None = None
        self._selection_enabled = False
        self._dragging = False
        self._rectangle_dragging = False
        self._rectangle_start: tuple[int, int] | None = None
        self._rectangle_previous: tuple[int, int] | None = None
        self.setObjectName("raster-image-view")
        self.setProperty("role", "raster-image-view")
        self.setFrameStyle(0)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setMouseTracking(True)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)

        self._scene = QGraphicsScene(self)
        self._scene.setItemIndexMethod(QGraphicsScene.ItemIndexMethod.NoIndex)
        self.setScene(self._scene)

        self._pixmap_item = QGraphicsPixmapItem()
        self._pixmap_item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        self._scene.addItem(self._pixmap_item)

        self._overlay_item = ZoneOverlayItem()
        self._scene.addItem(self._overlay_item)

        self._empty_item = QGraphicsSimpleTextItem("[ NO IMAGE LOADED ]")
        self._empty_item.setFont(self.font())
        self._empty_item.setBrush(QBrush(self._empty_color))
        self._scene.addItem(self._empty_item)
        self._layout_empty_state()

    @Property(QColor)
    def emptyColor(self) -> QColor:  # noqa: N802 - Qt property name
        return self._empty_color

    @emptyColor.setter
    def emptyColor(self, color: QColor) -> None:  # noqa: N802
        self._empty_color = QColor(color)
        self._empty_item.setBrush(QBrush(self._empty_color))
        self.viewport().update()

    @property
    def pixmap_item(self) -> QGraphicsPixmapItem:
        return self._pixmap_item

    @property
    def overlay_item(self) -> ZoneOverlayItem:
        return self._overlay_item

    @property
    def source_size(self) -> tuple[int, int] | None:
        """Return source width and height; the display never rewrites them."""
        return self._source_size

    @property
    def has_image(self) -> bool:
        return self._source_size is not None and not self._pixmap_item.pixmap().isNull()

    def set_image(self, image_bgr: np.ndarray) -> None:
        """Replace only the persistent item's pixmap and preserve source pixels."""
        image = bgr_to_qimage(image_bgr)
        pixmap = QPixmap.fromImage(image)
        if pixmap.isNull():
            raise ValueError("Qt could not create a pixmap from the BGR image")
        size_changed = self._source_size != (image.width(), image.height())
        self._pixmap_item.setPixmap(pixmap)
        self._source_size = (image.width(), image.height())
        self._overlay_item.set_source_size(image.width(), image.height())
        if size_changed:
            self._scene.setSceneRect(QRectF(self._pixmap_item.boundingRect()))
        self._empty_item.hide()
        if size_changed:
            self.fit_image()

    def clear_image(self) -> None:
        self._pixmap_item.setPixmap(QPixmap())
        self._source_size = None
        self._overlay_item.set_source_size(0, 0)
        self._overlay_item.set_overlay()
        self.resetTransform()
        self._empty_item.show()
        self._layout_empty_state()

    def set_selection_enabled(self, enabled: bool) -> None:
        self._selection_enabled = bool(enabled)
        if not enabled:
            self._dragging = False
            self._rectangle_dragging = False
            self._rectangle_start = None
            self._rectangle_previous = None

    @property
    def selection_enabled(self) -> bool:
        return self._selection_enabled

    def set_overlay(
        self,
        *,
        mode: str | None = None,
        cells: frozenset[tuple[int, int]] | set[tuple[int, int]] = frozenset(),
        grid_size: int = 0,
        mask: np.ndarray | None = None,
    ) -> None:
        self._overlay_item.set_overlay(mode, cells, grid_size, mask)

    def clear_overlay(self) -> None:
        self._overlay_item.set_overlay()
        self._overlay_item.set_selection_rect(None)

    def set_selection_rect(
        self,
        rectangle: tuple[int, int, int, int] | None,
    ) -> None:
        self._overlay_item.set_selection_rect(rectangle)

    def fit_image(self) -> None:
        """Center the full pixmap with KeepAspectRatio and smooth sampling."""
        if not self.has_image or self.viewport().width() < 2 or self.viewport().height() < 2:
            return
        self.resetTransform()
        self.fitInView(self._pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)

    def display_rect(self):
        """Return the fitted raster bounds in viewport coordinates."""
        if not self.has_image:
            return QRect()
        return self.mapFromScene(self._pixmap_item.sceneBoundingRect()).boundingRect()

    def image_point_at(self, viewport_point: QPoint) -> QPointF | None:
        """Map a viewport point through letterboxing/FIT into image coordinates."""
        if not self.has_image:
            return None
        scene_point = self.mapToScene(viewport_point)
        image_point = self._pixmap_item.mapFromScene(scene_point)
        if not self._pixmap_item.boundingRect().contains(image_point):
            return None
        return image_point

    def _image_point_from_event(self, event) -> tuple[int, int] | None:
        position = event.position().toPoint()
        point = self.image_point_at(position)
        if point is None or self._source_size is None:
            return None
        width, height = self._source_size
        x = min(width - 1, max(0, int(point.x())))
        y = min(height - 1, max(0, int(point.y())))
        return x, y

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if self._selection_enabled and event.button() == Qt.MouseButton.RightButton:
            point = self._image_point_from_event(event)
            if point is not None:
                self._rectangle_dragging = True
                self._rectangle_start = point
                self._rectangle_previous = point
                self.pointer_event.emit("rectangle-start", point)
                event.accept()
                return
        if self._selection_enabled and event.button() == Qt.MouseButton.LeftButton:
            point = self._image_point_from_event(event)
            if point is not None:
                self._dragging = True
                self.pointer_event.emit("down", point)
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._selection_enabled and self._rectangle_dragging:
            point = self._image_point_from_event(event)
            if point is not None:
                self._rectangle_previous = point
                self.pointer_event.emit("rectangle-move", point)
            event.accept()
            return
        if self._selection_enabled and self._dragging:
            self.pointer_event.emit("move", self._image_point_from_event(event))
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if (
            self._selection_enabled
            and self._rectangle_dragging
            and event.button() == Qt.MouseButton.RightButton
        ):
            self._rectangle_dragging = False
            point = self._image_point_from_event(event) or self._rectangle_previous
            start = self._rectangle_start
            self._rectangle_start = None
            self._rectangle_previous = None
            if start is not None and point is not None:
                self.pointer_event.emit("rectangle-end", (start, point))
            event.accept()
            return
        if self._selection_enabled and self._dragging and event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            self.pointer_event.emit("up", None)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _layout_empty_state(self) -> None:
        width = max(1, self.viewport().width())
        height = max(1, self.viewport().height())
        self._scene.setSceneRect(0.0, 0.0, float(width), float(height))
        bounds = self._empty_item.boundingRect()
        self._empty_item.setPos((width - bounds.width()) / 2.0, (height - bounds.height()) / 2.0)

    def resizeEvent(self, event: QResizeEvent) -> None:  # noqa: N802
        super().resizeEvent(event)
        if self.has_image:
            self.fit_image()
        else:
            self._layout_empty_state()

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802
        super().showEvent(event)
        if self.has_image:
            self.fit_image()
        else:
            self._layout_empty_state()


__all__ = ["RasterImageView", "ZoneOverlayItem", "bgr_to_qimage"]
