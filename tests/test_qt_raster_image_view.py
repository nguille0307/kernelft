import gc
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QImage, QPainter

from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.widgets import AsciiElidedLabel, RasterImageView, bgr_to_qimage
from kernelft.ui.qt.widgets.raster_image_view import ZoneOverlayItem


def test_native_conversion_matches_every_pixel_for_strided_odd_width_inputs():
    source = np.random.default_rng(12).integers(0, 256, (11, 17, 3), dtype=np.uint8)
    for array in (source, source[::-1, ::-2], source.transpose(1, 0, 2)):
        expected = array.copy()
        image = bgr_to_qimage(array)
        assert image.format() == QImage.Format.Format_RGB888
        for y, x in np.ndindex(expected.shape[:2]):
            assert image.pixelColor(x, y).getRgb()[:3] == tuple(int(v) for v in expected[y, x, ::-1])
    source.fill(0)
    gc.collect()
    for y, x in np.ndindex(expected.shape[:2]):
        assert image.pixelColor(x, y).getRgb()[:3] == tuple(int(v) for v in expected[y, x, ::-1])


def test_packed_overlay_matches_argb_pixels_and_painted_output():
    create_application(["qt-overlay-pixels"])
    random_mask = np.random.default_rng(23).integers(0, 2, (13, 19), dtype=np.uint8).astype(bool)
    for mask in (random_mask.copy(), random_mask[::-1, ::-2], np.zeros((7, 9), bool), np.ones((7, 9), bool)):
        expected = mask.copy()
        actual = ZoneOverlayItem._mask_to_image(mask)
        reference = QImage(actual.size(), QImage.Format.Format_ARGB32)
        reference.fill(Qt.GlobalColor.transparent)
        for y, x in np.ndindex(expected.shape):
            if expected[y, x]:
                reference.setPixelColor(x, y, ZoneOverlayItem.MASK_COLOR)
        assert actual == reference
        # Compare the composited image too: transparency must remain exact.
        painted = []
        for overlay in (reference, actual):
            target = QImage(actual.size(), QImage.Format.Format_RGB32)
            target.fill(Qt.GlobalColor.white)
            painter = QPainter(target)
            painter.drawImage(0, 0, overlay)
            painter.end()
            painted.append(target)
        assert painted[0] == painted[1]
        mask[:] = False
        assert actual == reference


def test_same_size_frame_preserves_fit_and_dimension_change_refits():
    application = create_application(["qt-raster-fit"])
    view = RasterImageView()
    view.resize(400, 300)
    view.show()
    application.processEvents()
    view.set_image(np.zeros((97, 151, 3), np.uint8))
    transform = view.transform()
    bounds = view.display_rect()
    view.set_image(np.full((97, 151, 3), 127, np.uint8))
    assert view.transform() == transform
    assert view.display_rect() == bounds
    assert view.pixmap_item.pixmap().toImage().pixelColor(0, 0).red() == 127
    view.set_image(np.zeros((251, 71, 3), np.uint8))
    assert view.transform() != transform
    assert view.display_rect().height() <= view.viewport().height() + 2
    view.close()


def test_bgr_to_qimage_owns_rgb_pixels_and_preserves_the_source():
    source = np.array(
        [[[10, 20, 30], [40, 50, 60]], [[70, 80, 90], [100, 110, 120]]],
        dtype=np.uint8,
    )
    unchanged = source.copy()
    image = bgr_to_qimage(source)

    assert image.width() == 2
    assert image.height() == 2
    assert image.pixelColor(0, 0).getRgb()[:3] == (30, 20, 10)
    assert image.pixelColor(1, 1).getRgb()[:3] == (120, 110, 100)
    assert np.array_equal(source, unchanged)

    source.fill(0)
    del source
    gc.collect()
    assert image.pixelColor(0, 0).getRgb()[:3] == (30, 20, 10)


def test_bgr_to_qimage_accepts_non_contiguous_bgr_and_rejects_other_shapes():
    source = np.arange(5 * 7 * 3, dtype=np.uint8).reshape(5, 7, 3)
    non_contiguous = source[:, ::2]
    assert not non_contiguous.flags.c_contiguous
    image = bgr_to_qimage(non_contiguous)
    assert image.size().toTuple() == (4, 5)

    with np.testing.assert_raises_regex(ValueError, "uint8 BGR"):
        bgr_to_qimage(source.astype(np.float32))
    with np.testing.assert_raises_regex(ValueError, "HxWx3 BGR"):
        bgr_to_qimage(np.zeros((5, 7), dtype=np.uint8))


def test_raster_view_keeps_full_resolution_item_and_refits_without_recreation():
    application = create_application(["qt-raster-test"])
    view = RasterImageView()
    view.resize(640, 420)
    view.show()
    application.processEvents()

    source = np.empty((2252, 4000, 3), dtype=np.uint8)
    source[:, :, 0] = np.arange(4000, dtype=np.uint16)
    source[:, :, 1] = np.arange(2252, dtype=np.uint16)[:, None]
    source[:, :, 2] = source[:, :, 0] ^ source[:, :, 1]
    unchanged_samples = source[(0, 1000, 2251), (0, 2000, 3999)].copy()
    persistent_item = view.pixmap_item
    view.set_image(source)
    application.processEvents()

    assert view.pixmap_item is persistent_item
    assert view.source_size == (4000, 2252)
    assert persistent_item.pixmap().size().toTuple() == (4000, 2252)
    assert persistent_item.transformationMode() == Qt.TransformationMode.SmoothTransformation
    fitted = view.display_rect()
    assert fitted.width() <= view.viewport().width() + 2
    assert fitted.height() <= view.viewport().height() + 2
    assert abs((fitted.width() / fitted.height()) - (4000 / 2252)) < 0.02

    center = view.image_point_at(view.viewport().rect().center())
    assert center is not None
    x_per_view_pixel = 4000 / fitted.width()
    y_per_view_pixel = 2252 / fitted.height()
    assert abs(center.x() - 2000) <= x_per_view_pixel + 0.5
    assert abs(center.y() - 1126) <= y_per_view_pixel + 0.5
    assert view.image_point_at(QPoint(0, 0)) is None

    view.resize(420, 640)
    application.processEvents()
    assert view.pixmap_item is persistent_item
    assert persistent_item.pixmap().size().toTuple() == (4000, 2252)
    assert np.array_equal(
        source[(0, 1000, 2251), (0, 2000, 3999)], unchanged_samples
    )
    view.close()


def test_qt_load_display_reuses_processor_and_shared_document(tmp_path):
    application = create_application(["qt-load-display-test"])
    source = np.zeros((96, 144, 3), dtype=np.uint8)
    source[:, :, 0] = 20
    source[:, :, 1] = 110
    source[:, :, 2] = 230
    path = Path(tmp_path) / "phase-2-source.png"
    assert cv2.imwrite(str(path), source)

    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    window.resize(1000, 640)
    window.show()
    application.processEvents()
    assert window.editor_preview.open_button.isEnabled()
    assert window.load_path(path)
    application.processEvents()

    document = controller.document
    assert document is not None
    assert document.source_path == path
    assert document.state.cursor == 0
    assert document.state.operation_count == 0
    assert np.array_equal(document.source, source)
    assert np.array_equal(document.current, source)
    assert window.preview_view.source_size == (144, 96)
    assert window.preview_view.pixmap_item.pixmap().size().toTuple() == (144, 96)
    source_label = window.findChild(AsciiElidedLabel, "preview-source")
    assert source_label.full_text == (
        "SOURCE phase-2-source.png | 144x96 | BGR"
    )
    assert window.status_label.text() == "[ OK    ]"
    assert "IMAGE 144x96" in window.status_context_label.text()
    window.close()
