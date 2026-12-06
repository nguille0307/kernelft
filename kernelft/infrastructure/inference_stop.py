"""Per-run ONNX cancellation token shared by the UI and inference worker."""
from __future__ import annotations

from threading import Event, Lock


class InferenceStop(Event):
    def __init__(self) -> None:
        super().__init__()
        self._lock = Lock()
        self._run_options = None

    def run_options(self):
        """Create options once; a prior stop also terminates a pending run."""
        import onnxruntime as ort

        with self._lock:
            if self._run_options is None:
                self._run_options = ort.RunOptions()
            if self.is_set():
                self._run_options.terminate = True
            return self._run_options

    def set(self) -> None:
        with self._lock:
            super().set()
            if self._run_options is not None:
                self._run_options.terminate = True
