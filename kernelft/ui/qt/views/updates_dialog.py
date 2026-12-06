"""Offline, versioned changelog for owner-distributed releases."""
from __future__ import annotations

import re
import json
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QTextBrowser, QVBoxLayout,
)

from kernelft import __version__
from ..visual_system import AsciiPanel
from ..widgets import AsciiActionButton


_RELEASE_HEADER = re.compile(r"^##\s+(\d+\.\d+\.\d+)\s*[—-]\s*(.+?)\s*$", re.MULTILINE)


def _release_sections(changelog: str) -> list[tuple[str, str, str]]:
    """Return newest-first (version, summary, markdown) release sections."""
    matches = list(_RELEASE_HEADER.finditer(changelog))
    sections: list[tuple[str, str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(changelog)
        version, summary = match.groups()
        body = changelog[match.end():end].strip()
        sections.append((version, summary, f"# KernelFT {version}\n\n{summary}\n\n{body}".strip()))
    return sections


class UpdatesDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"KernelFT {__version__} — Changelog")
        self.resize(820, 560)
        self.setMinimumSize(620, 400)

        changelog = (Path(__file__).parents[3] / "CHANGELOG.md").read_text(encoding="utf-8")
        self.releases = _release_sections(changelog)
        if not self.releases:
            self.releases = [(__version__, "Release notes", changelog)]

        root = QVBoxLayout(self)
        content = QHBoxLayout()
        content.setSpacing(8)
        root.addLayout(content, 1)

        versions = AsciiPanel(
            "VERSIONS", object_name="updates-versions-panel", body_name="updates-versions-body",
        )
        versions.setFixedWidth(170)
        versions.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        versions.body_layout.setContentsMargins(4, 2, 4, 2)
        versions.body_layout.setSpacing(2)
        self.version_buttons: dict[str, QPushButton] = {}
        for version, summary, _markdown in self.releases:
            button = QPushButton(f"  {version}")
            button.setObjectName(f"updates-version-{version.replace('.', '-')}")
            button.setProperty("role", "navigation")
            button.setToolTip(summary)
            button.clicked.connect(lambda _checked=False, selected=version: self.select_version(selected))
            versions.body_layout.addWidget(button)
            self.version_buttons[version] = button
        versions.body_layout.addStretch(1)
        content.addWidget(versions)

        changes = AsciiPanel(
            "CHANGES", object_name="updates-changes-panel", body_name="updates-changes-body",
        )
        self.notes = QTextBrowser()
        self.notes.setObjectName("updates-notes")
        self.notes.setOpenExternalLinks(False)
        changes.body_layout.addWidget(self.notes)
        content.addWidget(changes, 1)

        self.status = QLabel(
            f"Installed version: {__version__}\n"
            "Updates are published as GitHub Releases. KernelFT only opens the page in your "
            "browser; it does not contact the network, read sessions or store credentials."
        )
        self.status.setWordWrap(True)
        root.addWidget(self.status)
        self.check_updates = AsciiActionButton("CHECK FOR UPDATES", object_name="updates-check")
        self.check_updates.clicked.connect(self._open_latest_release)
        root.addWidget(self.check_updates)
        self.cancel = AsciiActionButton("CLOSE", object_name="updates-close")
        self.cancel.clicked.connect(self.reject)
        root.addWidget(self.cancel)

        initial = __version__ if __version__ in self.version_buttons else self.releases[0][0]
        self.select_version(initial)

    def _open_latest_release(self) -> None:
        config_path = Path(__file__).parents[3] / "release.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        url = QUrl(config["updates_url"])
        if QDesktopServices.openUrl(url):
            self.status.setText(
                f"Installed version: {__version__}\n"
                "GitHub Releases opened in your browser. "
                "If a newer version is available, download and run its Windows x64 installer. "
                "Close KernelFT before setup; your Gallery, settings, models and metadata remain in AppData."
            )
        else:
            self.status.setText(
                f"Installed version: {__version__}\n"
                "The browser could not be opened. Visit the KernelFT repository on GitHub and open Releases."
            )

    def select_version(self, version: str) -> None:
        for candidate, button in self.version_buttons.items():
            active = candidate == version
            button.setProperty("active", active)
            button.setText(f"> {candidate}" if active else f"  {candidate}")
            button.style().unpolish(button)
            button.style().polish(button)
        for candidate, _summary, markdown in self.releases:
            if candidate == version:
                self.notes.setMarkdown(markdown)
                self.notes.verticalScrollBar().setValue(0)
                return
