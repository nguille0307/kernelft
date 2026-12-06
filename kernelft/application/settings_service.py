"""Application service for atomic, category-scoped settings updates."""

from __future__ import annotations

from dataclasses import replace

from kernelft.domain.models import AppSettings
from kernelft.domain.protocols import SettingsRepository


SETTINGS_CATEGORIES = (
    "general", "appearance", "zones", "filters", "performance", "ai", "warnings"
)


class SettingsService:
    def __init__(self, repository: SettingsRepository) -> None:
        self.repository = repository
        self.current = repository.load()

    def reload(self) -> AppSettings:
        self.current = self.repository.load()
        return self.current

    def apply_category(self, category: str, value: object) -> AppSettings:
        if category not in SETTINGS_CATEGORIES:
            raise ValueError(f"Unknown settings category: {category}")
        expected = type(getattr(self.current, category))
        if not isinstance(value, expected):
            raise TypeError(f"{category} must be {expected.__name__}")
        updated = replace(self.current, **{category: value})
        return self.apply(updated)

    def apply(self, settings: AppSettings) -> AppSettings:
        """Persist one validated Settings draft with at most one repository write."""
        if not isinstance(settings, AppSettings):
            raise TypeError("settings must be AppSettings")
        appearance = self.current.appearance
        if settings.appearance.theme != appearance.theme:
            appearance = appearance.select(settings.appearance.theme)
        settings = replace(settings, appearance=appearance)
        if settings == self.current:
            return self.current
        self.repository.save(settings)
        self.current = settings
        return settings

    def reset_category(self, category: str) -> object:
        if category not in SETTINGS_CATEGORIES:
            raise ValueError(f"Unknown settings category: {category}")
        return getattr(AppSettings(), category)

    def reset_all(self) -> AppSettings:
        defaults = AppSettings()
        updated = replace(
            defaults,
            legacy_import_complete=self.current.legacy_import_complete,
            extra=dict(self.current.extra),
        )
        self.repository.save(updated)
        self.current = updated
        return updated


class MemorySettingsRepository:
    """Non-persistent fallback used by isolated Qt compositions and tests."""

    def __init__(self, settings: AppSettings | None = None) -> None:
        self.settings = settings or AppSettings()

    def load(self) -> AppSettings:
        return self.settings

    def save(self, settings: AppSettings) -> None:
        self.settings = settings


__all__ = ["MemorySettingsRepository", "SETTINGS_CATEGORIES", "SettingsService"]
