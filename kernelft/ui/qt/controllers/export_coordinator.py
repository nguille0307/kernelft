"""One export at a time; encoding and disk I/O stay off the GUI thread."""
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal

from kernelft.application.image_export import ImageExportService


class _Signals(QObject):
    completed = Signal(object, str)


class _ExportTask(QRunnable):
    def __init__(self, source, request):
        super().__init__()
        self.source, self.request = source, request
        self.signals = _Signals()

    def run(self):
        try:
            path = ImageExportService().save(self.source, self.request)
        except Exception as exc:
            self.signals.completed.emit(None, str(exc))
        else:
            self.signals.completed.emit(path, "")


class QtExportCoordinator(QObject):
    completed = Signal(object, str)
    busy_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)
        self.busy = False
        self.closed = False

    def save(self, source, request):
        if self.busy or self.closed:
            return False
        task = _ExportTask(source if isinstance(source, Path) else source.copy(), request)
        task.signals.completed.connect(self._completed)
        self.busy = True
        self.busy_changed.emit(True)
        self.pool.start(task)
        return True

    def _completed(self, path, error):
        self.busy = False
        if not self.closed:
            self.busy_changed.emit(False)
            self.completed.emit(path, error)

    def close(self):
        self.closed = True
        # An accepted export is allowed to finish when the window closes.
        self.pool.waitForDone(1000)
