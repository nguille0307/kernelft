"""Filter visibility is a persisted UI policy, not a processing format change."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PySide6.QtCore import Qt

from kernelft.application.settings_service import SettingsService
from kernelft.domain.filter_catalog import grouped_names
from kernelft.domain.filters import FILTER_SPECS
from kernelft.domain.kernels import KERNEL_PRESETS
from kernelft.domain.models import FilterSettings
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.infrastructure.settings import JsonSettingsRepository
from kernelft.ui.qt.app import create_application
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow


def _window(path):
    application = create_application(["filter-settings-test"])
    repository = JsonSettingsRepository(path)
    service = SettingsService(repository)
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller, settings_service=service)
    window.show()
    window._show_page("settings")
    window.settings_view.set_category("filters")
    application.processEvents()
    return application, controller, window


def test_filter_catalog_groups_cover_every_built_in_filter_and_preset():
    assert set(grouped_names("editor")) == {spec.name for spec in FILTER_SPECS}
    assert set(grouped_names("kernel")) == set(KERNEL_PRESETS)
    assert grouped_names("editor").index("Blur") + 1 == grouped_names("editor").index("Median Blur")
    assert grouped_names("editor").index("Identity") < grouped_names("editor").index("Gabor")


def test_filter_choices_are_independent_and_persist_after_reopening(tmp_path):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    view = window.settings_view
    view._filter_checks["editor"]["Blur"].click()
    view._filter_group_checks["zone"]["SMOOTHING"].click()
    view._filter_checks["kernel"]["Sharpen"].click()

    assert view._apply("filters")
    assert "Blur" not in [spec.name for spec in controller.enabled_filter_specs("editor")]
    assert "Blur" not in [spec.name for spec in controller.enabled_filter_specs("zone")]
    assert "Sharpen" not in controller.enabled_kernel_presets
    assert "Sharpen" in [spec.name for spec in controller.enabled_filter_specs("editor")]
    window.close()

    application, reopened_controller, reopened = _window(path)
    reopened_view = reopened.settings_view
    assert not reopened_view._filter_checks["editor"]["Blur"].isChecked()
    assert not reopened_view._filter_checks["zone"]["Median Blur"].isChecked()
    assert not reopened_view._filter_checks["kernel"]["Sharpen"].isChecked()
    assert reopened.editor_inspector.filter_controls.selector.findData("Blur") == -1
    assert reopened.editor_inspector.zone_editor.filter_controls.selector.findData("Median Blur") == -1
    assert reopened.editor_inspector.kernel_editor.preset_selector.findData("Sharpen") == -1
    assert reopened_controller.selected_filter_for("editor") in {
        spec.name for spec in reopened_controller.enabled_filter_specs("editor")
    }
    reopened.close()
    application.processEvents()


def test_change_all_can_hide_every_filter_without_disabling_custom_kernel(tmp_path):
    application, controller, window = _window(tmp_path / "settings.json")
    view = window.settings_view
    view.filter_apply_all.setChecked(True)
    view._filter_all_checks["editor"].click()
    assert view._apply("filters")

    assert not controller.enabled_filter_specs("editor")
    assert not controller.enabled_filter_specs("zone")
    assert not controller.enabled_kernel_presets
    assert not window.editor_inspector.apply_filter_button.isEnabled()
    assert not window.editor_inspector.zone_editor.apply_button.isEnabled()
    assert not window.editor_inspector.kernel_editor.preset_selector.isEnabled()
    assert window.editor_inspector.kernel_editor.matrix.isEnabled()

    view._restore_draft("filters")
    assert view._apply("filters")
    assert len(controller.enabled_filter_specs("editor")) == len(FILTER_SPECS)
    assert len(controller.enabled_kernel_presets) == len(KERNEL_PRESETS)
    window.close()
    application.processEvents()


def test_empty_filter_states_are_centered_and_restore_when_enabled(tmp_path):
    application, _controller, window = _window(tmp_path / "settings.json")
    window.resize(900, 600)
    view = window.settings_view
    view.filter_apply_all.setChecked(True)
    view._filter_all_checks["editor"].click()
    assert view._apply("filters")
    window._show_page("editor")
    inspector = window.editor_inspector
    inspector.set_document_available(True)

    for mode, controls in (
        ("editor", inspector.filter_controls),
        ("zone", inspector.zone_editor.filter_controls),
    ):
        inspector.set_mode(mode)
        application.processEvents()
        label = controls.empty_label
        assert label is not None and label.isVisible()
        assert label.alignment() & Qt.AlignmentFlag.AlignHCenter
        assert label.alignment() & Qt.AlignmentFlag.AlignVCenter
        assert not controls.selector_row.isVisible()
        assert controls.parameter_box.height() >= 116, (
            mode, controls.parameter_box.minimumHeight(), controls.height(),
            controls.sizeHint().height(), controls.parameter_box.sizeHint().height(),
        )
        assert label.geometry().right() <= controls.parameter_box.contentsRect().right()

    inspector.set_mode("kernel")
    application.processEvents()
    kernel = inspector.kernel_editor
    assert kernel.preset_empty.isVisible()
    assert kernel.preset_empty.alignment() & Qt.AlignmentFlag.AlignCenter
    assert not kernel.preset_row.isVisible()
    assert kernel.preset_empty.height() >= 100
    assert kernel.preset_empty.geometry().right() <= kernel.preset_empty.parentWidget().contentsRect().right()
    assert kernel.matrix.isEnabled()

    window._show_page("settings")
    view._restore_draft("filters")
    assert view._apply("filters")
    window._show_page("editor")
    inspector.set_mode("editor")
    application.processEvents()
    assert inspector.filter_controls.selector_row.isVisible()
    assert inspector.filter_controls.empty_label is None
    inspector.set_mode("kernel")
    application.processEvents()
    assert kernel.preset_row.isVisible()
    assert not kernel.preset_empty.isVisible()
    window.close()
    application.processEvents()


def test_parameter_visibility_is_independent_persistent_and_keeps_values(tmp_path):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    window.resize(900, 600)
    controller.set_filter_parameter("radius", 7)
    view = window.settings_view
    view._filter_parameter_checks["editor"].click()
    view._filter_parameter_checks["kernel"].click()
    assert "requires visible parameters" in view._filter_checks["editor"]["Gabor"].toolTip()
    assert view._apply("filters")

    assert not controller.parameters_visible("editor")
    assert controller.parameters_visible("zone")
    assert not controller.parameters_visible("kernel")
    assert "Gabor" not in {spec.name for spec in controller.enabled_filter_specs("editor")}
    assert "Gabor" in {spec.name for spec in controller.enabled_filter_specs("zone")}
    assert dict(controller.filter_operation().parameters)["radius"] == 7
    window._show_page("editor")
    inspector = window.editor_inspector
    application.processEvents()
    assert not inspector.filter_controls.parameter_box.isVisible()
    assert inspector.filter_controls.compact_label.isVisible()
    assert inspector.filter_controls.compact_label.geometry().right() <= inspector.filter_controls.contentsRect().right()
    inspector.set_document_available(True)
    inspector.set_mode("zone")
    application.processEvents()
    assert inspector.zone_editor.filter_controls.parameter_box.isVisible()
    inspector.set_mode("kernel")
    application.processEvents()
    assert not inspector.kernel_editor.parameters_widget.isVisible()
    assert inspector.kernel_editor.parameters_hidden_label.geometry().right() <= inspector.kernel_editor.contentsRect().right()
    assert inspector.kernel_editor.matrix.isVisible()
    window.close()

    _application, reopened_controller, reopened = _window(path)
    assert not reopened.settings_view._filter_parameter_checks["editor"].isChecked()
    assert reopened.settings_view._filter_parameter_checks["zone"].isChecked()
    assert not reopened.settings_view._filter_parameter_checks["kernel"].isChecked()
    assert "Gabor" not in {spec.name for spec in reopened_controller.enabled_filter_specs("editor")}
    reopened.close()
    application.processEvents()


def test_parameter_cancel_and_disabled_filters_remain_independent(tmp_path):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    view = window.settings_view
    view._filter_checks["editor"]["Blur"].click()
    view._filter_parameter_checks["editor"].click()
    assert view._apply("filters")
    assert "Blur" not in {spec.name for spec in controller.enabled_filter_specs("editor")}
    assert "Gabor" not in {spec.name for spec in controller.enabled_filter_specs("editor")}

    view._filter_parameter_checks["editor"].click()
    view._filter_checks["editor"]["Blur"].click()
    view._cancel("filters")
    assert not view._filter_parameter_checks["editor"].isChecked()
    assert not view._filter_checks["editor"]["Blur"].isChecked()
    assert "Blur" not in {spec.name for spec in controller.enabled_filter_specs("editor")}

    view._filter_parameter_checks["editor"].click()
    assert view._apply("filters")
    assert "Gabor" in {spec.name for spec in controller.enabled_filter_specs("editor")}
    assert "Blur" not in {spec.name for spec in controller.enabled_filter_specs("editor")}
    window.close()
    application.processEvents()
    _application, reopened_controller, reopened = _window(path)
    assert reopened.settings_view._filter_parameter_checks["editor"].isChecked()
    assert not reopened.settings_view._filter_checks["editor"]["Blur"].isChecked()
    assert "Blur" not in {spec.name for spec in reopened_controller.enabled_filter_specs("editor")}
    reopened.close()
    application.processEvents()


def test_hiding_parameters_and_all_filters_keeps_three_modes_usable(tmp_path):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    window.resize(900, 600)
    view = window.settings_view
    view.filter_apply_all.setChecked(True)
    view._filter_parameter_checks["editor"].click()
    assert all(not check.isChecked() for check in view._filter_parameter_checks.values())
    view._filter_all_checks["editor"].click()
    assert view._apply("filters")

    scroll = view._pages["filters"]
    application.processEvents()
    assert scroll.widget().width() <= scroll.viewport().width()
    window._show_page("editor")
    inspector = window.editor_inspector
    inspector.set_document_available(True)
    for mode, controls in (
        ("editor", inspector.filter_controls),
        ("zone", inspector.zone_editor.filter_controls),
    ):
        inspector.set_mode(mode)
        application.processEvents()
        assert controls.empty_label is not None and controls.empty_label.isVisible()
        assert not controls.compact_label.isVisible()
        assert not controls.selector_row.isVisible()
        assert not controller.enabled_filter_specs(mode)
    inspector.set_mode("kernel")
    application.processEvents()
    assert inspector.kernel_editor.preset_empty.isVisible()
    assert inspector.kernel_editor.parameters_hidden_label.isVisible()
    assert inspector.kernel_editor.matrix.isEnabled()
    window.close()
    application.processEvents()
    _application, reopened_controller, reopened = _window(path)
    assert all(not check.isChecked() for check in reopened.settings_view._filter_parameter_checks.values())
    assert all(not reopened_controller.enabled_filter_specs(mode) for mode in ("editor", "zone"))
    assert not reopened_controller.enabled_kernel_presets
    reopened.close()
    application.processEvents()


def test_selected_gabor_falls_back_safely_when_parameters_are_hidden(tmp_path):
    application, controller, window = _window(tmp_path / "settings.json")
    controller.set_filter("Gabor")
    assert controller.selected_filter_for("editor") == "Gabor"
    view = window.settings_view
    view._filter_parameter_checks["editor"].click()
    assert view._apply("filters")
    assert controller.selected_filter_for("editor") != "Gabor"
    assert controller.filter_operation().name != "Gabor"
    assert view._filter_checks["editor"]["Gabor"].isChecked()
    window.close()
    application.processEvents()


def test_filter_cancel_keeps_saved_visibility(tmp_path):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    view = window.settings_view
    view._filter_checks["editor"]["Gabor"].click()
    view._cancel("filters")
    assert view._filter_checks["editor"]["Gabor"].isChecked()
    assert "Gabor" in [spec.name for spec in controller.enabled_filter_specs("editor")]
    assert not path.exists()
    window.close()
    application.processEvents()


def test_change_all_propagates_matching_names_and_groups(tmp_path):
    application, _controller, window = _window(tmp_path / "settings.json")
    view = window.settings_view
    view.filter_apply_all.setChecked(True)
    view._filter_checks["editor"]["Sharpen"].click()
    assert all(not view._filter_checks[mode]["Sharpen"].isChecked() for mode in ("editor", "zone", "kernel"))

    view._filter_group_checks["zone"]["EDGES"].click()
    assert not view._filter_checks["editor"]["Edge Detection"].isChecked()
    assert not view._filter_checks["kernel"]["Scharr Horizontal"].isChecked()
    assert "0/5 active" in view._filter_group_checks["kernel"]["EDGES"].text()
    window.close()
    application.processEvents()


def test_failed_filter_save_keeps_draft_and_runtime_unchanged(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    application, controller, window = _window(path)
    view = window.settings_view
    view._filter_checks["editor"]["Blur"].click()
    view._filter_parameter_checks["editor"].click()

    def fail_save(_settings):
        raise OSError("storage unavailable")

    monkeypatch.setattr(view.service.repository, "save", fail_save)
    assert not view._apply("filters")
    assert view.has_pending_changes
    assert not view._filter_checks["editor"]["Blur"].isChecked()
    assert not view._filter_parameter_checks["editor"].isChecked()
    assert "Blur" in [spec.name for spec in controller.enabled_filter_specs("editor")]
    assert controller.parameters_visible("editor")
    assert not path.exists()
    window.close()
    application.processEvents()


def test_selections_are_independent_and_hiding_filters_keeps_committed_history():
    controller = QtDocumentController(OpenCVImageProcessor())
    source = np.random.default_rng(14).integers(0, 256, (16, 16, 3), dtype=np.uint8)
    document = controller.accept_loaded(Path("history.png"), source)
    document.commit(controller.filter_operation())
    committed = document.current.copy()

    controller.set_filter("Sharpen")
    controller.set_active_mode("zone")
    assert controller.selected_filter == "Blur"
    controller.set_filter("Gabor")
    controller.set_active_mode("editor")
    assert controller.selected_filter == "Sharpen"

    controller.configure_filter_visibility(FilterSettings(disabled_editor=grouped_names("editor")))
    assert controller.selected_filter == ""
    assert controller.pending_preview_operation() is None
    document.undo()
    np.testing.assert_array_equal(document.current, source)
    document.redo()
    np.testing.assert_array_equal(document.current, committed)
