"""Release regressions for migration, failed writes and protected PNG exports."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import cv2
import numpy as np
import pytest

from kernelft.domain.models import AppSettings, GalleryQuery
from kernelft.infrastructure.paths import AppPaths
from kernelft.infrastructure.settings import JsonSettingsRepository
from kernelft.ui.qt.app import _build_runtime_services, create_application
from kernelft.ui.qt.views.neural_edge_view import NeuralEdgeView
from kernelft.ui.qt.views.reconstruction_view import ReconstructionView
from test_gallery import service_for


def test_bootstrap_imports_legacy_gallery_before_presenting_it(tmp_path, monkeypatch):
    paths = AppPaths(tmp_path, *(tmp_path / name for name in
                     ("gallery", "database", "config", "cache", "models")))
    paths.config_dir.mkdir()
    JsonSettingsRepository(paths.config_dir / "settings.json").save(AppSettings())
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    cv2.imwrite(str(legacy / "old.png"), np.full((18, 24, 3), 60, np.uint8))
    monkeypatch.setattr("kernelft.infrastructure.bundled_model.seed_model", lambda *a, **kw: None)
    gallery, _theme, settings, _manager, _runtime = _build_runtime_services(paths, legacy_dir=legacy)
    assert gallery.page(GalleryQuery()).total_items == 1
    assert settings.current.legacy_import_complete
    assert (legacy / "old.png").exists()
    gallery.repository.engine.dispose()


def test_failed_legacy_registration_cleans_copies_and_retries(tmp_path, monkeypatch):
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    source = legacy / "old.png"
    cv2.imwrite(str(source), np.full((18, 24, 3), 60, np.uint8))
    original = source.read_bytes()
    service, repository = service_for(tmp_path / "data", legacy)
    add = repository.add
    def fail(_item):
        raise OSError("temporary database failure")
    monkeypatch.setattr(repository, "add", fail)
    for _ in range(2):
        assert service.import_legacy() == (0, 1)
        assert list(service.gallery_dir.iterdir()) == []
        assert not service.settings_repository.load().legacy_import_complete
    assert source.read_bytes() == original
    monkeypatch.setattr(repository, "add", add)
    assert service.import_legacy() == (1, 0)
    repository.engine.dispose()


@pytest.mark.parametrize("view_type,method", [(NeuralEdgeView, "_export_png"), (ReconstructionView, "_export")])
@pytest.mark.parametrize("destination_kind", ["source", "gallery", "external"])
def test_neural_exports_preserve_source_and_gallery(tmp_path, monkeypatch, view_type, method, destination_kind):
    app = create_application([])
    gallery = tmp_path / "gallery"
    gallery.mkdir()
    source = tmp_path / "source.png"
    managed = gallery / "other.png"
    source.write_bytes(b"source remains intact")
    managed.write_bytes(b"gallery remains intact")
    target = {"source": source, "gallery": managed, "external": tmp_path / "export.png"}[destination_kind]
    view = view_type(managed_gallery_dir=gallery)
    image = np.full((18, 24, 3), 60, np.uint8)
    view.set_document(source, image)
    view.show_preview(image + 5, {"model": "synthetic test"})
    monkeypatch.setattr("PySide6.QtWidgets.QFileDialog.getSaveFileName", lambda *a, **kw: (str(target), "PNG (*.png)"))
    getattr(view, method)()
    assert source.read_bytes() == b"source remains intact"
    assert managed.read_bytes() == b"gallery remains intact"
    if destination_kind == "external":
        np.testing.assert_array_equal(cv2.imread(str(target)), image + 5)
    view.close()
    app.processEvents()
