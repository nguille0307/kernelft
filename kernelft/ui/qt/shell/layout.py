"""Widget construction for the main window: navigation column, page stack, focus order.

These builders only create widgets, store them on the window and connect view
signals to the shell parts. They hold no behaviour of their own.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QSplitter, QStackedWidget, QVBoxLayout, QWidget

from kernelft import __version__
from kernelft.ui.qt.views import (
    DocsView, EditorInspectorPane, EditorPreviewPane, GalleryView, NeuralEdgeView,
    ReconstructionView, SettingsView,
)
from kernelft.ui.qt.visual_system import AsciiNavList, AsciiPanel
from kernelft.ui.qt.widgets import AsciiActionButton

if TYPE_CHECKING:
    from kernelft.ui.qt.main_window import MainWindow


def empty_state(text: str, object_name: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName(object_name)
    label.setProperty("role", "empty-state")
    label.setAlignment(Qt.AlignCenter)
    return label


def build_workbench(w: MainWindow) -> QWidget:
    workbench = QWidget()
    workbench.setObjectName("workbench")
    layout = QHBoxLayout(workbench)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(0)
    w.navigation_panel = build_navigation(w)
    layout.addWidget(w.navigation_panel)

    w.page_stack = QStackedWidget()
    w.page_stack.setObjectName("page-stack")
    w.page_stack.setProperty("role", "technical-stack")
    # Order must match shell.navigation.PAGES.
    w.page_stack.addWidget(_build_editor_area(w))
    _build_pages(w)
    layout.addWidget(w.page_stack, 1)
    for key, button in w.navigation_buttons.items():
        button.clicked.connect(lambda _checked=False, value=key: w._request_page(value))
    return workbench


def _build_editor_area(w: MainWindow) -> QWidget:
    editor_area = QWidget()
    editor_area.setObjectName("editor-area")
    editor_layout = QHBoxLayout(editor_area)
    editor_layout.setContentsMargins(5, 4, 5, 4)
    editor_layout.setSpacing(0)

    w.editor_splitter = QSplitter(Qt.Horizontal)
    w.editor_splitter.setObjectName("editor-splitter")
    w.editor_splitter.setChildrenCollapsible(False)
    w.editor_splitter.setHandleWidth(5)

    w.workspace_panel = AsciiPanel(
        "EDITOR PREVIEW", object_name="workspace-panel", body_name="editor-preview-container"
    )
    w.editor_container = w.workspace_panel.body
    w.editor_container.layout().setContentsMargins(4, 1, 4, 1)
    w.editor_preview = EditorPreviewPane()
    w.editor_preview.open_button.setEnabled(w.load_coordinator is not None)
    w.editor_preview.open_requested.connect(w.documents.choose_image)
    w.editor_preview.export_requested.connect(w.export.export_current)
    w.editor_preview.pointer_event.connect(w._zone_pointer_event)
    w.preview_view = w.editor_preview.image_view
    w.editor_container.layout().addWidget(w.editor_preview)

    controller = w.document_controller
    w.inspector_panel = AsciiPanel(
        "INSPECTOR",
        object_name="inspector-panel",
        body_name="inspector-editor-container" if controller is not None else "inspector-empty-container",
    )
    w.inspector_container = w.inspector_panel.body
    w.inspector_container.layout().setContentsMargins(4, 1, 4, 1)
    if controller is None:
        w.inspector_container.layout().addWidget(
            empty_state("[ NO ACTIVE CONTROLS ]", "inspector-empty-state")
        )
    else:
        w.editor_inspector = EditorInspectorPane(controller)
        w.editor_inspector.set_save_available(w.gallery_service is not None)
        w.editor_inspector.zone_editor.set_custom_grid_policy(
            w.settings.zones.custom_grid_maximum, controller.custom_grid_size
        )
        w.editor_inspector.zone_editor.set_grid_visible(w.settings.zones.grid_visible)
        w.editor.connect_inspector(w.editor_inspector)
        w.inspector_container.layout().addWidget(w.editor_inspector)
    # Reserve enough horizontal room for the inspector fields at the
    # minimum window size; its internal scroll then handles vertical density.
    w.inspector_panel.setMinimumWidth(330)
    w.inspector_panel.setMaximumWidth(370)
    w.editor_splitter.addWidget(w.workspace_panel)
    w.editor_splitter.addWidget(w.inspector_panel)
    w.editor_splitter.setStretchFactor(0, 1)
    w.editor_splitter.setStretchFactor(1, 0)
    w.editor_splitter.setSizes([810, 330])
    editor_layout.addWidget(w.editor_splitter)
    w.editor_area = editor_area
    return editor_area


def _build_pages(w: MainWindow) -> None:
    controller = w.document_controller
    processor = controller.processor if controller is not None else None
    w.gallery_view = GalleryView(w.gallery_service, processor)
    w.gallery_view.open_requested.connect(w._open_gallery_item)
    w.gallery_view.open_neural_requested.connect(w._open_gallery_item_neural)
    w.gallery_view.open_reconstruction_requested.connect(w._open_gallery_item_reconstruction)
    w.gallery_view.export_requested.connect(w.export.export_gallery_item)
    w.gallery_view.status_message.connect(w.navigator.gallery_status_message)
    w.page_stack.addWidget(w.gallery_view)

    w.docs_view = DocsView()
    w.docs_view.back_requested.connect(lambda: w._show_page("editor"))
    w.docs_view.topic_changed.connect(w.navigator.docs_topic_changed)
    w.page_stack.addWidget(w.docs_view)

    w.settings_view = SettingsView(w.settings_service, model_manager=w.neural_edge_model_manager)
    w.settings_part.connect(w.settings_view)
    w.page_stack.addWidget(w.settings_view)

    managed_gallery_dir = getattr(w.gallery_service, "gallery_dir", None)
    w.neural_edge_view = NeuralEdgeView(managed_gallery_dir=managed_gallery_dir)
    w.neural_edge.connect(w.neural_edge_view)
    w.page_stack.addWidget(w.neural_edge_view)

    w.reconstruction_view = ReconstructionView(managed_gallery_dir=managed_gallery_dir)
    w.reconstruction.connect(w.reconstruction_view)
    w.page_stack.addWidget(w.reconstruction_view)


def _fixed_panel(title: str, object_name: str, body_name: str) -> AsciiPanel:
    panel = AsciiPanel(title, object_name=object_name, body_name=body_name)
    panel.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
    return panel


def build_navigation(w: MainWindow) -> QWidget:
    navigation = QWidget()
    navigation.setObjectName("navigation")
    navigation.setMinimumWidth(206)
    navigation.setMaximumWidth(218)
    navigation.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
    layout = QVBoxLayout(navigation)
    layout.setContentsMargins(6, 4, 6, 4)
    layout.setSpacing(3)

    brand_panel = _fixed_panel("SYSTEM", "brand-panel", "brand-panel-body")
    brand_panel.body_layout.setContentsMargins(4, 0, 4, 0)
    brand = QLabel("KERNEL STUDIO")
    brand.setObjectName("brand")
    brand.setAlignment(Qt.AlignCenter)
    brand_panel.body_layout.addWidget(brand)
    layout.addWidget(brand_panel)

    nav_list = AsciiNavList(
        (("editor", "EDITOR"), ("gallery", "GALLERY"), ("docs", "DOCS"), ("settings", "SETTINGS")),
        active_key="editor",
    )
    w.navigation_buttons = nav_list.buttons
    layout.addWidget(nav_list)

    neural_panel = _fixed_panel("NEURAL EDGE", "neural-edge-navigation-panel", "neural-edge-navigation-body")
    w.neural_edge_navigation_button = AsciiActionButton(
        "  OPEN RGB EDGES", object_name="neural-edge-navigation-button"
    )
    w.neural_edge_navigation_button.clicked.connect(lambda: w._request_page("neural_edge"))
    neural_panel.body_layout.addWidget(w.neural_edge_navigation_button)
    layout.addWidget(neural_panel)

    reconstruction_panel = _fixed_panel(
        "NEURAL RECONSTRUCTION", "reconstruction-navigation-panel", "reconstruction-navigation-body"
    )
    w.reconstruction_navigation_button = AsciiActionButton(
        "  OPEN RECONSTRUCTION", object_name="reconstruction-navigation-button"
    )
    w.reconstruction_navigation_button.clicked.connect(lambda: w._request_page("reconstruction"))
    reconstruction_panel.body_layout.addWidget(w.reconstruction_navigation_button)
    layout.addWidget(reconstruction_panel)

    release_panel = _fixed_panel(f"KERNELFT {__version__}", "release-navigation-panel", "release-navigation-body")
    w.changelog_button = AsciiActionButton("CHANGELOG", object_name="changelog-button")
    w.changelog_button.clicked.connect(w.navigator.open_updates)
    release_panel.body_layout.addWidget(w.changelog_button)
    layout.addWidget(release_panel)

    recent_panel = _fixed_panel("RECENT THEMES", "recent-themes-panel", "recent-themes-body")
    w.recent_theme_buttons = []
    for index in range(3):
        button = AsciiActionButton("", object_name=f"recent-theme-{index}")
        button.clicked.connect(lambda _checked=False, b=button: w._select_recent_theme(b.property("theme-key")))
        recent_panel.body_layout.addWidget(button)
        w.recent_theme_buttons.append(button)
    layout.addWidget(recent_panel)
    w.settings_part.refresh_recent_themes()
    layout.addStretch(1)
    return navigation


def configure_focus_order(w: MainWindow) -> None:
    """Keep Tab/Shift+Tab traversal deliberate across each native page."""
    chain: list[QWidget] = [
        *w.navigation_buttons.values(), w.neural_edge_navigation_button, w.reconstruction_navigation_button,
        w.changelog_button, *w.recent_theme_buttons,
    ]
    if w.editor_inspector is not None:
        chain.extend((
            w.editor_inspector.mode_selector,
            w.editor_inspector.zone_editor.kernel_button,
            w.editor_inspector.kernel_editor.zone_button,
        ))
    chain.extend((w.editor_preview.open_button, w.editor_preview.export_button))
    gallery = w.gallery_view
    chain.extend((
        gallery.search_edit, gallery.sort_selector, gallery.refresh_button, gallery.trash_toggle,
        gallery.format_selector, gallery.date_from, gallery.date_to, gallery.table,
        gallery.name_edit, gallery.date_edit, gallery.item_format, gallery.open_button,
        gallery.open_neural_button, gallery.open_reconstruction_button, gallery.trash_button,
        gallery.export_button, gallery.delete_button, gallery.select_page_button,
        gallery.clear_checks_button, gallery.batch_trash_button, gallery.batch_delete_button,
        gallery.prev_button, gallery.next_button,
    ))
    chain.extend(w.docs_view._topic_buttons.values())
    chain.extend((w.docs_view.back_button, w.docs_view.content_scroll))
    chain.extend(w.settings_view._category_buttons.values())
    for first, second in zip(chain, chain[1:]):
        QWidget.setTabOrder(first, second)
