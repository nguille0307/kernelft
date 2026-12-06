"""Shared test hygiene.

Qt tests create a MainWindow (and dialogs) per test and only ``close()`` them. Closing
hides a widget but does not destroy it, and signal lambdas keep the Python wrappers
alive, so hundreds of hidden windows used to accumulate. Every later stylesheet change
then repolished all of them, which made the suite slower with each test.
"""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _destroy_closed_top_level_widgets():
    yield
    try:
        from PySide6.QtCore import QCoreApplication, QEvent
        from PySide6.QtWidgets import QApplication
    except ImportError:  # pragma: no cover - Qt is a hard dependency of the app
        return
    application = QApplication.instance()
    if not isinstance(application, QApplication):
        return
    hidden = [widget for widget in application.topLevelWidgets() if not widget.isVisible()]
    for widget in hidden:
        widget.deleteLater()
    if hidden:
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
