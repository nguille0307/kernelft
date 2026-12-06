import os
from pathlib import Path
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtTest import QSignalSpy

from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController, QtImageLoadCoordinator
from kernelft.ui.qt.main_window import MainWindow


def _wait_for_signal(application, spy: QSignalSpy, timeout: float = 1.0) -> bool:
    """Pump the real GUI queue while Python worker code can release the GIL."""
    deadline = time.perf_counter() + timeout
    while spy.count() == 0 and time.perf_counter() < deadline:
        application.processEvents()
        time.sleep(0.005)
    application.processEvents()
    return spy.count() > 0


class DelayedReader:
    def read(self, path: Path) -> np.ndarray:
        if path.name == "obsolete.png":
            time.sleep(0.2)
            value = 10
        else:
            time.sleep(0.01)
            value = 220
        return np.full((12, 18, 3), value, dtype=np.uint8)


def test_qt_image_load_coordinator_installs_only_latest_result():
    application = create_application(["qt-load-coordinator-test"])
    controller = QtDocumentController(DelayedReader())
    coordinator = QtImageLoadCoordinator(controller)
    loaded = QSignalSpy(coordinator.document_loaded)

    coordinator.load(Path("obsolete.png"))
    latest_generation = coordinator.load(Path("latest.png"))
    assert latest_generation == 2
    assert _wait_for_signal(application, loaded)
    assert coordinator.wait_for_done(1000)
    application.processEvents()

    assert loaded.count() == 1
    document = controller.document
    assert document is not None
    assert document.source_path == Path("latest.png")
    assert np.all(document.current == 220)
    coordinator.close()


def test_qt_image_load_coordinator_reports_latest_failure_only():
    application = create_application(["qt-load-error-test"])

    class FailingReader:
        def read(self, path: Path) -> np.ndarray:
            raise ValueError(f"unreadable: {path.name}")

    coordinator = QtImageLoadCoordinator(
        QtDocumentController(FailingReader())
    )
    failed = QSignalSpy(coordinator.load_failed)
    coordinator.load(Path("broken.png"))
    assert _wait_for_signal(application, failed)

    assert failed.count() == 1
    assert failed.at(0)[0] == Path("broken.png")
    assert "ValueError: unreadable: broken.png" in failed.at(0)[1]
    coordinator.close()


def test_main_window_interactive_load_returns_before_decode_finishes():
    application = create_application(["qt-window-worker-test"])

    class SlowReader:
        def read(self, path: Path) -> np.ndarray:
            time.sleep(0.3)
            return np.full((20, 30, 3), 42, dtype=np.uint8)

    window = MainWindow(QtDocumentController(SlowReader()))
    assert window.load_coordinator is not None
    loaded = QSignalSpy(window.load_coordinator.document_loaded)

    started = time.perf_counter()
    assert window.request_load(Path("slow.png"))
    returned_in = time.perf_counter() - started

    assert returned_in < 0.1
    assert window.editor_preview.source_label.full_text.endswith("| LOADING")
    assert _wait_for_signal(application, loaded)
    assert window.editor_preview.source_label.full_text == (
        "SOURCE slow.png | 30x20 | BGR"
    )
    assert window.preview_view.source_size == (30, 20)
    window.close()
