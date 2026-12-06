"""Installer components: the editor works without AI models, and the script ships each model
only with its component (1.6: "with or without AI models")."""
from __future__ import annotations

import os
from pathlib import Path
import re

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
ROOT = Path(__file__).resolve().parents[1]
ISS = (ROOT / "packaging" / "installer.iss").read_text(encoding="utf-8")


def test_install_types_and_ai_components_are_declared():
    for name in ("standard", "full", "compact", "custom"):
        assert re.search(rf'^Name: "{name}"', ISS, re.M), name
    assert re.search(r'^Name: "main";.*Flags: fixed', ISS, re.M)
    # FullType expands to " full" only when the planner is staged (see the #if at the top).
    assert '#define FullType " full"' in ISS
    for component, types in (("ai\\neuraledge", "standard{#FullType}"), ("ai\\reconstruction", "standard{#FullType}"),
                             ("ai\\planner", "full")):
        line = next(l for l in ISS.splitlines() if l.startswith(f'Name: "{component}"'))
        assert f"Types: {types}" in line


@pytest.mark.parametrize("folder,component", [("bundled_model", "ai\\neuraledge"),
                                              ("bundled_instructir", "ai\\reconstruction"),
                                              ("bundled_planner", "ai\\planner")])
def test_each_model_ships_only_with_its_component(folder, component):
    main = next(l for l in ISS.splitlines() if l.startswith('Source: "..\\dist\\KernelFT\\*"'))
    assert "Components: main" in main and f"\\_internal\\kernelft\\{folder}\\*" in main
    assert any(f"\\{folder}\\" in l and f"Components: {component}" in l
               for l in ISS.splitlines() if l.startswith("Source:"))
    # Upgrading with the component unticked removes the model a previous version installed.
    assert any(f"{folder}\"" in l and f"Components: not {component}" in l
               for l in ISS.splitlines() if l.startswith("Type: filesandordirs"))
    assert (ROOT / "kernelft" / folder).is_dir()


def test_uninstall_keeps_user_data_unless_the_user_says_yes():
    code = ISS.split("[Code]", 1)[1]
    assert "MB_DEFBUTTON2" in code and "UninstallSilent" in code and "IDYES" in code
    assert "{localappdata}\\KernelFT" in code
    assert (ROOT / "packaging" / "installer-info.txt").is_file()


def test_editor_only_install_starts_and_explains_how_to_add_models(tmp_path, monkeypatch):
    """Simulate the 'Editor only' type: no bundled model folders at all."""
    from kernelft.infrastructure import bundled_model, instructir, reconstruction_planner
    from kernelft.infrastructure.instructir import InstructIRFiles
    from kernelft.infrastructure.neural_edge import NO_MODEL_MESSAGE
    from kernelft.infrastructure.paths import AppPaths
    from kernelft.infrastructure.reconstruction_planner import PlannerFiles
    from kernelft.ui.qt.app import _build_runtime_services, create_application

    for module, name in ((bundled_model, "bundled_model"), (instructir, "bundled_instructir"),
                         (reconstruction_planner, "bundled_planner")):
        monkeypatch.setattr(module, "BUNDLED_DIR", tmp_path / "app" / name)
    data = tmp_path / "data"
    paths = AppPaths(data, data / "gallery", data / "database", data / "config", data / "cache", data / "models")
    for directory in (paths.gallery_dir, paths.database_dir, paths.config_dir, paths.cache_dir, paths.models_dir):
        directory.mkdir(parents=True)
    create_application(["editor-only-test"])
    _gallery, _themes, settings, manager, runtime = _build_runtime_services(paths, legacy_dir=tmp_path / "none")
    assert settings.current.ai.model_sha256 in (None, "")
    assert manager.managed_default_sha256() is None
    available, message = runtime.prepare(settings.current.ai.model_sha256 or None, threads=1, tile_size=0)
    assert not available and message == NO_MODEL_MESSAGE and "INSTALLER" in message
    with pytest.raises(FileNotFoundError, match="not installed"):
        InstructIRFiles.bundled()
    with pytest.raises(FileNotFoundError, match="not installed"):
        PlannerFiles.bundled()
    from kernelft.ui.qt.views.reconstruction_view import ReconstructionView
    view = ReconstructionView()          # must build without the tokenizer file
    assert view._tokenizer is None
    view.close()
