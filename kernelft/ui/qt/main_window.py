"""KernelFT main window: composition root of the Qt shell.

MainWindow wires services, worker coordinators and pages together. Behaviour lives in
``kernelft.ui.qt.shell``, one module per responsibility:

========================  ==================================================
``shell.navigation``      page switching and navigation buttons
``shell.documents``       open/load an image and fan it out to every page
``shell.editor``          filter/tone/kernel drafts, previews, commits, history
``shell.zone``            zone selection gestures, overlay and grid policy
``shell.neural``          Neural Edge and Neural Reconstruction pages
``shell.export``          export to disk and save to gallery
``shell.settings``        applying preferences and themes at runtime
``shell.shortcuts``       window-wide keyboard commands and footer hints
``shell.layout``          widget construction and focus order
``shell.status``          footer text (pure functions) and its writer
========================  ==================================================

The underscore methods kept below are stable entry points used by tests, tools and
the shell parts themselves; each one delegates to the part that owns the behaviour.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QAbstractSpinBox, QApplication, QComboBox, QLabel, QLineEdit, QMainWindow,
    QPlainTextEdit, QTextEdit, QVBoxLayout, QWidget,
)

from kernelft.application.document import ImageDocument
from kernelft.application.settings_service import MemorySettingsRepository, SettingsService
from kernelft.domain.protocols import ImageArray
from kernelft.infrastructure.neural_edge import NeuralEdgeModelManager, OnnxNeuralEdgeRuntime
from kernelft.ui.themes import ThemeManager

from .controllers import (
    QtDocumentController, QtEditCoordinator, QtGallerySaveCoordinator,
    QtImageLoadCoordinator, QtNeuralEdgeCoordinator, QtReconstructionCoordinator,
)
from .controllers.export_coordinator import QtExportCoordinator
from .shell import (
    DocumentLifecycle, EditorWorkflow, ExportFlow, NeuralEdgePresenter, PageNavigator,
    ReconstructionPresenter, SettingsBridge, ShellShortcuts, StatusReporter, ZoneInteraction,
)
from .shell.documents import IMAGE_FILTER
from .shell.layout import build_workbench, configure_focus_order, empty_state
from .views import EditorInspectorPane
from .visual_system import AsciiHeaderBar, AsciiStatusBar


class MainWindow(QMainWindow):
    """Qt shell over the shared KernelFT core and workflows."""

    IMAGE_FILTER = IMAGE_FILTER

    def __init__(
        self,
        document_controller: QtDocumentController | None = None,
        gallery_service: object | None = None,
        theme_manager: ThemeManager | None = None,
        settings_service: SettingsService | None = None,
        neural_edge_runtime: OnnxNeuralEdgeRuntime | None = None,
        neural_edge_model_manager: NeuralEdgeModelManager | None = None,
    ) -> None:
        super().__init__()
        # Services ------------------------------------------------------------
        self.document_controller = document_controller
        self.gallery_service = gallery_service
        if settings_service is None:
            repository = (
                theme_manager.settings_repository if theme_manager is not None else MemorySettingsRepository()
            )
            settings_service = SettingsService(repository)
        self.settings_service = settings_service
        self.neural_edge_runtime = neural_edge_runtime
        self.neural_edge_model_manager = neural_edge_model_manager
        self.theme_manager = theme_manager or ThemeManager(settings_service.repository)
        self.settings = settings_service.current
        if document_controller is not None:
            document_controller.configure_zone_policy(
                self.settings.zones.custom_grid_maximum, self.settings.zones.custom_grid_default
            )
            document_controller.configure_filter_visibility(self.settings.filters)

        # Shell state shared by every part --------------------------------------
        self._current_page = "editor"
        self._displayed_image: ImageArray | None = None
        self.editor_inspector: EditorInspectorPane | None = None

        # Worker coordinators -------------------------------------------------
        self.export_coordinator = QtExportCoordinator(self)
        has_document = document_controller is not None
        self.load_coordinator = QtImageLoadCoordinator(document_controller, self) if has_document else None
        self.edit_coordinator = QtEditCoordinator(document_controller, self) if has_document else None
        self.neural_edge_coordinator = (
            QtNeuralEdgeCoordinator(document_controller, neural_edge_runtime, self)
            if has_document and neural_edge_runtime is not None else None
        )
        self.reconstruction_coordinator = (
            QtReconstructionCoordinator(
                document_controller, threads=self.settings.performance.ai_threads,
                token_limit=self.settings.ai.text_token_limit, parent=self,
            )
            if has_document else None
        )
        self.gallery_save_coordinator = (
            QtGallerySaveCoordinator(gallery_service, self) if gallery_service is not None else None
        )

        # Shell parts (no widget access until the layout below is built) ------
        self.navigator = PageNavigator(self)
        self.documents = DocumentLifecycle(self)
        self.editor = EditorWorkflow(self)
        self.zone = ZoneInteraction(self)
        self.neural_edge = NeuralEdgePresenter(self)
        self.reconstruction = ReconstructionPresenter(self)
        self.export = ExportFlow(self)
        self.settings_part = SettingsBridge(self)
        self.shortcuts = ShellShortcuts(self)

        # Layout --------------------------------------------------------------
        self.setObjectName("main-window")
        self.setWindowTitle("KERNEL STUDIO — IMAGE PROCESSING WORKSTATION")
        self.resize(1180, 680)
        self.setMinimumSize(900, 600)
        central = QWidget(self)
        central.setObjectName("application-shell")
        shell = QVBoxLayout(central)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        self.setCentralWidget(central)
        self.header_bar = AsciiHeaderBar()
        self.clock_label = self.header_bar.clock_label
        shell.addWidget(self.header_bar)
        shell.addWidget(build_workbench(self), 1)
        self.status_bar = AsciiStatusBar()
        self.status_label = self.status_bar.status_label
        self.status_context_label = self.status_bar.findChild(QLabel, "footer-context")
        if self.status_context_label is None:
            raise RuntimeError("AsciiStatusBar context label is missing")
        self.status = StatusReporter(self.status_label, self.status_context_label)
        shell.addWidget(self.status_bar)
        self.status_bar.undo_requested.connect(self._undo)
        self.status_bar.redo_requested.connect(self._redo)
        self.shortcuts.install()
        self._apply_theme(self.theme_manager.current.key)
        self.shortcuts.install_commands()
        configure_focus_order(self)

        # Signals -------------------------------------------------------------
        self.export.connect_coordinators()
        if self.load_coordinator is not None:
            self.documents.connect_coordinator(self.load_coordinator)
        if self.edit_coordinator is not None:
            self.editor.connect_coordinator(self.edit_coordinator)
        if self.neural_edge_coordinator is not None:
            self.neural_edge.connect_coordinator(self.neural_edge_coordinator)
        if self.reconstruction_coordinator is not None:
            self.reconstruction.connect_coordinator(self.reconstruction_coordinator)
        self.neural_edge.sync_runtime(self.settings)
        self.reconstruction.sync_settings(self.settings)
        if self.settings.general.startup_page != "editor":
            self._show_page(self.settings.general.startup_page)

    # Shell state ------------------------------------------------------------

    @property
    def _applied_theme_key(self) -> str:
        return self.settings_part.applied_theme_key

    @property
    def _zone_grid_visible(self) -> bool:
        return self.zone.grid_visible

    @_zone_grid_visible.setter
    def _zone_grid_visible(self, visible: bool) -> None:
        self.zone.grid_visible = bool(visible)

    @staticmethod
    def _empty_state(text: str, object_name: str) -> QLabel:
        return empty_state(text, object_name)

    @staticmethod
    def _typing_focus() -> bool:
        focus = QApplication.focusWidget()
        return isinstance(focus, (QLineEdit, QAbstractSpinBox, QComboBox, QTextEdit, QPlainTextEdit))

    # Stable entry points (delegators) ------------------------------------------

    def request_load(self, path: Path) -> bool:
        return self.documents.request_load(path)

    def load_path(self, path: Path) -> bool:
        return self.documents.load_path(path)

    def _present_document(self, path: Path, document: ImageDocument) -> None:
        self.documents.present_document(path, document)

    def _request_page(self, page: str) -> None:
        self.navigator.request_page(page)

    def _show_page(self, page: str) -> None:
        self.navigator.show_page(page)

    def _open_gallery_item(self, item: object) -> None:
        self.navigator.open_gallery_destination(item, "editor")

    def _open_gallery_item_neural(self, item: object) -> None:
        self.navigator.open_gallery_destination(item, "neural_edge")

    def _open_gallery_item_reconstruction(self, item: object) -> None:
        self.navigator.open_gallery_destination(item, "reconstruction")

    def _mode_changed(self, mode: str) -> None:
        self.editor.mode_changed(mode)

    def _apply_kernel(self, save: bool = False) -> None:
        self.editor.apply_kernel(save)

    def _apply_zone(self, save: bool = False) -> None:
        self.editor.apply_zone(save)

    def _undo(self) -> None:
        self.editor.request_history("undo")

    def _redo(self) -> None:
        self.editor.request_history("redo")

    def _sync_history_actions(self) -> None:
        self.editor.sync_history_actions()

    def _update_zone_overlay(self) -> None:
        self.zone.update_overlay()

    def _zone_pointer_event(self, action: str, point: object) -> None:
        self.zone.pointer_event(action, point)

    def _open_save_dialog(self, image: ImageArray) -> None:
        self.export.open_save_dialog(image)

    def _neural_apply_requested(self, parameters: object) -> None:
        self.neural_edge.apply_requested(parameters)

    def _preview_theme(self, key: str) -> None:
        self.settings_part.preview_theme(key)

    def _apply_theme(self, key: str) -> None:
        self.settings_part.apply_theme(key)

    def _select_recent_theme(self, key: str) -> None:
        self.settings_part.select_recent_theme(key)

    # Lifecycle ----------------------------------------------------------------

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        self.export_coordinator.close()
        for coordinator in (
            self.neural_edge_coordinator, self.reconstruction_coordinator, self.edit_coordinator,
            self.load_coordinator, self.gallery_save_coordinator,
        ):
            if coordinator is not None:
                coordinator.close()
        if hasattr(self, "settings_view"):
            self.settings_view.model_jobs.close()
        if hasattr(self, "gallery_view"):
            self.gallery_view.close()
        super().closeEvent(event)
