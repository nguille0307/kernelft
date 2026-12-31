import os
import re
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from kernelft.ui.qt.app import create_application, load_stylesheet
from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView


@pytest.mark.parametrize("text_scale", [1, 2])
def test_neural_controls_remain_reachable_in_short_window(text_scale):
    app = create_application(["neural-layout"])
    previous = app.styleSheet()
    app.setStyleSheet(re.sub(r"font-size: (\d+)px", lambda m: f"font-size: {int(m[1]) * text_scale}px", load_stylesheet()))
    view = NeuralEdgeView()
    view.resize(700, 300)
    view.show()
    assert view.cancel_button.isHidden() and view.progress.isHidden()   # nothing to stop yet
    view.set_busy(True)                                                 # worst case: every control visible
    try:
        app.processEvents()
        scroll = view.controls_scroll
        assert scroll.verticalScrollBar().maximum() > 0
        for control in (view.interpretation, view.threshold, view.width, view.preset_button, view.preview_button, view.apply_button, view.export_button, view.cancel_button, view.return_button):
            target = control.mapTo(scroll.widget(), control.rect().center())
            scroll.ensureVisible(target.x(), target.y())
            app.processEvents()
            center = control.mapTo(scroll.viewport(), control.rect().center())
            assert scroll.viewport().rect().contains(center), control.objectName()
        view.set_busy(False)
        assert view.cancel_button.isHidden() and view.progress.isHidden()
    finally:
        view.close()
        app.setStyleSheet(previous)
