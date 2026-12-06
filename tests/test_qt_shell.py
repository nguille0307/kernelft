import inspect
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np

from PySide6.QtWidgets import (
    QComboBox, QFrame, QLabel, QListView, QPushButton, QSplitter, QWidget,
)

from kernelft.ui.qt.app import create_application, load_stylesheet
from kernelft.ui.qt.controllers import QtDocumentController
from kernelft.ui.qt.main_window import MainWindow
from kernelft.ui.qt.visual_system import (
    AsciiComboBox,
    AsciiHeaderBar,
    AsciiNavList,
    AsciiPanel,
    AsciiSelect,
    AsciiShortcutBlock,
    AsciiStatusBar,
)
from kernelft.ui.qt.views import SaveGalleryDialog
from kernelft.ui.qt.widgets import RasterImageView
from kernelft.ui.themes import THEMES
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


def test_visual_system_primitives_do_not_use_qframe_as_their_base():
    for component in (
        AsciiPanel,
        AsciiHeaderBar,
        AsciiNavList,
        AsciiSelect,
        AsciiShortcutBlock,
        AsciiStatusBar,
    ):
        assert issubclass(component, QWidget)
        assert not issubclass(component, QFrame)

    assert "QFrame" not in inspect.getsource(MainWindow)


def test_qt_shell_contains_approved_shell_and_phase_2_preview_surface():
    application = create_application(["kernelft-qt-test"])
    window = MainWindow()
    window.show()
    application.processEvents()

    assert window.centralWidget().layout() is not None
    assert isinstance(window.header_bar, AsciiHeaderBar)
    assert isinstance(window.status_bar, AsciiStatusBar)
    assert isinstance(window.navigation_panel, QWidget)
    assert not isinstance(window.navigation_panel, QFrame)
    assert window.navigation_panel.width() >= 206
    assert window.findChild(QWidget, "editor-preview-container") is not None
    assert window.findChild(RasterImageView, "raster-image-view") is not None
    assert window.findChild(QWidget, "inspector-empty-container") is not None
    assert window.editor_preview.open_button.isEnabled() is False

    panels = {
        name: window.findChild(AsciiPanel, name)
        for name in (
            "brand-panel",
            "navigation-menu",
            "workspace-panel",
            "inspector-panel",
            "footer",
        )
    }
    assert all(panel is not None for panel in panels.values())
    assert panels["brand-panel"].title == "SYSTEM"
    assert panels["navigation-menu"].title == "NAVIGATION"
    assert window.findChild(AsciiPanel, "theme-panel") is None
    assert window.findChild(AsciiPanel, "shortcut-panel") is None
    assert panels["workspace-panel"].title == "EDITOR PREVIEW"
    assert panels["inspector-panel"].title == "INSPECTOR"
    assert panels["footer"].title == "STATUS"

    splitter = window.findChild(QSplitter, "editor-splitter")
    assert splitter is not None
    assert splitter.count() == 2
    assert splitter.childrenCollapsible() is False

    buttons = []
    for key, label in (
        ("editor", "> EDITOR"),
        ("gallery", "  GALLERY"),
        ("docs", "  DOCS"),
        ("settings", "  SETTINGS"),
    ):
        button = window.findChild(QPushButton, f"nav-{key}")
        assert button is not None
        assert button.text() == label
        assert button.property("active") is (key == "editor")
        buttons.append(button)
    assert len({button.height() for button in buttons}) == 1
    assert len({button.width() for button in buttons}) == 1

    workspace = panels["workspace-panel"]
    inspector = panels["inspector-panel"]
    assert workspace.geometry().top() == inspector.geometry().top()
    assert workspace.geometry().bottom() == inspector.geometry().bottom()
    assert workspace.body.layout().contentsMargins().top() <= 2
    assert inspector.body.layout().contentsMargins().top() <= 2
    assert window.findChild(QLabel, "inspector-empty-state").text() == (
        "[ NO ACTIVE CONTROLS ]"
    )

    selector = window.findChild(QComboBox, "settings-theme")
    assert selector is not None
    assert selector.count() == len(THEMES)
    assert selector.currentData() == "blue_amber"
    assert selector.property("role") == "ascii-select"
    assert isinstance(selector.view(), QListView)
    assert selector.view().objectName() == "settings-theme-popup"
    assert selector.view().property("role") == "ascii-select-popup"
    assert selector.maxVisibleItems() == 6
    assert window.clock_label.text().startswith("[ ")
    assert window.status_bar.status_label.text() == "[ READY ]"
    window.close()


def test_theme_popup_and_inspector_tabs_keep_the_ascii_component_contract():
    application = create_application(["kernelft-qt-component-style-test"])
    window = MainWindow()
    window.show()
    application.processEvents()

    stylesheet = load_stylesheet("blue_amber")
    assert 'QComboBox[role="ascii-select"]' in stylesheet
    assert 'QAbstractItemView[role="ascii-select-popup"]' in stylesheet
    assert 'QPushButton[role="mode-tab"]' in stylesheet
    assert 'border-radius' not in stylesheet
    window.close()


def test_inspector_mode_selector_fits_without_horizontal_overflow():
    from pathlib import Path

    import numpy as np

    from kernelft.infrastructure.image_processor import OpenCVImageProcessor
    from kernelft.ui.qt.controllers import QtDocumentController

    application = create_application(["kernelft-qt-tabs-size-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    document = controller.accept_loaded(
        Path("tabs.png"), np.zeros((24, 32, 3), dtype=np.uint8)
    )
    window = MainWindow(controller)
    window._present_document(Path("tabs.png"), document)
    window.resize(900, 600)
    window.show()
    application.processEvents()

    selector = window.editor_inspector.mode_selector
    assert [selector.itemData(i) for i in range(selector.count())] == ["editor", "zone", "kernel"]
    assert selector.height() >= 36
    assert selector.geometry().right() < window.editor_inspector.width()
    selector.setCurrentIndex(1)
    assert window.editor_inspector.mode == "zone"
    selector.setCurrentIndex(2)
    assert window.editor_inspector.mode == "kernel"
    assert window.inspector_panel.width() <= 340
    window.close()


def test_qt_shell_remains_aligned_at_its_minimum_supported_size():
    application = create_application(["kernelft-qt-small-test"])
    window = MainWindow()
    window.resize(900, 600)
    window.show()
    application.processEvents()

    workspace = window.findChild(AsciiPanel, "workspace-panel")
    inspector = window.findChild(AsciiPanel, "inspector-panel")
    assert workspace.geometry().top() == inspector.geometry().top()
    assert workspace.geometry().bottom() == inspector.geometry().bottom()
    assert inspector.width() <= 340
    assert workspace.width() > inspector.width()
    assert window.findChild(QPushButton, "nav-editor").text().startswith(">")
    window.close()


def test_kernel_parameters_and_navigation_fit_the_inspector_at_minimum_size():
    application = create_application(["kernelft-qt-kernel-fit-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    document = controller.accept_loaded(
        Path("kernel-fit.png"), np.zeros((24, 32, 3), dtype=np.uint8)
    )
    window = MainWindow(controller)
    window._present_document(Path("kernel-fit.png"), document)
    window.resize(900, 600)
    window.show()
    window.editor_inspector.set_mode("kernel")
    application.processEvents()

    pane = window.editor_inspector.kernel_editor
    assert pane.width() <= window.editor_inspector.kernel_scroll.viewport().width()
    assert pane.parameter_controls["Brightness"].findChild(
        QLabel, "parameter-brightness-label"
    ).width() == 104
    assert pane.zone_button.width() == pane.width()
    assert pane.zone_button.height() == window.editor_inspector.zone_editor.kernel_button.height()
    window.close()


def test_qt_shell_qss_uses_semantic_palette_roles_without_decorative_styles():
    stylesheet = load_stylesheet("blue_amber")
    palette = THEMES["blue_amber"]
    assert palette.background in stylesheet
    assert palette.border in stylesheet
    assert palette.primary in stylesheet
    assert palette.accent in stylesheet
    assert stylesheet.count(palette.border) > stylesheet.count(palette.primary)
    assert "qproperty-structureColor" in stylesheet
    assert "qproperty-panelBackgroundColor" in stylesheet
    assert "border-radius" not in stylesheet
    assert "gradient" not in stylesheet.lower()
    assert "@" not in stylesheet


def test_every_combo_uses_the_theme_selector_visual_contract():
    application = create_application(["kernelft-all-ascii-combos-test"])
    controller = QtDocumentController(OpenCVImageProcessor())
    window = MainWindow(controller)
    window.show()
    application.processEvents()

    combos = window.findChildren(QComboBox)
    expected = {
        "settings-theme",
        "gallery-sort",
        "gallery-format",
        "gallery-item-format",
        "settings-startup-page",
        "settings-gallery-format",
        "settings-theme",
        "filter-selector",
        "kernel-preset-selector",
    }
    assert expected <= {combo.objectName() for combo in combos}
    assert all(isinstance(combo, AsciiComboBox) for combo in combos)
    for combo in combos:
        assert combo.property("role") == "ascii-select"
        assert isinstance(combo.view(), QListView)
        assert combo.view().objectName() == f"{combo.objectName()}-popup"
        assert combo.view().property("role") == "ascii-select-popup"

    dialog = SaveGalleryDialog(window)
    assert isinstance(dialog.format_selector, AsciiComboBox)
    assert dialog.format_selector.view().property("role") == "ascii-select-popup"
    dialog.close()
    window.close()


def test_monochrome_combo_popup_uses_a_legible_light_palette():
    application = create_application(["kernelft-monochrome-popup-test"])
    window = MainWindow()
    window.show()
    window._preview_theme("monochrome_light")
    selector = window.settings_view.appearance_theme
    selector.showPopup()
    application.processEvents()

    popup_style = selector.view().styleSheet().upper()
    palette = THEMES["monochrome_light"]
    assert palette.panel_alt.upper() in popup_style
    assert palette.text.upper() in popup_style
    assert "BACKGROUND: #E4E4E7" in popup_style
    assert "COLOR: #18181B" in popup_style
    assert application.applicationDisplayName() == ""
    selector.hidePopup()
    window.close()
