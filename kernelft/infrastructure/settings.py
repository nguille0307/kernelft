from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict
from pathlib import Path

from kernelft.domain.models import (
    AiSettings,
    AppSettings,
    AppearanceSettings,
    FilterSettings,
    GeneralSettings,
    PerformanceSettings,
    WarningSettings,
    ZoneSettings,
)


def _mapping(value: object) -> dict[str, object]:
    return dict(value) if isinstance(value, dict) else {}


def _integer(value: object, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _disabled_names(value: object) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)):
        return ()
    return tuple(dict.fromkeys(name for name in value if isinstance(name, str)))


def _validated_settings(payload: dict[str, object]) -> AppSettings:
    """Load old and current schemas without allowing unsafe values into the UI."""
    general_data = _mapping(payload.get("general"))
    appearance_data = _mapping(payload.get("appearance"))
    zones_data = _mapping(payload.get("zones"))
    performance_data = _mapping(payload.get("performance"))
    ai_data = _mapping(payload.get("ai"))
    warning_data = _mapping(payload.get("warnings"))
    filter_data = _mapping(payload.get("filters"))

    startup = str(general_data.get("startup_page", "editor"))
    if startup not in {"editor", "gallery", "docs"}:
        startup = "editor"
    gallery_format = str(general_data.get("default_gallery_format", "PNG")).upper()
    if gallery_format not in {"PNG", "JPEG", "WEBP"}:
        gallery_format = "PNG"
    theme = str(appearance_data.get("theme", payload.get("theme", "blue_amber")))
    raw_recent = appearance_data.get("recent_themes", ())
    recent = tuple(dict.fromkeys(key for key in raw_recent if isinstance(key, str)))[-3:] if isinstance(raw_recent, (list, tuple)) else ()
    grid_maximum = min(99, max(48, _integer(zones_data.get("custom_grid_maximum"), 48)))
    grid_default = min(
        grid_maximum,
        max(2, _integer(zones_data.get("custom_grid_default"), 10)),
    )
    threads = max(0, _integer(performance_data.get("ai_threads"), 0))
    tile_size = _integer(performance_data.get("ai_tile_size"), 0)
    if tile_size not in {0, 256, 512}:
        tile_size = 0
    provider = str(ai_data.get("provider", "CPUExecutionProvider"))
    if provider != "CPUExecutionProvider":
        provider = "CPUExecutionProvider"
    preferred = ai_data.get("preferred_model_id")
    preferred_model = str(preferred).strip() if preferred else None
    model_source = str(ai_data.get("model_source", "managed"))
    if model_source not in {"managed", "custom"}:
        model_source = "managed"
    raw_digest = ai_data.get("model_sha256")
    model_digest = str(raw_digest).strip().lower() if raw_digest else None
    if model_digest and (
        len(model_digest) != 64
        or any(value not in "0123456789abcdef" for value in model_digest)
    ):
        model_digest = None
    text_token_limit = _integer(ai_data.get("text_token_limit"), 200)
    if text_token_limit not in {100, 200, 300, 400}:
        text_token_limit = 200

    return AppSettings(
        general=GeneralSettings(
            startup_page=startup,
            default_gallery_format=gallery_format,
            remember_last_folders=bool(general_data.get("remember_last_folders", True)),
        ),
        appearance=AppearanceSettings(theme=theme, recent_themes=recent),
        zones=ZoneSettings(
            custom_grid_default=grid_default,
            custom_grid_maximum=grid_maximum,
            grid_visible=bool(zones_data.get("grid_visible", True)),
        ),
        performance=PerformanceSettings(ai_threads=threads, ai_tile_size=tile_size),
        ai=AiSettings(
            inference_enabled=bool(ai_data.get("inference_enabled", False)),
            preferred_model_id=preferred_model,
            provider=provider,
            model_source=model_source,
            model_sha256=model_digest,
            text_token_limit=text_token_limit,
        ),
        warnings=WarningSettings(
            suppress_ai_cpu_warning=bool(warning_data.get("suppress_ai_cpu_warning", False)),
            suppress_ai_fidelity_warning=bool(
                warning_data.get("suppress_ai_fidelity_warning", False)
            ),
        ),
        filters=FilterSettings(
            disabled_editor=_disabled_names(filter_data.get("disabled_editor")),
            disabled_zones=_disabled_names(filter_data.get("disabled_zones")),
            disabled_kernel=_disabled_names(filter_data.get("disabled_kernel")),
            show_editor_parameters=filter_data.get("show_editor_parameters", True) is not False,
            show_zone_parameters=filter_data.get("show_zone_parameters", True) is not False,
            show_kernel_parameters=filter_data.get("show_kernel_parameters", True) is not False,
        ),
        legacy_import_complete=bool(payload.get("legacy_import_complete", False)),
        extra=_mapping(payload.get("extra")),
    )


class JsonSettingsRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> AppSettings:
        if not self.path.exists():
            return AppSettings()
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                return AppSettings()
            return _validated_settings(payload)
        except (OSError, ValueError, TypeError):
            return AppSettings()

    def save(self, settings: AppSettings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(settings)
        # Preserve fields introduced by a newer version.  The current models do
        # not need to understand them in order to avoid destroying them.
        try:
            existing = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, OSError, ValueError, TypeError):
            existing = {}
        if isinstance(existing, dict):
            known_top_level = set(payload)
            for key, value in existing.items():
                if key not in known_top_level:
                    payload[key] = value
            for section in (
                "general", "appearance", "zones", "filters", "performance", "ai", "warnings"
            ):
                previous_section = existing.get(section)
                current_section = payload.get(section)
                if isinstance(previous_section, dict) and isinstance(current_section, dict):
                    for key, value in previous_section.items():
                        current_section.setdefault(key, value)
        descriptor, temporary = tempfile.mkstemp(
            prefix="settings-", suffix=".json.tmp", dir=self.path.parent
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, ensure_ascii=False)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise
