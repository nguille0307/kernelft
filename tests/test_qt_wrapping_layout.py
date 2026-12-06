import os
import re
import pytest
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRect
from PySide6.QtWidgets import QWidget, QPushButton
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.app import load_stylesheet
from kernelft.ui.qt.views.gallery_view import GalleryView
from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView
from kernelft.ui.qt.views.editor_preview import EditorPreviewPane
from kernelft.ui.qt.views.editor_inspector import EditorInspectorPane
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.widgets.wrapping_layout import WrappingLayout


def test_toolbar_wraps_and_expands_without_overlap():
    app = create_application(["wrapping-toolbar"])
    host = QWidget()
    layout = WrappingLayout(host)
    layout.setContentsMargins(0, 0, 0, 0)
    buttons = [QPushButton(label) for label in ("OPEN IMAGE", "ORIGINAL", "100%")]
    for button in buttons:
        button.setMinimumWidth(100)
        layout.addWidget(button)
    host.show()
    app.processEvents()
    try:
        for width in (220, 600, 220):
            height = layout.heightForWidth(width)
            layout.setGeometry(QRect(0, 0, width, height))
            for index, button in enumerate(buttons):
                assert QRect(0, 0, width, height).contains(button.geometry())
                for other in buttons[index + 1:]:
                    assert not button.geometry().intersects(other.geometry())
            assert (buttons[-1].y() > buttons[0].y()) == (width == 220)
        buttons[0].hide()
        assert layout.heightForWidth(220) < height
    finally:
        host.close()


@pytest.mark.parametrize("scale", [1, 2])
def test_page_toolbars_keep_items_inside_rows(scale):
    app = create_application(["page-toolbar-wrap"])
    previous = app.styleSheet()
    app.setStyleSheet(re.sub(r"font-size: (\d+)px", lambda m: f"font-size: {int(m[1]) * scale}px", load_stylesheet()))
    gallery, neural = GalleryView(None, None), NeuralEdgeView()
    try:
        for view in (gallery, neural):
            view.resize(700, 500)
            view.show()
            app.processEvents()
            for layout in view.findChildren(WrappingLayout):
                rect = layout.geometry()
                items = [layout.itemAt(i) for i in range(layout.count()) if not layout.itemAt(i).isEmpty()]
                for index, item in enumerate(items):
                    assert rect.contains(item.geometry()), (layout.objectName(), item.geometry(), rect)
                    for other in items[index + 1:]:
                        assert not item.geometry().intersects(other.geometry())
    finally:
        gallery.close()
        gallery.hide()
        neural.close()
        app.setStyleSheet(previous)


@pytest.mark.parametrize("scale", [1, 2])
def test_editor_toolbars_wrap_without_overlapping(scale):
    app = create_application(["editor-toolbar-wrap"])
    previous = app.styleSheet()
    app.setStyleSheet(re.sub(r"font-size: (\d+)px", lambda m: f"font-size: {int(m[1]) * scale}px", load_stylesheet()))
    panes = (EditorPreviewPane(), EditorInspectorPane(QtDocumentController(OpenCVImageProcessor())))
    try:
        for pane in panes:
            pane.resize(330, 500)
            pane.show()
            app.processEvents()
            for layout in pane.findChildren(WrappingLayout):
                if not layout.parentWidget().isVisible():
                    continue
                rect = layout.geometry()
                items = [layout.itemAt(i) for i in range(layout.count()) if not layout.itemAt(i).isEmpty()]
                for index, item in enumerate(items):
                    assert rect.contains(item.geometry()), item.widget().objectName()
                    for other in items[index + 1:]:
                        assert not item.geometry().intersects(other.geometry())
        inspector = panes[1]
        if scale == 1:
            assert [inspector.mode_selector.itemText(i) for i in range(3)] == ["EDITOR", "ZONES", "KERNEL"]
            assert inspector.mode_selector.width() <= inspector.width()
        row = inspector.apply_tone_button.parentWidget()
        for button in (inspector.apply_tone_button, inspector.discard_tone_button):
            if inspector.apply_tone_button.y() != inspector.discard_tone_button.y():
                assert abs(button.geometry().center().x() - row.rect().center().x()) <= 1
        if inspector.apply_tone_button.y() == inspector.discard_tone_button.y():
            edges = inspector.apply_tone_button.geometry().united(inspector.discard_tone_button.geometry())
            assert abs(edges.center().x() - row.rect().center().x()) <= 1
    finally:
        for pane in panes:
            pane.close()
        app.setStyleSheet(previous)
