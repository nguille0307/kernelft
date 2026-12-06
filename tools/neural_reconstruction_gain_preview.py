"""Standalone CPU preview for the research photometric MIRAGE checkpoint.

Export with the Python 3.12 research environment, then run the preview with
the Kernelft Python environment. This is not registered in the product UI.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


def _digest(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_split_model(root: Path, threads: int) -> Path:
    """Export denoised RGB and estimated gain as separate ONNX outputs."""
    root = root.resolve()
    sys.path.insert(0, str(root / "deps"))
    import numpy as np
    import onnx
    import onnxruntime as ort
    import torch
    from torch import nn

    from neural_reconstruction_probe import load_reference_model
    from neural_reconstruction_photometric_adapter import PhotometricMirage

    lab = root / "conditioning-photometric"
    checkpoint_path = lab / "candidate.pt"
    if not checkpoint_path.is_file():
        raise FileNotFoundError("trained photometric checkpoint is missing")
    torch.set_num_threads(threads)
    model = PhotometricMirage(load_reference_model(root, "mirage"))
    state = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    model.denoiser.conditioner.load_state_dict(state["conditioner"])
    model.exposure.load_state_dict(state["exposure"])
    model.eval()

    class SplitOutputs(nn.Module):
        def __init__(self, network):
            super().__init__()
            self.network = network

        def forward(self, image):
            return self.network.denoise(image).clamp(0, 1), self.network.gain(image)

    split = SplitOutputs(model).eval()
    diagnostic = np.load(lab / "oracle-512.npz")["image"]
    sample = torch.from_numpy(diagnostic)
    output_path = lab / "mirage-photometric-preview.onnx"
    with torch.no_grad():
        torch.onnx.export(
            split, (sample,), str(output_path), input_names=["image"],
            output_names=["denoised", "suggested_gain"], opset_version=17,
            dynamo=False,
        )
    onnx.checker.check_model(onnx.load(str(output_path)))
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    session = ort.InferenceSession(str(output_path), options, providers=["CPUExecutionProvider"])
    checks = []
    for size in (512,):
        image = sample
        with torch.no_grad():
            expected_denoised, expected_gain = split(image)
        actual_denoised, actual_gain = session.run(None, {"image": image.numpy()})
        denoise_error = float(np.max(np.abs(actual_denoised - expected_denoised.numpy())))
        gain_error = float(np.max(np.abs(actual_gain - expected_gain.numpy())))
        if denoise_error > 1e-4 or gain_error > 1e-4:
            raise RuntimeError(f"ONNX parity failed at {size}: {denoise_error}, {gain_error}")
        checks.append({"size": size, "denoise_max_abs_error": denoise_error,
                       "gain_max_abs_error": gain_error})
    metadata = {
        "model": output_path.name, "sha256": _digest(output_path),
        "checkpoint_sha256": _digest(checkpoint_path),
        "opset": 17, "precision": "FP32", "provider": "CPUExecutionProvider",
        "tested_sizes": [512], "required_size": [512, 512],
        "suggestion_ev_range": [0, 2.1], "parity": checks,
        "scope": "Research-only RGB preview at 512x512; no free-text control",
    }
    (lab / "preview-export.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    return output_path


def show_preview(model_path: Path, initial_image: Path | None, threads: int) -> int:
    import numpy as np
    import onnxruntime as ort
    from PIL import Image, ImageOps
    from PySide6.QtCore import QThread, Qt, Signal
    from PySide6.QtGui import QCloseEvent
    from PySide6.QtWidgets import (
        QApplication, QComboBox, QFileDialog, QGraphicsView, QHBoxLayout,
        QLabel, QMainWindow, QMessageBox, QPushButton, QSlider, QVBoxLayout,
        QWidget,
    )

    from kernelft.application.reconstruction_gain_preview import (
        PhotometricTask, compose_photometric_preview, gain_from_ev,
    )
    from kernelft.ui.qt.widgets.raster_image_view import RasterImageView

    model_path = model_path.resolve()
    metadata_path = model_path.with_name("preview-export.json")
    if not model_path.is_file() or not metadata_path.is_file():
        raise FileNotFoundError("Export the split preview model first")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if metadata["sha256"] != _digest(model_path):
        raise ValueError("The preview model checksum does not match its export record")

    class Inference(QThread):
        ready = Signal(object, float)
        failed = Signal(str)

        def __init__(self, rgb: np.ndarray):
            super().__init__()
            self.rgb = rgb.copy()

        def run(self):
            try:
                options = ort.SessionOptions()
                options.intra_op_num_threads = threads
                options.log_severity_level = 3
                session = ort.InferenceSession(
                    str(model_path), options, providers=["CPUExecutionProvider"]
                )
                image = np.ascontiguousarray(self.rgb.transpose(2, 0, 1)[None]).astype(np.float32) / 255
                denoised, suggestion = session.run(None, {"image": image})
                gain = float(suggestion[0, 0])
                denoised = np.ascontiguousarray(denoised[0].transpose(1, 2, 0))
                if (denoised.shape != self.rgb.shape or not np.isfinite(denoised).all()
                        or not np.isfinite(gain) or not 1 <= gain <= gain_from_ev(2.1) + 1e-5):
                    raise ValueError("The ONNX preview returned invalid image or gain values")
                self.ready.emit(denoised, gain)
            except Exception as exc:
                self.failed.emit(str(exc))

    class PreviewWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Neural Reconstruction · Ganancia RGB experimental")
            self.resize(1220, 740)
            self.source_path = None
            self.original = None
            self.denoised = None
            self.result = None
            self.suggested_ev = None
            self.worker = None

            body = QWidget()
            self.setCentralWidget(body)
            layout = QVBoxLayout(body)
            layout.setSpacing(9)
            title = QLabel("NEURAL RECONSTRUCTION  ·  PREVIEW EXPERIMENTAL")
            title.setStyleSheet("font-size: 17px; font-weight: bold; color: #ffcf88")
            layout.addWidget(title)
            notice = QLabel("RGB guardado · imagen completa 512 × 512 · sin texto libre ni historial de Kernelft")
            layout.addWidget(notice)
            toolbar = QHBoxLayout()
            self.open_button = QPushButton("Abrir imagen")
            self.open_button.clicked.connect(self.open_image)
            toolbar.addWidget(self.open_button)
            self.run_button = QPushButton("Calcular preview")
            self.run_button.clicked.connect(self.infer)
            self.run_button.setEnabled(False)
            toolbar.addWidget(self.run_button)
            self.save_button = QPushButton("Guardar copia…")
            self.save_button.clicked.connect(self.save_image)
            self.save_button.setEnabled(False)
            toolbar.addWidget(self.save_button)
            toolbar.addStretch(1)
            layout.addLayout(toolbar)
            views = QHBoxLayout()
            self.original_view = RasterImageView()
            self.result_view = RasterImageView()
            for name, view in (("Original", self.original_view), ("Preview", self.result_view)):
                column = QVBoxLayout()
                column.addWidget(QLabel(name))
                view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
                column.addWidget(view, 1)
                views.addLayout(column, 1)
            layout.addLayout(views, 1)
            controls = QHBoxLayout()
            controls.addWidget(QLabel("Tarea"))
            self.task = QComboBox()
            for task, label in ((PhotometricTask.KEEP, "Conservar"),
                                (PhotometricTask.DENOISE, "Quitar ruido"),
                                (PhotometricTask.BRIGHTEN, "Aclarar"),
                                (PhotometricTask.BOTH, "Ruido + luz")):
                self.task.addItem(label, task.value)
            self.task.setCurrentIndex(3)
            self.task.currentIndexChanged.connect(self.compose)
            controls.addWidget(self.task)
            controls.addWidget(QLabel("Ganancia RGB"))
            self.gain_slider = QSlider(Qt.Orientation.Horizontal)
            self.gain_slider.setRange(0, 210)
            self.gain_slider.valueChanged.connect(self.compose)
            controls.addWidget(self.gain_slider, 1)
            self.gain_label = QLabel("0,00 EV · ×1,00")
            controls.addWidget(self.gain_label)
            self.suggestion_button = QPushButton("Usar sugerencia")
            self.suggestion_button.clicked.connect(self.use_suggestion)
            self.suggestion_button.setEnabled(False)
            controls.addWidget(self.suggestion_button)
            layout.addLayout(controls)
            self.suggestion_label = QLabel("Sugerencia automática: pendiente; el ajuste empieza en ×1,00")
            layout.addWidget(self.suggestion_label)
            self.status = QLabel("Abre una imagen RGB de 512 × 512. La preview no redimensiona automáticamente.")
            layout.addWidget(self.status)
            self.setStyleSheet("QWidget { background: #1d1d2b; color: #dce3ff; } "
                               "QPushButton, QComboBox { background: #303046; padding: 7px; border: 1px solid #5d6078; } "
                               "QPushButton:disabled { color: #777b91; }")

        def open_image(self):
            filename, _ = QFileDialog.getOpenFileName(
                self, "Abrir imagen", "", "Imágenes (*.png *.jpg *.jpeg *.bmp *.tif *.tiff)"
            )
            if filename:
                self.load_image(Path(filename))

        def load_image(self, path: Path):
            try:
                with Image.open(path) as file:
                    rgb = np.array(ImageOps.exif_transpose(file).convert("RGB"))
                height, width = rgb.shape[:2]
                if (height, width) != (512, 512):
                    raise ValueError("Usa una imagen de 512 × 512; no se redimensiona en silencio")
            except Exception as exc:
                QMessageBox.warning(self, "Imagen no admitida", str(exc))
                return
            self.source_path = path.resolve()
            self.original = rgb
            self.denoised = None
            self.result = None
            self.suggested_ev = None
            self.gain_slider.setValue(0)
            self.suggestion_button.setEnabled(False)
            self.save_button.setEnabled(False)
            self.run_button.setEnabled(True)
            self.original_view.set_image(rgb[:, :, ::-1].copy())
            self.result_view.set_image(rgb[:, :, ::-1].copy())
            self.status.setText(f"{path.name} · {width} × {height} · original intacto")
            self.suggestion_label.setText("Sugerencia automática: pendiente; el ajuste empieza en ×1,00")

        def infer(self):
            if self.original is None or (self.worker is not None and self.worker.isRunning()):
                return
            self.run_button.setEnabled(False)
            self.open_button.setEnabled(False)
            self.suggestion_button.setEnabled(False)
            self.save_button.setEnabled(False)
            self.status.setText("Calculando denoising y sugerencia en CPU…")
            self.worker = Inference(self.original)
            self.worker.ready.connect(self.accept_result)
            self.worker.failed.connect(self.show_failure)
            self.worker.finished.connect(self.finish_inference)
            self.worker.start()

        def accept_result(self, denoised, gain):
            self.denoised = denoised
            self.suggested_ev = float(np.log2(gain))
            self.suggestion_label.setText(
                f"Sugerencia automática: {self.suggested_ev:.2f} EV · ×{gain:.2f}; revísala antes de usarla"
            )
            self.suggestion_button.setEnabled(True)
            self.status.setText("Preview lista. Mover la ganancia recompone la imagen sin repetir la red.")
            self.compose()

        def show_failure(self, error):
            self.status.setText("No se pudo calcular la preview; el original permanece intacto.")
            QMessageBox.warning(self, "Inferencia fallida", error)

        def finish_inference(self):
            self.open_button.setEnabled(True)
            self.run_button.setEnabled(self.original is not None)
            self.worker = None

        def use_suggestion(self):
            if self.suggested_ev is not None:
                self.gain_slider.setValue(round(self.suggested_ev * 100))

        def compose(self, *_):
            ev = self.gain_slider.value() / 100
            self.gain_label.setText(f"{ev:.2f} EV · ×{gain_from_ev(ev):.2f}")
            if self.original is None or self.denoised is None:
                return
            self.result = compose_photometric_preview(
                self.original, self.denoised, PhotometricTask(self.task.currentData()), ev
            )
            self.result_view.set_image(self.result[:, :, ::-1].copy())
            self.save_button.setEnabled(True)

        def save_image(self):
            if self.result is None:
                return
            filename, _ = QFileDialog.getSaveFileName(self, "Guardar copia", "", "PNG (*.png)")
            if not filename:
                return
            destination = Path(filename).with_suffix(".png").resolve()
            if destination == self.source_path:
                QMessageBox.warning(self, "Conservar original", "Elige otro nombre para no reemplazar la imagen original.")
                return
            try:
                Image.fromarray(self.result, "RGB").save(destination)
            except Exception as exc:
                QMessageBox.warning(self, "No se pudo guardar", str(exc))
                return
            self.status.setText(f"Copia guardada: {destination.name}. El original sigue intacto.")

        def closeEvent(self, event: QCloseEvent):
            if self.worker is not None and self.worker.isRunning():
                event.ignore()
                self.status.setText("Espera a que termine la inferencia antes de cerrar.")
            else:
                super().closeEvent(event)

    app = QApplication.instance() or QApplication(sys.argv)
    window = PreviewWindow()
    window.show()
    if initial_image is not None:
        window.load_image(initial_image)
    return app.exec()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path,
        default=Path(__file__).resolve().parents[1] / ".tmp-model-lab-reconstruction",
    )
    parser.add_argument("--export", action="store_true", help="Export and check split ONNX outputs")
    parser.add_argument("--image", type=Path, help="Open an RGB image in the standalone preview")
    parser.add_argument("--threads", type=int, default=6)
    args = parser.parse_args()
    if not 1 <= args.threads <= 12:
        parser.error("threads must be between 1 and 12")
    root = args.root.resolve()
    if args.export:
        print(export_split_model(root, args.threads))
        return 0
    return show_preview(root / "conditioning-photometric/mirage-photometric-preview.onnx", args.image, args.threads)


if __name__ == "__main__":
    raise SystemExit(main())
