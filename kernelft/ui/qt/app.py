"""Qt application bootstrap for the incremental KernelFT frontend."""

from __future__ import annotations

from collections.abc import Sequence
from functools import lru_cache
from importlib import resources
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtGui import QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import QApplication, QWidget

from kernelft.ui.themes import THEMES, ThemeManager
from kernelft.application.settings_service import SettingsService

from .controllers import QtDocumentController
from .main_window import MainWindow

if TYPE_CHECKING:
    from kernelft.domain.protocols import ImageProcessor


_QSS_TOKEN = re.compile(r"@([a-z_]+)")


@lru_cache(maxsize=1)
def _monospace_family() -> str:
    installed = set(QFontDatabase.families())
    for candidate in ("Cascadia Mono", "Consolas"):
        if candidate in installed:
            return candidate
    return QFontDatabase.systemFont(QFontDatabase.FixedFont).family()


@lru_cache(maxsize=1)
def _stylesheet_template() -> str:
    return (
        resources.files("kernelft.ui.qt")
        .joinpath("styles", "shell.qss")
        .read_text(encoding="utf-8")
    )


@lru_cache(maxsize=len(THEMES))
def load_stylesheet(theme_key: str = "blue_amber") -> str:
    """Render shell QSS from the shared palette and semantic visual roles."""
    try:
        palette = THEMES[theme_key]
    except KeyError as exc:
        raise ValueError(f"Unknown theme: {theme_key}") from exc
    template = _stylesheet_template()
    values = {
        field: getattr(palette, field)
        for field in (
            "background", "panel", "panel_alt", "input", "text", "muted",
            "primary", "accent", "accent_hover", "border", "danger",
        )
    }
    values.update(
        {
            "structure": palette.border,
            "structure_emphasis": palette.primary,
            "active": palette.accent,
            "content": palette.text,
            "secondary": palette.muted,
            "monospace": _monospace_family(),
        }
    )

    def substitute(match: re.Match[str]) -> str:
        token = match.group(1)
        try:
            return values[token]
        except KeyError as exc:
            raise ValueError(f"Unknown QSS token: {token}") from exc

    return _QSS_TOKEN.sub(substitute, template)


def preload_stylesheets() -> None:
    """Render every small theme stylesheet once before interactive switching."""
    for key in THEMES:
        load_stylesheet(key)


def apply_popup_palette(application: QApplication, theme_key: str) -> None:
    """Update popup colors immediately without repolishing the widget tree."""
    try:
        palette = THEMES[theme_key]
    except KeyError as exc:
        raise ValueError(f"Unknown theme: {theme_key}") from exc
    application.setProperty("asciiPopupBackground", palette.panel_alt)
    application.setProperty("asciiPopupText", palette.text)
    application.setProperty("asciiPopupBorder", palette.border)
    application.setProperty("asciiPopupSelection", palette.input)
    application.setProperty("asciiPopupActive", palette.accent)


def apply_stylesheet(
    target: QApplication | QWidget,
    theme_key: str = "blue_amber",
) -> bool:
    """Apply one cached theme, scoped to ``target``, unless it is already active."""
    if theme_key not in THEMES:
        raise ValueError(f"Unknown theme: {theme_key}")
    application = target if isinstance(target, QApplication) else QApplication.instance()
    if isinstance(application, QApplication):
        apply_popup_palette(application, theme_key)

    stylesheet = load_stylesheet(theme_key)
    # A window can inherit the application's base theme. Clearing its override
    # is cheaper and avoids keeping a duplicate 20 KiB QString on that window.
    desired = stylesheet
    if (
        isinstance(target, QWidget)
        and isinstance(application, QApplication)
        and application.property("kernelftThemeKey") == theme_key
        and application.styleSheet() == stylesheet
    ):
        desired = ""
    if target.property("kernelftThemeKey") == theme_key and target.styleSheet() == desired:
        return False
    target.setStyleSheet(desired)
    target.setProperty("kernelftThemeKey", theme_key)
    return True


def create_application(argv: Sequence[str] | None = None) -> QApplication:
    """Return the process QApplication without constructing core services."""
    existing = QApplication.instance()
    if isinstance(existing, QApplication):
        existing.setApplicationDisplayName("")
        preload_stylesheets()
        return existing
    application = QApplication(list(argv) if argv is not None else sys.argv)
    from kernelft.infrastructure.resource_budget import configure_native_cpu
    configure_native_cpu()
    application.setApplicationName("KernelFT Qt")
    application.setApplicationDisplayName("")
    application.setOrganizationName("KernelFT")
    application.setFont(QFont(_monospace_family(), 10))
    preload_stylesheets()
    apply_stylesheet(application)
    icon = resources.files("kernelft.ui").joinpath("assets", "kft_icon.png")
    application.setWindowIcon(QIcon(str(icon)))
    return application


def create_main_window(
    processor: ImageProcessor | None = None,
    gallery_service: object | None = None,
    theme_manager: ThemeManager | None = None,
    settings_service: SettingsService | None = None,
    neural_edge_runtime: object | None = None,
    neural_edge_model_manager: object | None = None,
) -> MainWindow:
    """Compose Qt adapters while keeping storage and processing in shared services."""
    if processor is None:
        from kernelft.infrastructure.image_processor import OpenCVImageProcessor

        processor = OpenCVImageProcessor()
    return MainWindow(
        QtDocumentController(processor),
        gallery_service=gallery_service,
        theme_manager=theme_manager,
        settings_service=settings_service,
        neural_edge_runtime=neural_edge_runtime,
        neural_edge_model_manager=neural_edge_model_manager,
    )


def _build_runtime_services(paths=None, *, legacy_dir: Path | None = None) -> tuple[object, ThemeManager, SettingsService, object, object]:
    from kernelft.application.gallery_service import GalleryService
    from kernelft.infrastructure.gallery_repository import SqlAlchemyGalleryRepository
    from kernelft.infrastructure.paths import AppPaths
    from kernelft.infrastructure.neural_edge import (
        NeuralEdgeModelManager,
        OnnxNeuralEdgeRuntime,
    )
    from kernelft.infrastructure.settings import JsonSettingsRepository

    paths = paths or AppPaths.create()
    first_launch = not (paths.config_dir / "settings.json").exists()
    settings = JsonSettingsRepository(paths.config_dir / "settings.json")
    repository = SqlAlchemyGalleryRepository(paths.database_dir / "gallery.sqlite3")
    project_root = Path(__file__).resolve().parents[3]
    if legacy_dir is None:
        legacy_dir = (Path(sys.executable).parent if getattr(sys, "frozen", False)
                      else project_root) / "gallery"
    gallery = GalleryService(
        repository, settings, paths.gallery_dir, legacy_dir=legacy_dir
    )
    model_manager = NeuralEdgeModelManager(paths.models_dir)
    from kernelft.infrastructure.bundled_model import seed_model
    seed_model(model_manager, settings, first_launch=first_launch)
    gallery.import_legacy()
    settings_service = SettingsService(settings)
    neural_runtime = OnnxNeuralEdgeRuntime(
        model_manager,
        model_sha256=settings_service.current.ai.model_sha256,
        threads=settings_service.current.performance.ai_threads,
        tile_size=settings_service.current.performance.ai_tile_size,
    )
    return (
        gallery,
        ThemeManager(settings),
        settings_service,
        model_manager,
        neural_runtime,
    )


def main(argv: Sequence[str] | None = None) -> int:
    application = create_application(argv)
    (
        gallery,
        theme_manager,
        settings_service,
        model_manager,
        neural_runtime,
    ) = _build_runtime_services()
    window = create_main_window(
        gallery_service=gallery,
        theme_manager=theme_manager,
        settings_service=settings_service,
        neural_edge_runtime=neural_runtime,
        neural_edge_model_manager=model_manager,
    )
    window.show()
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
