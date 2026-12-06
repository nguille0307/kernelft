from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from kernelft.domain.models import AppSettings

if TYPE_CHECKING:
    from kernelft.domain.protocols import SettingsRepository


@dataclass(frozen=True, slots=True)
class ThemeDefinition:
    key: str
    label: str
    background: str
    panel: str
    panel_alt: str
    input: str
    text: str
    muted: str
    primary: str
    accent: str
    accent_hover: str
    border: str
    danger: str


THEMES = {
    "blue_amber": ThemeDefinition(
        "blue_amber", "Blue & Amber", "#0B1220", "#111C2E", "#17243A", "#1E293B",
        "#F8FAFC", "#94A3B8", "#1D4ED8", "#F59E0B", "#D97706", "#29415F", "#EF4444",
    ),
    "terminal_dark": ThemeDefinition(
        "terminal_dark", "Terminal Dark", "#050505", "#0D0D0D", "#161616", "#202020",
        "#F5F5F5", "#A3A3A3", "#00BCD4", "#00E5FF", "#00ACC1", "#333333", "#FF5252",
    ),
    "monochrome_light": ThemeDefinition(
        "monochrome_light", "Monochrome Light", "#F4F4F5", "#FFFFFF", "#E4E4E7", "#FAFAFA",
        "#18181B", "#71717A", "#27272A", "#111827", "#374151", "#D4D4D8", "#DC2626",
    ),
    "tokyo_night": ThemeDefinition(
        "tokyo_night", "Tokyo Night", "#1A1B26", "#24283B", "#292E42", "#1F2335",
        "#C0CAF5", "#7AA2F7", "#7AA2F7", "#E0AF68", "#FF9E64", "#3B4261", "#F7768E",
    ),
    "catppuccin_mocha": ThemeDefinition(
        "catppuccin_mocha", "Catppuccin Mocha", "#1E1E2E", "#181825", "#313244", "#313244",
        "#CDD6F4", "#A6ADC8", "#89B4FA", "#F9E2AF", "#FAB387", "#45475A", "#F38BA8",
    ),
    "dracula": ThemeDefinition(
        "dracula", "Dracula", "#282A36", "#21222C", "#343746", "#44475A",
        "#F8F8F2", "#BFBFBF", "#8BE9FD", "#FFB86C", "#FF79C6", "#6272A4", "#FF5555",
    ),
    "nord": ThemeDefinition(
        "nord", "Nord", "#2E3440", "#3B4252", "#434C5E", "#3B4252",
        "#ECEFF4", "#D8DEE9", "#88C0D0", "#EBCB8B", "#D08770", "#4C566A", "#BF616A",
    ),
    "gruvbox": ThemeDefinition(
        "gruvbox", "Gruvbox", "#282828", "#1D2021", "#3C3836", "#3C3836",
        "#EBDBB2", "#A89984", "#83A598", "#FABD2F", "#FE8019", "#504945", "#FB4934",
    ),
    "solarized_dark": ThemeDefinition(
        "solarized_dark", "Solarized Dark", "#002B36", "#073642", "#0B3B46", "#073642",
        "#EEE8D5", "#93A1A1", "#268BD2", "#B58900", "#CB4B16", "#586E75", "#DC322F",
    ),
}


class ThemeManager:
    def __init__(self, settings_repository: SettingsRepository) -> None:
        self.settings_repository = settings_repository
        self.settings = settings_repository.load()
        if self.settings.appearance.theme not in THEMES:
            self.settings = replace(
                self.settings,
                appearance=replace(self.settings.appearance, theme="blue_amber"),
            )

    @property
    def current(self) -> ThemeDefinition:
        return THEMES[self.settings.appearance.theme]

    def set_theme(self, key: str) -> ThemeDefinition:
        if key not in THEMES:
            raise ValueError(f"Unknown theme: {key}")
        updated = replace(
            self.settings,
            appearance=self.settings.appearance.select(key),
        )
        self.settings_repository.save(updated)
        self.settings = updated
        return self.current

    def update_settings(self, settings: AppSettings) -> None:
        self.settings = settings
