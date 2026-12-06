"""Exercise actual Qt callbacks: QVariant serializes str Enums as strings."""
import hashlib
import json

import numpy as np


def test_preview_accepts_result_and_task_slider_changes(tmp_path, monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from tools.neural_reconstruction_gain_preview import show_preview

    app = QApplication.instance() or QApplication([])
    model = tmp_path / "model.onnx"
    model.write_bytes(b"not loaded: this test injects an inference result")
    (tmp_path / "preview-export.json").write_text(json.dumps({
        "sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
    }))

    def exercise(_app):
        window = next(w for w in app.topLevelWidgets() if hasattr(w, "suggestion_button"))
        window.original = np.full((8, 8, 3), 64, np.uint8)
        window.accept_result(np.full((8, 8, 3), 0.2, np.float32), 2.0)
        assert np.all(window.result == 51)
        window.task.setCurrentIndex(2)  # brighten
        window.gain_slider.setValue(100)
        assert np.all(window.result == 128)
        assert window.save_button.isEnabled()
        window.task.setCurrentIndex(0)  # keep
        assert np.array_equal(window.result, window.original)
        window.task.setCurrentIndex(1)  # denoise; gain ignored
        assert np.all(window.result == 51)
        window.close()
        return 0

    monkeypatch.setattr(QApplication, "exec", exercise)
    assert show_preview(model, None, 1) == 0
