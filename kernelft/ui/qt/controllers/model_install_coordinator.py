"""Serialized model-store jobs; settings drafts are only updated on the GUI thread."""
from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot


class _Signals(QObject):
    done = Signal(int, str, object, str)


class _Task(QRunnable):
    def __init__(self, manager, generation, source, model_path, contract_path):
        super().__init__()
        self.setAutoDelete(False)
        self.manager = manager
        self.generation = generation
        self.source = source
        self.model_path = model_path
        self.contract_path = contract_path
        self.signals = _Signals()

    @Slot()
    def run(self):
        try:
            if self.source == "managed":
                digest = self.manager.managed_default_sha256()
                if digest is None:
                    raise ValueError("No managed model is installed")
                installed = self.manager.resolve(digest)
            else:
                installed = self.manager.install(self.model_path, self.contract_path)
        except Exception as exc:
            self.signals.done.emit(self.generation, self.source, None, str(exc))
            return
        self.signals.done.emit(self.generation, self.source, installed, "")


class QtModelInstallCoordinator(QObject):
    completed = Signal(str, object)
    failed = Signal(str)
    busy_changed = Signal(bool)

    def __init__(self, manager, parent=None):
        super().__init__(parent)
        self.manager = manager
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._task = None
        self._generation = 0
        self._closed = False

    @property
    def busy(self):
        return self._task is not None

    @property
    def pending(self):
        return self._task is not None and self._task.generation == self._generation

    def request(self, source, model_path=None, contract_path=None):
        if self.busy or self._closed or self.manager is None:
            return False
        self._generation += 1
        task = _Task(self.manager, self._generation, source, model_path, contract_path)
        task.signals.done.connect(self._done)
        self._task = task
        self.busy_changed.emit(True)
        self._pool.start(task)
        return True

    @Slot(int, str, object, str)
    def _done(self, generation, source, installed, error):
        self._task = None
        self.busy_changed.emit(False)
        if self._closed or generation != self._generation:
            return
        if error:
            self.failed.emit(error)
        else:
            self.completed.emit(source, installed)

    def invalidate(self):
        # An authorized install may finish, but cannot restore a discarded draft.
        self._generation += 1

    def wait_for_done(self, timeout_ms=-1):
        return self._pool.waitForDone(timeout_ms)

    def close(self):
        self._closed = True
        self.invalidate()
        self._pool.waitForDone()
