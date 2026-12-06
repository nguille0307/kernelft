"""Kernel Studio Settings with committed, draft, and preview state."""

from __future__ import annotations
from dataclasses import replace

from dataclasses import fields
import os
from pathlib import Path
import re

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractButton,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from kernelft.application.settings_service import SettingsService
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
from kernelft.domain.filter_catalog import (
    IMAGE_FILTER_GROUPS, KERNEL_PRESET_GROUPS, grouped_names,
)
from kernelft.ui.themes import THEMES
from kernelft.infrastructure.neural_edge import (
    NeuralEdgeModelManager,
)

from ..controllers.model_install_coordinator import QtModelInstallCoordinator

from ..visual_system import AsciiComboBox, AsciiPanel
from ..widgets import AsciiActionButton, AsciiCheckBox, AsciiSectionLabel


class SquareDimensionSpinBox(QSpinBox):
    """Keep integer storage while presenting a square dimension unambiguously."""

    def textFromValue(self, value: int) -> str:  # noqa: N802
        return f"{value} × {value}"

    def valueFromText(self, text: str) -> int:  # noqa: N802
        match = re.search(r"\d+", text)
        return int(match.group()) if match else self.minimum()


class SettingsDecisionDialog(QDialog):
    """Small non-native confirmation dialog using Kernel Studio controls."""

    def __init__(
        self,
        title: str,
        message: str,
        actions: tuple[tuple[str, str], ...],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("settings-confirmation-dialog")
        self.setWindowTitle(title)
        self.setModal(True)
        self.choice: str | None = None
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 8, 10, 8)
        root.setSpacing(7)
        root.addWidget(AsciiSectionLabel(title, object_name="settings-confirmation-title"))
        body = QLabel(message)
        body.setObjectName("settings-confirmation-message")
        body.setProperty("role", "docs-body")
        body.setWordWrap(True)
        body.setMinimumWidth(430)
        root.addWidget(body)
        row = QHBoxLayout()
        row.addStretch(1)
        for index, (label, choice) in enumerate(actions):
            button = AsciiActionButton(
                label, object_name=f"settings-confirm-{choice.replace('_', '-')}"
            )
            if index == 0:
                button.setProperty("primary", True)
            button.clicked.connect(lambda _checked=False, value=choice: self._choose(value))
            row.addWidget(button)
        root.addLayout(row)

    def _choose(self, choice: str) -> None:
        self.choice = choice
        self.accept()


class SettingsView(QWidget):
    """Edit one shared draft without persisting previews until Apply."""

    back_requested = Signal()
    category_applied = Signal(str, object)
    all_reset = Signal(object)
    theme_preview_requested = Signal(str)
    theme_cancelled = Signal(str)
    pending_changed = Signal(int, bool)
    feedback_requested = Signal(str, str)

    CATEGORIES = (
        ("general", "GENERAL"),
        ("appearance", "APPEARANCE"),
        ("zones", "ZONES & KERNELS"),
        ("filters", "FILTERS"),
        ("performance", "PERFORMANCE"),
        ("ai", "AI & MODELS"),
        ("warnings", "WARNINGS"),
        ("reset", "RESET"),
    )

    def __init__(
        self,
        service: SettingsService,
        parent: QWidget | None = None,
        *,
        model_manager: NeuralEdgeModelManager | None = None,
    ) -> None:
        super().__init__(parent)
        self.service = service
        self.model_manager = model_manager
        self.model_jobs = QtModelInstallCoordinator(model_manager, self)
        self.model_jobs.completed.connect(self._model_installed)
        self.model_jobs.failed.connect(self._model_install_failed)
        self.model_jobs.busy_changed.connect(self._model_install_busy)
        self._committed = service.current
        self._pages: dict[str, QWidget] = {}
        self._category_buttons: dict[str, QPushButton] = {}
        self._action_buttons: dict[str, tuple[QPushButton, QPushButton, QPushButton]] = {}
        self._current_category = "general"
        self._loading = False
        self._pending_count = 0
        self._draft_valid = True
        self._filter_updating = False
        self._draft_model_source = self._committed.ai.model_source
        self._draft_model_sha256 = self._committed.ai.model_sha256
        self.setObjectName("settings-page")
        self.setProperty("role", "settings-page")
        self._build_ui()
        self._connect_draft_controls()
        self._load_all(self._committed)
        self.set_category("general")
        self._configure_focus_order()

    @property
    def has_pending_changes(self) -> bool:
        return self._pending_count > 0 or self.model_jobs.pending

    @property
    def pending_count(self) -> int:
        return self._pending_count

    @property
    def draft_is_valid(self) -> bool:
        return self._draft_valid

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(5, 4, 5, 4)
        root.setSpacing(5)
        index = AsciiPanel(
            "SETTINGS", object_name="settings-index-panel", body_name="settings-index-body"
        )
        index.setMinimumWidth(218)
        index.setMaximumWidth(250)
        index.body_layout.setContentsMargins(4, 1, 4, 3)
        index.body_layout.setSpacing(1)
        for key, label in self.CATEGORIES:
            button = AsciiActionButton(label, object_name=f"settings-category-{key}")
            button.setProperty("role", "settings-category")
            button.clicked.connect(lambda _checked=False, value=key: self.set_category(value))
            self._category_buttons[key] = button
            index.body_layout.addWidget(button)
        index.body_layout.addStretch(1)
        self.back_button = AsciiActionButton("← BACK TO EDITOR", object_name="settings-back")
        self.back_button.clicked.connect(self.back_requested)
        index.body_layout.addWidget(self.back_button)
        root.addWidget(index)

        content = AsciiPanel(
            "CONFIGURATION", object_name="settings-content-panel", body_name="settings-content-body"
        )
        content.body_layout.setContentsMargins(4, 2, 4, 3)
        self.stack = QStackedWidget()
        self.stack.setObjectName("settings-stack")
        self.stack.setProperty("role", "technical-stack")
        for key, _label in self.CATEGORIES:
            page = getattr(self, f"_build_{key}_page")()
            self._pages[key] = page
            self.stack.addWidget(page)
        content.body_layout.addWidget(self.stack)
        root.addWidget(content, 1)

    def _page(self, title: str, description: str) -> tuple[QWidget, QVBoxLayout, QFormLayout]:
        scroll = QScrollArea()
        page_key = title.lower().replace(" & ", "-").replace(" ", "-")
        scroll.setObjectName(f"settings-{page_key}-scroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameStyle(0)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        body.setProperty("role", "settings-page-body")
        layout = QVBoxLayout(body)
        layout.setContentsMargins(8, 5, 12, 8)
        layout.setSpacing(7)
        heading = QLabel(title)
        heading.setProperty("role", "docs-heading")
        layout.addWidget(heading)
        explanation = QLabel(description)
        explanation.setWordWrap(True)
        explanation.setProperty("role", "docs-body")
        explanation.setMaximumWidth(600)
        layout.addWidget(explanation)
        form_host = QWidget()
        form_host.setObjectName(f"settings-{page_key}-form")
        form_host.setProperty("role", "settings-form")
        form_host.setMinimumWidth(0)
        form_host.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        form = QFormLayout(form_host)
        form.setContentsMargins(0, 3, 0, 4)
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(6)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        layout.addWidget(form_host)
        scroll.setWidget(body)
        return scroll, layout, form

    @staticmethod
    def _combo(name: str, items: tuple[tuple[str, object], ...]) -> QComboBox:
        combo = AsciiComboBox(object_name=name)
        combo.setMinimumWidth(220)
        combo.setMaximumWidth(280)
        for label, value in items:
            combo.addItem(label, value)
        return combo

    @staticmethod
    def _section(form: QFormLayout, title: str, key: str) -> None:
        form.addRow(AsciiSectionLabel(title, object_name=f"settings-section-{key}"))

    @staticmethod
    def _help(text: str, name: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName(name)
        label.setProperty("role", "settings-help")
        label.setWordWrap(True)
        label.setMaximumWidth(440)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        return label

    @staticmethod
    def _dimension_field(spin: SquareDimensionSpinBox, key: str) -> QWidget:
        spin.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        row = QWidget()
        row.setObjectName(f"settings-{key}-dimension-row")
        row.setProperty("role", "settings-dimension-row")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addWidget(spin)
        decrement = QPushButton("[-]")
        decrement.setObjectName(f"settings-{key}-decrement")
        decrement.setProperty("role", "ascii-step")
        decrement.clicked.connect(spin.stepDown)
        increment = QPushButton("[+]")
        increment.setObjectName(f"settings-{key}-increment")
        increment.setProperty("role", "ascii-step")
        increment.clicked.connect(spin.stepUp)
        layout.addWidget(decrement)
        layout.addWidget(increment)
        layout.addStretch(1)
        return row

    def _actions(self, category: str, layout: QVBoxLayout) -> None:
        error = QLabel()
        error.setObjectName(f"settings-{category}-error")
        error.setProperty("role", "inline-error")
        error.setWordWrap(True)
        error.hide()
        setattr(self, f"{category}_error", error)
        layout.addWidget(error)
        layout.addStretch(1)
        row = QWidget()
        row.setProperty("role", "settings-actions")
        grid = QGridLayout(row)
        grid.setContentsMargins(0, 6, 0, 0)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 0)
        grid.setColumnStretch(2, 0)
        label = {
            "appearance": "THEME",
            "zones": "ZONE",
        }.get(category, dict(self.CATEGORIES)[category])
        restore = AsciiActionButton(
            "RESTORE DEFAULTS", object_name=f"settings-{category}-restore"
        )
        restore.setToolTip(f"Restore {label.lower()} defaults in the draft")
        cancel = AsciiActionButton("CANCEL", object_name=f"settings-{category}-cancel")
        apply = AsciiActionButton("APPLY", object_name=f"settings-{category}-apply")
        apply.setProperty("primary", True)
        restore.clicked.connect(lambda: self._restore_draft(category))
        cancel.clicked.connect(lambda: self._cancel(category))
        apply.clicked.connect(lambda: self._apply(category))
        grid.addWidget(restore, 0, 0, 1, 3, Qt.AlignmentFlag.AlignLeft)
        grid.addWidget(cancel, 1, 1)
        grid.addWidget(apply, 1, 2)
        self._action_buttons[category] = (restore, cancel, apply)
        layout.addWidget(row)

    def _build_general_page(self) -> QWidget:
        page, layout, form = self._page(
            "GENERAL",
            "Choose how Kernel Studio opens and which defaults are used for everyday workflows.",
        )
        self._section(form, "STARTUP", "general-startup")
        self.startup_page = self._combo(
            "settings-startup-page", (("Editor", "editor"), ("Gallery", "gallery"), ("Docs", "docs"))
        )
        form.addRow("Startup page", self.startup_page)
        self._section(form, "FILES", "general-files")
        self.remember_folders = AsciiCheckBox(
            "Remember recent folders", object_name="settings-remember-folders"
        )
        form.addRow(self.remember_folders)
        form.addRow(self._help(
            "When disabled, new folder paths are not recorded. Existing history is kept.",
            "settings-remember-folders-help",
        ))
        self._section(form, "EXPORT", "general-export")
        self.gallery_format = self._combo(
            "settings-gallery-format", (("PNG", "PNG"), ("JPEG", "JPEG"), ("WebP", "WEBP"))
        )
        form.addRow("Default gallery export format", self.gallery_format)
        self._actions("general", layout)
        return page

    def _build_appearance_page(self) -> QWidget:
        page, layout, form = self._page(
            "APPEARANCE",
            "Theme changes are previewed immediately. Apply saves them; Cancel restores the saved theme.",
        )
        self._section(form, "THEME", "appearance-theme")
        self.appearance_theme = self._combo(
            "settings-theme", tuple((theme.label, key) for key, theme in THEMES.items())
        )
        form.addRow("Theme", self.appearance_theme)
        self._actions("appearance", layout)
        return page

    def _build_zones_page(self) -> QWidget:
        page, layout, form = self._page(
            "ZONES & KERNELS",
            "Configure the default and maximum dimensions available for custom zone grids. Lowering the maximum does not modify existing drafts.",
        )
        self._section(form, "GRID", "zones-grid")
        self.zone_default = SquareDimensionSpinBox()
        self.zone_default.setObjectName("settings-zone-default")
        self.zone_default.setProperty("role", "settings-dimension")
        self.zone_default.setRange(2, 99)
        self.zone_default.setFixedWidth(136)
        self.zone_maximum = SquareDimensionSpinBox()
        self.zone_maximum.setObjectName("settings-zone-maximum")
        self.zone_maximum.setProperty("role", "settings-dimension")
        self.zone_maximum.setRange(48, 99)
        self.zone_maximum.setFixedWidth(136)
        form.addRow(
            "Default custom grid", self._dimension_field(self.zone_default, "zone-default")
        )
        form.addRow(self._help(
            "Initial size for new custom zone grids.",
            "settings-zone-default-help",
        ))
        form.addRow(
            "Maximum custom grid", self._dimension_field(self.zone_maximum, "zone-maximum")
        )
        form.addRow(self._help(
            "Largest size for new grids. Existing larger drafts are preserved.",
            "settings-zone-maximum-help",
        ))
        self._section(form, "OVERLAY", "zones-overlay")
        self.zone_grid_visible = AsciiCheckBox(
            "Grid overlay by default", object_name="settings-zone-grid-visible"
        )
        form.addRow(self.zone_grid_visible)
        form.addRow(self._help(
            "Initial overlay state for new editor sessions. Open documents are unchanged.",
            "settings-zone-overlay-help",
        ))
        self._actions("zones", layout)
        return page

    def _build_filters_page(self) -> QWidget:
        page, layout, _form = self._page(
            "FILTERS",
            "Choose filters for Editor, Zones and Kernel. Apply saves the choices across restarts.",
        )
        mode_row = QHBoxLayout()
        mode_row.addWidget(QLabel("AREA"))
        self.filter_mode = self._combo(
            "settings-filter-mode",
            (("Editor", "editor"), ("Zones", "zone"), ("Kernel presets", "kernel")),
        )
        mode_row.addWidget(self.filter_mode)
        mode_row.addStretch(1)
        self.filter_apply_all = AsciiCheckBox(
            "Change all areas", object_name="settings-filter-apply-all"
        )
        self.filter_apply_all.setToolTip(
            "Also change matching filters and parameter visibility in other areas; group and ALL switches affect every area."
        )
        layout.insertLayout(2, mode_row)
        layout.insertWidget(3, self.filter_apply_all)
        self.filter_mode_stack = QStackedWidget()
        self.filter_mode_stack.setObjectName("settings-filter-mode-stack")
        self._filter_checks: dict[str, dict[str, AsciiCheckBox]] = {}
        self._filter_parameter_checks: dict[str, AsciiCheckBox] = {}
        self._filter_parameter_notices: dict[str, QLabel] = {}
        self._filter_group_checks: dict[str, dict[str, AsciiCheckBox]] = {}
        self._filter_group_hosts: dict[str, dict[str, QWidget]] = {}
        self._filter_group_expanders: dict[str, dict[str, QPushButton]] = {}
        self._filter_all_checks: dict[str, AsciiCheckBox] = {}
        for mode in ("editor", "zone", "kernel"):
            groups = KERNEL_PRESET_GROUPS if mode == "kernel" else IMAGE_FILTER_GROUPS
            body = QWidget()
            body_layout = QVBoxLayout(body)
            body_layout.setContentsMargins(0, 2, 0, 2)
            body_layout.setSpacing(4)
            parameters_check = AsciiCheckBox(
                "Show parameters", object_name=f"settings-filter-{mode}-parameters"
            )
            parameters_check.setToolTip(
                "Hide adjustment controls in this area. Filters keep their current values; "
                "Gabor needs visible parameters and will be unavailable in Editor and Zones."
            )
            parameters_check.toggled.connect(
                lambda checked, area=mode: self._toggle_filter_parameters(area, checked)
            )
            self._filter_parameter_checks[mode] = parameters_check
            body_layout.addWidget(parameters_check)
            notice = QLabel(
                "Gabor is unavailable while parameters are hidden. "
                "Current values are retained."
                if mode != "kernel" else "Custom matrix remains available. Current values are retained."
            )
            notice.setObjectName(f"settings-filter-{mode}-parameter-notice")
            notice.setProperty("role", "panel-help")
            notice.setWordWrap(True)
            notice.setMinimumWidth(0)
            self._filter_parameter_notices[mode] = notice
            body_layout.addWidget(notice)
            all_check = AsciiCheckBox(
                "All filters", object_name=f"settings-filter-{mode}-all"
            )
            all_check.toggled.connect(
                lambda checked, area=mode: self._toggle_filter_all(area, checked)
            )
            self._filter_all_checks[mode] = all_check
            body_layout.addWidget(all_check)
            self._filter_checks[mode] = {}
            self._filter_group_checks[mode] = {}
            self._filter_group_hosts[mode] = {}
            self._filter_group_expanders[mode] = {}
            for group, names in groups:
                group_row = QHBoxLayout()
                expand = AsciiActionButton(
                    "[+]", object_name=f"settings-filter-{mode}-expand-{group.lower()}"
                )
                expand.setFixedWidth(40)
                expand.setToolTip(f"Show or hide {group.lower()} filters")
                self._filter_group_expanders[mode][group] = expand
                group_row.addWidget(expand)
                group_check = AsciiCheckBox(
                    f"{group} · group", object_name=f"settings-filter-{mode}-group-{group.lower()}"
                )
                group_check.toggled.connect(
                    lambda checked, area=mode, family=group: self._toggle_filter_group(area, family, checked)
                )
                self._filter_group_checks[mode][group] = group_check
                group_row.addWidget(group_check, 1)
                body_layout.addLayout(group_row)
                items_host = QWidget()
                items_layout = QVBoxLayout(items_host)
                items_layout.setContentsMargins(40, 0, 0, 2)
                items_layout.setSpacing(3)
                for name in names:
                    check = AsciiCheckBox(
                        name, object_name=f"settings-filter-{mode}-{re.sub('[^a-z0-9]+', '-', name.lower()).strip('-')}"
                    )
                    check.toggled.connect(
                        lambda checked, area=mode, item=name: self._toggle_filter_item(area, item, checked)
                    )
                    self._filter_checks[mode][name] = check
                    items_layout.addWidget(check)
                items_host.hide()
                expand.clicked.connect(
                    lambda _checked=False, host=items_host, button=expand: self._toggle_filter_group_expansion(host, button)
                )
                self._filter_group_hosts[mode][group] = items_host
                body_layout.addWidget(items_host)
            body_layout.addStretch(1)
            self.filter_mode_stack.addWidget(body)
        self.filter_mode.currentIndexChanged.connect(
            lambda index: self.filter_mode_stack.setCurrentIndex(index)
        )
        layout.addWidget(self.filter_mode_stack)
        layout.addWidget(self._help(
            "Kernel uses presets; custom matrices remain available. Change all areas applies matching names or entire groups.",
            "settings-filter-scope-help",
        ))
        self._actions("filters", layout)
        return page

    @staticmethod
    def _toggle_filter_group_expansion(host: QWidget, button: QPushButton) -> None:
        expanded = not host.isVisible()
        host.setVisible(expanded)
        button.setText("[-]" if expanded else "[+]")

    def _set_filter_checks(self, mode: str, names: tuple[str, ...], checked: bool) -> None:
        self._filter_updating = True
        try:
            for name in names:
                check = self._filter_checks[mode].get(name)
                if check is not None:
                    check.setChecked(checked)
        finally:
            self._filter_updating = False
        self._sync_filter_groups()
        if not self._loading:
            self._refresh_pending()

    def _toggle_filter_parameters(self, mode: str, checked: bool) -> None:
        if self._loading or self._filter_updating:
            return
        areas = ("editor", "zone", "kernel") if self.filter_apply_all.isChecked() else (mode,)
        self._filter_updating = True
        try:
            for area in areas:
                self._filter_parameter_checks[area].setChecked(checked)
        finally:
            self._filter_updating = False
        self._sync_filter_parameter_notices()
        self._refresh_pending()

    def _sync_filter_parameter_notices(self) -> None:
        for mode in ("editor", "zone", "kernel"):
            visible = self._filter_parameter_checks[mode].isChecked()
            self._filter_parameter_notices[mode].setVisible(not visible)
            if mode != "kernel":
                self._filter_checks[mode]["Gabor"].setToolTip(
                    "Gabor requires visible parameters. It remains saved here, "
                    "but is hidden from the app until parameters are shown again."
                    if not visible else "Gabor requires its parameter controls to remain visible."
                )

    def _toggle_filter_item(self, mode: str, name: str, checked: bool) -> None:
        if self._loading or self._filter_updating:
            return
        if self.filter_apply_all.isChecked():
            for area in ("editor", "zone", "kernel"):
                self._set_filter_checks(area, (name,), checked)
        else:
            self._set_filter_checks(mode, (name,), checked)

    def _toggle_filter_group(self, mode: str, group: str, checked: bool) -> None:
        if self._loading or self._filter_updating:
            return
        areas = ("editor", "zone", "kernel") if self.filter_apply_all.isChecked() else (mode,)
        for area in areas:
            groups = KERNEL_PRESET_GROUPS if area == "kernel" else IMAGE_FILTER_GROUPS
            names = next((names for title, names in groups if title == group), ())
            self._set_filter_checks(area, names, checked)

    def _toggle_filter_all(self, mode: str, checked: bool) -> None:
        if self._loading or self._filter_updating:
            return
        areas = ("editor", "zone", "kernel") if self.filter_apply_all.isChecked() else (mode,)
        for area in areas:
            self._set_filter_checks(area, grouped_names(area), checked)

    def _sync_filter_groups(self) -> None:
        self._filter_updating = True
        try:
            for mode in ("editor", "zone", "kernel"):
                groups = KERNEL_PRESET_GROUPS if mode == "kernel" else IMAGE_FILTER_GROUPS
                for group, names in groups:
                    count = sum(self._filter_checks[mode][name].isChecked() for name in names)
                    check = self._filter_group_checks[mode][group]
                    check.setChecked(count == len(names))
                    check.set_label(f"{group} · {count}/{len(names)} active")
                count = sum(check.isChecked() for check in self._filter_checks[mode].values())
                total = len(self._filter_checks[mode])
                all_check = self._filter_all_checks[mode]
                all_check.setChecked(count == total)
                all_check.set_label(f"All filters · {count}/{total} active")
        finally:
            self._filter_updating = False

    def _load_filters(self, settings: FilterSettings) -> None:
        self._filter_updating = True
        try:
            for mode in ("editor", "zone", "kernel"):
                self._filter_parameter_checks[mode].setChecked(settings.parameters_visible(mode))
                disabled = set(settings.disabled(mode))
                for name, check in self._filter_checks[mode].items():
                    check.setChecked(name not in disabled)
        finally:
            self._filter_updating = False
        self._sync_filter_groups()
        self._sync_filter_parameter_notices()

    def _build_performance_page(self) -> QWidget:
        page, layout, form = self._page(
            "PERFORMANCE",
            "Apply CPU threads and tile size to Neural Edge. InstructIR uses the CPU thread setting when its model is selected. Auto uses runtime defaults.",
        )
        thread_items = [("Auto", 0)] + [
            (str(value), value) for value in range(1, max(2, min(16, os.cpu_count() or 1)) + 1)
        ]
        self.ai_threads = self._combo("settings-ai-threads", tuple(thread_items))
        self.ai_tile_size = self._combo(
            "settings-ai-tile", (("Auto", 0), ("256 px", 256), ("512 px", 512))
        )
        form.addRow("AI CPU threads", self.ai_threads)
        form.addRow("AI tile size", self.ai_tile_size)
        self._actions("performance", layout)
        return page

    def _build_ai_page(self) -> QWidget:
        page, layout, form = self._page(
            "AI & MODELS",
            "Install a validated Neural Edge ONNX artifact or return to the managed default. Models are copied into immutable content-addressed storage.",
        )
        self.ai_enabled = AsciiCheckBox("Enable Neural Edge", object_name="settings-ai-enabled")
        self.ai_enabled.setObjectName("settings-ai-enabled")
        self.preferred_model = QLineEdit()
        self.preferred_model.setObjectName("settings-preferred-model")
        self.preferred_model.setPlaceholderText("No registered model")
        self.preferred_model.setReadOnly(True)
        self.preferred_model.setToolTip("Model ID recorded during installation. Use the model actions below to change the model.")
        self.ai_provider = self._combo(
            "settings-ai-provider", (("CPU (ONNX Runtime)", "CPUExecutionProvider"),)
        )
        self.ai_provider.setEnabled(False)
        self.ai_provider.setToolTip("This build supports CPU execution only.")
        form.addRow("Preference", self.ai_enabled)
        form.addRow("Installed model ID", self.preferred_model)
        form.addRow("Provider", self.ai_provider)
        self.model_source_status = QLabel("SOURCE MANAGED | SHA --")
        self.model_source_status.setObjectName("settings-neural-edge-model-source")
        self.model_source_status.setWordWrap(True)
        form.addRow("Neural Edge", self.model_source_status)
        self.text_token_limit = self._combo(
            "settings-text-token-limit",
            (("100 tokens", 100), ("200 tokens (default)", 200),
             ("300 tokens", 300), ("400 tokens", 400)),
        )
        self.text_token_limit.setToolTip(
            "Maximum InstructIR WordPiece tokens, including [CLS] and [SEP]. Longer instructions are rejected."
        )
        form.addRow("Reconstruction text", self.text_token_limit)
        model_actions = QVBoxLayout()
        self.install_neural_edge = AsciiActionButton(
            "LOAD FROM ANOTHER LOCATION",
            object_name="settings-install-neural-edge",
        )
        self.use_managed_neural_edge = AsciiActionButton(
            "USE MANAGED DEFAULT",
            object_name="settings-use-managed-neural-edge",
        )
        self.install_neural_edge.setMinimumWidth(0)
        self.use_managed_neural_edge.setMinimumWidth(0)
        self.install_neural_edge.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.use_managed_neural_edge.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.install_neural_edge.setEnabled(self.model_manager is not None)
        self.use_managed_neural_edge.setEnabled(self.model_manager is not None)
        self.install_neural_edge.clicked.connect(self._choose_neural_edge_model)
        self.use_managed_neural_edge.clicked.connect(self._use_managed_default)
        model_actions.addWidget(self.install_neural_edge)
        model_actions.addWidget(self.use_managed_neural_edge)
        form.addRow(model_actions)
        self._actions("ai", layout)
        return page

    def _build_warnings_page(self) -> QWidget:
        page, layout, form = self._page(
            "WARNINGS",
            "These options hide the CPU-cost and fidelity notes in Neural Edge. Apply changes to update the workspace; restore defaults to show both notes again.",
        )
        self.hide_cpu_warning = AsciiCheckBox("Hide CPU-cost warning", object_name="settings-hide-ai-cpu-warning")
        self.hide_cpu_warning.setObjectName("settings-hide-ai-cpu-warning")
        self.hide_fidelity_warning = AsciiCheckBox("Hide fidelity warning", object_name="settings-hide-ai-fidelity-warning")
        self.hide_fidelity_warning.setObjectName("settings-hide-ai-fidelity-warning")
        form.addRow("Compute", self.hide_cpu_warning)
        form.addRow("Fidelity", self.hide_fidelity_warning)
        self._actions("warnings", layout)
        return page

    def _refresh_model_source_status(self) -> None:
        if not hasattr(self, "model_source_status"):
            return
        digest = self._draft_model_sha256
        short = f"{digest[:12]}…" if digest else "--"
        self.model_source_status.setText(
            f"SOURCE {self._draft_model_source.upper()} | SHA {short}"
        )

    def _choose_neural_edge_model(self) -> None:
        selected, _filter = QFileDialog.getOpenFileName(
            self,
            "Load Neural Edge ONNX model",
            str(Path.cwd()),
            "ONNX models (*.onnx)",
        )
        if selected:
            self.install_neural_edge_model(Path(selected))

    def install_neural_edge_model(
        self,
        model_path: Path,
        contract_path: Path | None = None,
    ) -> bool:
        """Queue validation/installation; True means accepted, not yet installed."""
        if self.model_manager is None:
            self._show_error("ai", "MODEL STORAGE IS NOT AVAILABLE")
            return False
        accepted = self.model_jobs.request("custom", model_path, contract_path)
        if accepted:
            self._show_error("ai", "VALIDATING MODEL...")
        return accepted

    def _use_managed_default(self) -> None:
        if self.model_manager is None:
            self._show_error("ai", "MODEL STORAGE IS NOT AVAILABLE")
            return
        if self.model_jobs.request("managed"):
            self._show_error("ai", "VALIDATING MANAGED MODEL...")

    def _model_installed(self, source: str, installed: object) -> None:
        self._draft_model_source = source
        self._draft_model_sha256 = installed.sha256
        self.preferred_model.setText(installed.contract.model_id)
        self.ai_enabled.setChecked(True)
        self._refresh_model_source_status()
        self._show_error("ai")
        self._refresh_pending()
        self.feedback_requested.emit("info", "MODEL VALIDATED — APPLY SETTINGS TO ACTIVATE")

    def _model_install_failed(self, error: str) -> None:
        self._show_error("ai", error.upper())
        self.feedback_requested.emit("error", "NEURAL EDGE MODEL WAS NOT SELECTED")

    def _model_install_busy(self, busy: bool) -> None:
        self.install_neural_edge.setEnabled(not busy and self.model_manager is not None)
        self.use_managed_neural_edge.setEnabled(not busy and self.model_manager is not None)
        self.ai_enabled.setEnabled(not busy)
        self.preferred_model.setEnabled(not busy)
        self._refresh_pending()

    def closeEvent(self, event) -> None:
        self.model_jobs.close()
        super().closeEvent(event)

    def _build_reset_page(self) -> QWidget:
        page, layout, _form = self._page(
            "RESET",
            "Restore every preference to its default. Gallery images, model files, editor history, projects, and migration state are not deleted.",
        )
        warning = QLabel(
            "This action changes saved preferences only and requires confirmation. Unknown settings from newer versions are preserved."
        )
        warning.setObjectName("settings-reset-warning")
        warning.setProperty("role", "settings-warning")
        warning.setWordWrap(True)
        warning.setMaximumWidth(520)
        layout.addWidget(warning)
        self.reset_error = QLabel()
        self.reset_error.setObjectName("settings-reset-error")
        self.reset_error.setProperty("role", "inline-error")
        self.reset_error.hide()
        layout.addWidget(self.reset_error)
        layout.addStretch(1)
        reset = AsciiActionButton("RESTORE ALL SETTINGS", object_name="settings-reset-all")
        reset.setProperty("warning", True)
        reset.clicked.connect(self._reset_all)
        layout.addWidget(reset, 0, Qt.AlignmentFlag.AlignLeft)
        return page

    def _connect_draft_controls(self) -> None:
        controls = (
            self.startup_page, self.gallery_format, self.remember_folders,
            self.appearance_theme, self.zone_default, self.zone_maximum,
            self.zone_grid_visible, self.ai_threads, self.ai_tile_size,
            self.ai_enabled, self.preferred_model, self.ai_provider, self.text_token_limit,
            self.hide_cpu_warning, self.hide_fidelity_warning,
            self.filter_mode, self.filter_apply_all,
        )
        for control in controls:
            if isinstance(control, QComboBox):
                control.currentIndexChanged.connect(self._draft_changed)
            elif isinstance(control, QSpinBox):
                control.valueChanged.connect(self._draft_changed)
            elif isinstance(control, QLineEdit):
                control.textChanged.connect(self._draft_changed)
            elif isinstance(control, QAbstractButton):
                control.toggled.connect(self._draft_changed)
        self.appearance_theme.currentIndexChanged.connect(self._preview_theme)

    def _configure_focus_order(self) -> None:
        filter_controls: list[QWidget] = [self.filter_mode, self.filter_apply_all]
        for mode in ("editor", "zone", "kernel"):
            filter_controls.append(self._filter_parameter_checks[mode])
            filter_controls.append(self._filter_all_checks[mode])
            groups = KERNEL_PRESET_GROUPS if mode == "kernel" else IMAGE_FILTER_GROUPS
            for group, names in groups:
                filter_controls.extend((
                    self._filter_group_expanders[mode][group],
                    self._filter_group_checks[mode][group],
                ))
                filter_controls.extend(self._filter_checks[mode][name] for name in names)
        chains = {
            "general": (self.startup_page, self.remember_folders, self.gallery_format),
            "appearance": (self.appearance_theme,),
            "zones": (self.zone_default, self.zone_maximum, self.zone_grid_visible),
            "filters": tuple(filter_controls),
            "performance": (self.ai_threads, self.ai_tile_size),
            "ai": (self.ai_enabled, self.preferred_model, self.ai_provider, self.text_token_limit),
            "warnings": (self.hide_cpu_warning, self.hide_fidelity_warning),
        }
        for category, controls in chains.items():
            restore, cancel, apply = self._action_buttons[category]
            chain = (self._category_buttons[category], *controls, restore, cancel, apply)
            for first, second in zip(chain, chain[1:]):
                QWidget.setTabOrder(first, second)

    def set_category(self, category: str) -> None:
        if category not in self._pages:
            raise ValueError(f"Unknown settings category: {category}")
        self._current_category = category
        self.stack.setCurrentWidget(self._pages[category])
        for key, button in self._category_buttons.items():
            button.setProperty("active", key == category)
            button.style().unpolish(button)
            button.style().polish(button)

    @staticmethod
    def _set_combo(combo: QComboBox, value: object) -> None:
        index = combo.findData(value)
        if index < 0 and combo.objectName() == "settings-ai-threads" and isinstance(value, int) and value >= 0:
            combo.addItem(f"{value} (saved)", value)
            index = combo.findData(value)
        combo.setCurrentIndex(max(0, index))

    def _load_all(self, settings: AppSettings) -> None:
        self.model_jobs.invalidate()
        self._loading = True
        try:
            self._set_combo(self.startup_page, settings.general.startup_page)
            self._set_combo(self.gallery_format, settings.general.default_gallery_format)
            self.remember_folders.setChecked(settings.general.remember_last_folders)
            self._set_combo(self.appearance_theme, settings.appearance.theme)
            self.zone_default.setValue(settings.zones.custom_grid_default)
            self.zone_maximum.setValue(settings.zones.custom_grid_maximum)
            self.zone_grid_visible.setChecked(settings.zones.grid_visible)
            self._load_filters(settings.filters)
            self._set_combo(self.ai_threads, settings.performance.ai_threads)
            self._set_combo(self.ai_tile_size, settings.performance.ai_tile_size)
            self.ai_enabled.setChecked(settings.ai.inference_enabled)
            self.preferred_model.setText(settings.ai.preferred_model_id or "")
            self._set_combo(self.ai_provider, settings.ai.provider)
            self._set_combo(self.text_token_limit, settings.ai.text_token_limit)
            self._draft_model_source = settings.ai.model_source
            self._draft_model_sha256 = settings.ai.model_sha256
            self._refresh_model_source_status()
            self.hide_cpu_warning.setChecked(settings.warnings.suppress_ai_cpu_warning)
            self.hide_fidelity_warning.setChecked(settings.warnings.suppress_ai_fidelity_warning)
        finally:
            self._loading = False
        self._refresh_pending()

    def _load_category(self, category: str, value: object) -> None:
        if category == "ai":
            self.model_jobs.invalidate()
        self._loading = True
        try:
            if category == "general" and isinstance(value, GeneralSettings):
                self._set_combo(self.startup_page, value.startup_page)
                self._set_combo(self.gallery_format, value.default_gallery_format)
                self.remember_folders.setChecked(value.remember_last_folders)
            elif category == "appearance" and isinstance(value, AppearanceSettings):
                self._set_combo(self.appearance_theme, value.theme)
            elif category == "zones" and isinstance(value, ZoneSettings):
                self.zone_default.setValue(value.custom_grid_default)
                self.zone_maximum.setValue(value.custom_grid_maximum)
                self.zone_grid_visible.setChecked(value.grid_visible)
            elif category == "performance" and isinstance(value, PerformanceSettings):
                self._set_combo(self.ai_threads, value.ai_threads)
                self._set_combo(self.ai_tile_size, value.ai_tile_size)
            elif category == "filters" and isinstance(value, FilterSettings):
                self._load_filters(value)
            elif category == "ai" and isinstance(value, AiSettings):
                self.ai_enabled.setChecked(value.inference_enabled)
                self.preferred_model.setText(value.preferred_model_id or "")
                self._set_combo(self.ai_provider, value.provider)
                self._set_combo(self.text_token_limit, value.text_token_limit)
                self._draft_model_source = value.model_source
                self._draft_model_sha256 = value.model_sha256
                self._refresh_model_source_status()
            elif category == "warnings" and isinstance(value, WarningSettings):
                self.hide_cpu_warning.setChecked(value.suppress_ai_cpu_warning)
                self.hide_fidelity_warning.setChecked(value.suppress_ai_fidelity_warning)
        finally:
            self._loading = False
        self._refresh_pending()

    def begin_session(self, settings: AppSettings) -> None:
        self._committed = settings
        self._load_all(settings)

    def reload(self, settings: AppSettings) -> None:
        self.begin_session(settings)

    def _value_for(self, category: str) -> object:
        if category == "general":
            return GeneralSettings(
                startup_page=str(self.startup_page.currentData()),
                default_gallery_format=str(self.gallery_format.currentData()),
                remember_last_folders=self.remember_folders.isChecked(),
            )
        if category == "appearance":
            return replace(self._committed.appearance, theme=str(self.appearance_theme.currentData()))
        if category == "zones":
            if self.zone_default.value() > self.zone_maximum.value():
                raise ValueError("DEFAULT GRID CANNOT EXCEED MAXIMUM GRID")
            return self._value_for_unvalidated_zones()
        if category == "performance":
            return PerformanceSettings(
                ai_threads=int(self.ai_threads.currentData()),
                ai_tile_size=int(self.ai_tile_size.currentData()),
            )
        if category == "filters":
            disabled = {}
            for mode in ("editor", "zone", "kernel"):
                # Preserve newer names that this build cannot display.
                unknown = tuple(name for name in self._committed.filters.disabled(mode) if name not in self._filter_checks[mode])
                disabled[mode] = unknown + tuple(
                    name for name, check in self._filter_checks[mode].items() if not check.isChecked()
                )
            return FilterSettings(
                disabled_editor=disabled["editor"],
                disabled_zones=disabled["zone"],
                disabled_kernel=disabled["kernel"],
                show_editor_parameters=self._filter_parameter_checks["editor"].isChecked(),
                show_zone_parameters=self._filter_parameter_checks["zone"].isChecked(),
                show_kernel_parameters=self._filter_parameter_checks["kernel"].isChecked(),
            )
        if category == "ai":
            model_id = self.preferred_model.text().strip() or None
            return AiSettings(
                inference_enabled=self.ai_enabled.isChecked(),
                preferred_model_id=model_id,
                provider=str(self.ai_provider.currentData()),
                model_source=self._draft_model_source,
                model_sha256=self._draft_model_sha256,
                text_token_limit=int(self.text_token_limit.currentData()),
            )
        if category == "warnings":
            return WarningSettings(
                suppress_ai_cpu_warning=self.hide_cpu_warning.isChecked(),
                suppress_ai_fidelity_warning=self.hide_fidelity_warning.isChecked(),
            )
        raise ValueError(f"Unknown settings category: {category}")

    def _draft_settings(self) -> AppSettings:
        return AppSettings(
            schema_version=self._committed.schema_version,
            general=self._value_for("general"),
            appearance=self._value_for("appearance"),
            zones=self._value_for("zones"),
            performance=self._value_for("performance"),
            ai=self._value_for("ai"),
            warnings=self._value_for("warnings"),
            filters=self._value_for("filters"),
            legacy_import_complete=self._committed.legacy_import_complete,
            extra=dict(self._committed.extra),
        )

    @staticmethod
    def _difference_count(first: object, second: object) -> int:
        return sum(
            getattr(first, item.name) != getattr(second, item.name)
            for item in fields(first)
        )

    def _pending_snapshot(self) -> tuple[int, bool]:
        count = 0
        valid = True
        for category in ("general", "appearance", "zones", "filters", "performance", "ai", "warnings"):
            try:
                value = self._value_for(category)
            except ValueError:
                valid = False
                value = self._value_for_unvalidated_zones() if category == "zones" else None
            if value is not None:
                count += self._difference_count(value, getattr(self._committed, category))
        return count, valid

    def _value_for_unvalidated_zones(self) -> ZoneSettings:
        return ZoneSettings(
            custom_grid_default=self.zone_default.value(),
            custom_grid_maximum=self.zone_maximum.value(),
            grid_visible=self.zone_grid_visible.isChecked(),
        )

    def _draft_changed(self, *_args: object) -> None:
        if not self._loading:
            self._refresh_pending()

    def _refresh_pending(self) -> None:
        count, valid = self._pending_snapshot()
        self._pending_count = count
        self._draft_valid = valid and not self.model_jobs.pending
        for _restore, cancel, apply in self._action_buttons.values():
            cancel.setEnabled(count > 0 or self.model_jobs.pending)
            apply.setEnabled(count > 0 and self._draft_valid)
        self._show_error(
            "zones", None if valid else "DEFAULT GRID CANNOT EXCEED MAXIMUM GRID"
        )
        self.pending_changed.emit(count, self._draft_valid)

    def _show_error(self, category: str, error: str | None = None) -> None:
        label: QLabel = getattr(self, f"{category}_error")
        label.setText(error or "")
        label.setVisible(bool(error))

    def apply_draft(self) -> bool:
        return self._apply(self._current_category)

    def _apply(self, category: str) -> bool:
        if self.model_jobs.pending:
            self._show_error("ai", "WAIT FOR MODEL VALIDATION BEFORE APPLYING")
            return False
        if not self.has_pending_changes:
            return True
        try:
            draft = self._draft_settings()
            updated = self.service.apply(draft)
        except (OSError, TypeError, ValueError) as exc:
            message = str(exc) or "SETTINGS COULD NOT BE SAVED"
            self._show_error(category, message)
            self._refresh_pending()
            self.feedback_requested.emit("error", "SETTINGS COULD NOT BE SAVED")
            return False
        self._show_error(category)
        self._committed = updated
        self._refresh_pending()
        self.category_applied.emit(category, updated)
        self.feedback_requested.emit("ok", "SETTINGS SAVED")
        return True

    def _cancel(self, _category: str) -> None:
        if not self.has_pending_changes:
            return
        self._load_all(self._committed)
        self.theme_cancelled.emit(self._committed.appearance.theme)
        self.feedback_requested.emit("info", "CHANGES DISCARDED")

    def discard_draft(self) -> None:
        self._cancel(self._current_category)

    def _restore_draft(self, category: str) -> None:
        defaults = getattr(AppSettings(), category)
        self._load_category(category, defaults)
        if category == "appearance":
            self.theme_preview_requested.emit(defaults.theme)
        label = dict(self.CATEGORIES)[category]
        self.feedback_requested.emit("info", f"{label} DEFAULTS RESTORED — APPLY TO SAVE")

    def _preview_theme(self, _index: int) -> None:
        if self._loading:
            return
        key = self.appearance_theme.currentData()
        if isinstance(key, str) and key in THEMES:
            self.theme_preview_requested.emit(key)

    def ask_pending_exit(self) -> str | None:
        dialog = SettingsDecisionDialog(
            "UNSAVED SETTINGS",
            "Settings has unsaved changes. Apply them before leaving, discard the draft, or remain here.",
            (("APPLY AND LEAVE", "apply"), ("DISCARD AND LEAVE", "discard"), ("REMAIN IN SETTINGS", "remain")),
            self,
        )
        dialog.exec()
        return dialog.choice

    def confirm_leave(self) -> bool:
        if not self.has_pending_changes:
            return True
        decision = self.ask_pending_exit()
        if decision == "apply":
            return self.apply_draft()
        if decision == "discard":
            self.discard_draft()
            return True
        return False

    def ask_reset_all(self) -> bool:
        dialog = SettingsDecisionDialog(
            "RESTORE ALL SETTINGS",
            "Restore all saved preferences to their defaults? Projects, Gallery images, model files, editor history, and unknown future settings will not be deleted.",
            (("RESTORE SETTINGS", "reset"), ("CANCEL", "cancel")),
            self,
        )
        dialog.exec()
        return dialog.choice == "reset"

    def _reset_all(self) -> None:
        if not self.ask_reset_all():
            return
        try:
            updated = self.service.reset_all()
        except OSError as exc:
            self.reset_error.setText(str(exc))
            self.reset_error.show()
            self.feedback_requested.emit("error", "SETTINGS COULD NOT BE SAVED")
            return
        self.reset_error.hide()
        self.reload(updated)
        self.all_reset.emit(updated)
        self.feedback_requested.emit("ok", "ALL SETTINGS RESTORED")


__all__ = ["SettingsDecisionDialog", "SettingsView", "SquareDimensionSpinBox"]
