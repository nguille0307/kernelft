from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import Enum
from pathlib import Path


class ImageFormat(str, Enum):
    PNG = "PNG"
    JPEG = "JPEG"
    WEBP = "WEBP"

    @property
    def extension(self) -> str:
        return {self.PNG: ".png", self.JPEG: ".jpg", self.WEBP: ".webp"}[self]

    @classmethod
    def from_path(cls, path: Path) -> "ImageFormat":
        suffix = path.suffix.lower()
        if suffix == ".png":
            return cls.PNG
        if suffix in {".jpg", ".jpeg"}:
            return cls.JPEG
        if suffix == ".webp":
            return cls.WEBP
        raise ValueError(f"unsupported gallery format: {suffix}")


@dataclass(frozen=True, slots=True)
class GalleryItem:
    id: str
    display_name: str
    file_path: Path
    image_format: ImageFormat
    display_date: datetime
    created_at: datetime
    updated_at: datetime
    width: int
    height: int
    checksum: str


@dataclass(frozen=True, slots=True)
class GalleryQuery:
    text: str = ""
    formats: tuple[ImageFormat, ...] = ()
    date_from: datetime | None = None
    date_to: datetime | None = None
    newest_first: bool = True
    page: int = 1
    page_size: int = 20
    trashed: bool = False


@dataclass(frozen=True, slots=True)
class GalleryPage:
    items: tuple[GalleryItem, ...]
    page: int
    page_size: int
    total_items: int
    total_pages: int


@dataclass(frozen=True, slots=True)
class SaveGalleryRequest:
    display_name: str
    image_format: ImageFormat
    display_date: datetime


@dataclass(frozen=True, slots=True)
class GeneralSettings:
    startup_page: str = "editor"
    default_gallery_format: str = "PNG"
    remember_last_folders: bool = True


@dataclass(frozen=True, slots=True)
class AppearanceSettings:
    theme: str = "blue_amber"
    recent_themes: tuple[str, ...] = ()

    def select(self, theme: str) -> "AppearanceSettings":
        # Oldest first; repeated choices move to the end without duplicates.
        history = tuple(dict.fromkeys((*self.recent_themes, self.theme)))
        history = tuple(key for key in history if key != theme) + (theme,)
        return replace(self, theme=theme, recent_themes=history[-3:])


@dataclass(frozen=True, slots=True)
class ZoneSettings:
    custom_grid_default: int = 10
    custom_grid_maximum: int = 48
    grid_visible: bool = True


@dataclass(frozen=True, slots=True)
class PerformanceSettings:
    ai_threads: int = 0
    ai_tile_size: int = 0


@dataclass(frozen=True, slots=True)
class AiSettings:
    inference_enabled: bool = False
    preferred_model_id: str | None = None
    provider: str = "CPUExecutionProvider"
    model_source: str = "managed"
    model_sha256: str | None = None
    text_token_limit: int = 200


@dataclass(frozen=True, slots=True)
class WarningSettings:
    suppress_ai_cpu_warning: bool = False
    suppress_ai_fidelity_warning: bool = False


@dataclass(frozen=True, slots=True)
class FilterSettings:
    disabled_editor: tuple[str, ...] = ()
    disabled_zones: tuple[str, ...] = ()
    disabled_kernel: tuple[str, ...] = ()
    show_editor_parameters: bool = True
    show_zone_parameters: bool = True
    show_kernel_parameters: bool = True

    def disabled(self, mode: str) -> tuple[str, ...]:
        field_name = {"editor": "disabled_editor", "zone": "disabled_zones", "kernel": "disabled_kernel"}[mode]
        return getattr(self, field_name)

    def parameters_visible(self, mode: str) -> bool:
        field_name = {
            "editor": "show_editor_parameters",
            "zone": "show_zone_parameters",
            "kernel": "show_kernel_parameters",
        }[mode]
        return getattr(self, field_name)


@dataclass(frozen=True, slots=True)
class AppSettings:
    schema_version: int = 4
    general: GeneralSettings = field(default_factory=GeneralSettings)
    appearance: AppearanceSettings = field(default_factory=AppearanceSettings)
    zones: ZoneSettings = field(default_factory=ZoneSettings)
    performance: PerformanceSettings = field(default_factory=PerformanceSettings)
    ai: AiSettings = field(default_factory=AiSettings)
    warnings: WarningSettings = field(default_factory=WarningSettings)
    filters: FilterSettings = field(default_factory=FilterSettings)
    legacy_import_complete: bool = False
    extra: dict[str, object] = field(default_factory=dict)

    @property
    def theme(self) -> str:
        """Compatibility accessor for callers written against schema v1."""
        return self.appearance.theme
