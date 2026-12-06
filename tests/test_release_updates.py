"""Contract for manually distributed releases; no authenticated updater."""
import json
from pathlib import Path

import kernelft


def test_release_distribution_is_manual_and_changelog_is_bundled():
    package = Path(kernelft.__file__).parent
    config = json.loads((package / "release.json").read_text(encoding="utf-8"))
    assert config["distribution"] == "manual"
    assert "request_access_url" not in config
    assert config["updates_url"] == "https://github.com/nguille0307/kernelft/releases/latest"
    assert kernelft.__version__ in (package / "CHANGELOG.md").read_text(encoding="utf-8")


def test_installer_upgrade_keeps_program_identity_and_never_deletes_user_data():
    installer = (Path(__file__).parents[1] / "packaging" / "installer.iss").read_text(
        encoding="utf-8"
    )
    assert '#define AppIdValue "{{382F1A9C-9CEF-4A5E-9E9B-7F82EE689284}"' in installer
    assert "AppId={#AppIdValue}" in installer
    assert "UsePreviousAppDir=yes" in installer
    assert "DefaultDirName={localappdata}\\Programs\\KernelFT" in installer
    assert "[UninstallDelete]" not in installer
    assert "{localappdata}\\KernelFT\\gallery" not in installer
    assert "{localappdata}\\KernelFT\\database" not in installer
    assert "{localappdata}\\KernelFT\\config" not in installer
