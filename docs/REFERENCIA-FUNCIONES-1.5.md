# Referencia de clases y funciones — KernelFT 1.5.0

Complementa [la arquitectura](ARQUITECTURA-1.5.md). Generado desde AST sin ejecutar el producto.

La firma identifica entradas; el docstring conserva la explicación del autor cuando existe.
Las notas de estado, retornos, excepciones y llamadas describen hechos sintácticos del código.
Una llamada listada puede pertenecer a una rama condicional; no se promete que siempre ocurra.
No se resuelve despacho dinámico. Los callbacks lambda pertenecen al bloque que los construye;
todos los callbacks con nombre y métodos privados sí se enumeran. Las funciones de tests
expresan escenarios/contratos, no servicios del ejecutable. Los enlaces son relativos al repositorio.
Cobertura: **163 archivos, 209 clases y 1536 funciones/métodos**.

## Índice por archivo

- [app.py](#archivo-app-py)
- [kernelft/__init__.py](#archivo-kernelft---init---py)
- [kernelft/application/__init__.py](#archivo-kernelft-application---init---py)
- [kernelft/application/document.py](#archivo-kernelft-application-document-py)
- [kernelft/application/gallery_service.py](#archivo-kernelft-application-gallery-service-py)
- [kernelft/application/image_export.py](#archivo-kernelft-application-image-export-py)
- [kernelft/application/preview_queue.py](#archivo-kernelft-application-preview-queue-py)
- [kernelft/application/reconstruction_gain_preview.py](#archivo-kernelft-application-reconstruction-gain-preview-py)
- [kernelft/application/reconstruction_instructions.py](#archivo-kernelft-application-reconstruction-instructions-py)
- [kernelft/application/reconstruction_pipeline.py](#archivo-kernelft-application-reconstruction-pipeline-py)
- [kernelft/application/reconstruction_plan_guard.py](#archivo-kernelft-application-reconstruction-plan-guard-py)
- [kernelft/application/reconstruction_preview.py](#archivo-kernelft-application-reconstruction-preview-py)
- [kernelft/application/reconstruction_request_policy.py](#archivo-kernelft-application-reconstruction-request-policy-py)
- [kernelft/application/settings_service.py](#archivo-kernelft-application-settings-service-py)
- [kernelft/domain/__init__.py](#archivo-kernelft-domain---init---py)
- [kernelft/domain/adjustments.py](#archivo-kernelft-domain-adjustments-py)
- [kernelft/domain/filter_catalog.py](#archivo-kernelft-domain-filter-catalog-py)
- [kernelft/domain/filters.py](#archivo-kernelft-domain-filters-py)
- [kernelft/domain/instructir.py](#archivo-kernelft-domain-instructir-py)
- [kernelft/domain/kernels.py](#archivo-kernelft-domain-kernels-py)
- [kernelft/domain/models.py](#archivo-kernelft-domain-models-py)
- [kernelft/domain/neural_edge.py](#archivo-kernelft-domain-neural-edge-py)
- [kernelft/domain/neural_reconstruction.py](#archivo-kernelft-domain-neural-reconstruction-py)
- [kernelft/domain/operations.py](#archivo-kernelft-domain-operations-py)
- [kernelft/domain/protocols.py](#archivo-kernelft-domain-protocols-py)
- [kernelft/domain/selections.py](#archivo-kernelft-domain-selections-py)
- [kernelft/infrastructure/__init__.py](#archivo-kernelft-infrastructure---init---py)
- [kernelft/infrastructure/bundled_model.py](#archivo-kernelft-infrastructure-bundled-model-py)
- [kernelft/infrastructure/files.py](#archivo-kernelft-infrastructure-files-py)
- [kernelft/infrastructure/gallery_repository.py](#archivo-kernelft-infrastructure-gallery-repository-py)
- [kernelft/infrastructure/image_processor.py](#archivo-kernelft-infrastructure-image-processor-py)
- [kernelft/infrastructure/inference_stop.py](#archivo-kernelft-infrastructure-inference-stop-py)
- [kernelft/infrastructure/instructir.py](#archivo-kernelft-infrastructure-instructir-py)
- [kernelft/infrastructure/instructir_wordpiece.py](#archivo-kernelft-infrastructure-instructir-wordpiece-py)
- [kernelft/infrastructure/neural_edge.py](#archivo-kernelft-infrastructure-neural-edge-py)
- [kernelft/infrastructure/paths.py](#archivo-kernelft-infrastructure-paths-py)
- [kernelft/infrastructure/preview_cache.py](#archivo-kernelft-infrastructure-preview-cache-py)
- [kernelft/infrastructure/reconstruction_planner.py](#archivo-kernelft-infrastructure-reconstruction-planner-py)
- [kernelft/infrastructure/release_diagnostics.py](#archivo-kernelft-infrastructure-release-diagnostics-py)
- [kernelft/infrastructure/resource_budget.py](#archivo-kernelft-infrastructure-resource-budget-py)
- [kernelft/infrastructure/settings.py](#archivo-kernelft-infrastructure-settings-py)
- [kernelft/ui/__init__.py](#archivo-kernelft-ui---init---py)
- [kernelft/ui/documentation.py](#archivo-kernelft-ui-documentation-py)
- [kernelft/ui/editor_logic.py](#archivo-kernelft-ui-editor-logic-py)
- [kernelft/ui/messages.py](#archivo-kernelft-ui-messages-py)
- [kernelft/ui/qt/__init__.py](#archivo-kernelft-ui-qt---init---py)
- [kernelft/ui/qt/__main__.py](#archivo-kernelft-ui-qt---main---py)
- [kernelft/ui/qt/app.py](#archivo-kernelft-ui-qt-app-py)
- [kernelft/ui/qt/ascii_frame.py](#archivo-kernelft-ui-qt-ascii-frame-py)
- [kernelft/ui/qt/controllers/__init__.py](#archivo-kernelft-ui-qt-controllers---init---py)
- [kernelft/ui/qt/controllers/document_controller.py](#archivo-kernelft-ui-qt-controllers-document-controller-py)
- [kernelft/ui/qt/controllers/edit_coordinator.py](#archivo-kernelft-ui-qt-controllers-edit-coordinator-py)
- [kernelft/ui/qt/controllers/export_coordinator.py](#archivo-kernelft-ui-qt-controllers-export-coordinator-py)
- [kernelft/ui/qt/controllers/gallery_coordinator.py](#archivo-kernelft-ui-qt-controllers-gallery-coordinator-py)
- [kernelft/ui/qt/controllers/gallery_save_coordinator.py](#archivo-kernelft-ui-qt-controllers-gallery-save-coordinator-py)
- [kernelft/ui/qt/controllers/load_coordinator.py](#archivo-kernelft-ui-qt-controllers-load-coordinator-py)
- [kernelft/ui/qt/controllers/model_install_coordinator.py](#archivo-kernelft-ui-qt-controllers-model-install-coordinator-py)
- [kernelft/ui/qt/controllers/neural_edge_coordinator.py](#archivo-kernelft-ui-qt-controllers-neural-edge-coordinator-py)
- [kernelft/ui/qt/controllers/reconstruction_coordinator.py](#archivo-kernelft-ui-qt-controllers-reconstruction-coordinator-py)
- [kernelft/ui/qt/main_window.py](#archivo-kernelft-ui-qt-main-window-py)
- [kernelft/ui/qt/shell/__init__.py](#archivo-kernelft-ui-qt-shell---init---py)
- [kernelft/ui/qt/shell/base.py](#archivo-kernelft-ui-qt-shell-base-py)
- [kernelft/ui/qt/shell/documents.py](#archivo-kernelft-ui-qt-shell-documents-py)
- [kernelft/ui/qt/shell/editor.py](#archivo-kernelft-ui-qt-shell-editor-py)
- [kernelft/ui/qt/shell/export.py](#archivo-kernelft-ui-qt-shell-export-py)
- [kernelft/ui/qt/shell/layout.py](#archivo-kernelft-ui-qt-shell-layout-py)
- [kernelft/ui/qt/shell/navigation.py](#archivo-kernelft-ui-qt-shell-navigation-py)
- [kernelft/ui/qt/shell/neural.py](#archivo-kernelft-ui-qt-shell-neural-py)
- [kernelft/ui/qt/shell/settings.py](#archivo-kernelft-ui-qt-shell-settings-py)
- [kernelft/ui/qt/shell/shortcuts.py](#archivo-kernelft-ui-qt-shell-shortcuts-py)
- [kernelft/ui/qt/shell/status.py](#archivo-kernelft-ui-qt-shell-status-py)
- [kernelft/ui/qt/shell/zone.py](#archivo-kernelft-ui-qt-shell-zone-py)
- [kernelft/ui/qt/views/__init__.py](#archivo-kernelft-ui-qt-views---init---py)
- [kernelft/ui/qt/views/docs_view.py](#archivo-kernelft-ui-qt-views-docs-view-py)
- [kernelft/ui/qt/views/editor_inspector.py](#archivo-kernelft-ui-qt-views-editor-inspector-py)
- [kernelft/ui/qt/views/editor_preview.py](#archivo-kernelft-ui-qt-views-editor-preview-py)
- [kernelft/ui/qt/views/gallery_view.py](#archivo-kernelft-ui-qt-views-gallery-view-py)
- [kernelft/ui/qt/views/kernel_editor.py](#archivo-kernelft-ui-qt-views-kernel-editor-py)
- [kernelft/ui/qt/views/neural_edge_view.py](#archivo-kernelft-ui-qt-views-neural-edge-view-py)
- [kernelft/ui/qt/views/reconstruction_view.py](#archivo-kernelft-ui-qt-views-reconstruction-view-py)
- [kernelft/ui/qt/views/save_dialog.py](#archivo-kernelft-ui-qt-views-save-dialog-py)
- [kernelft/ui/qt/views/settings_view.py](#archivo-kernelft-ui-qt-views-settings-view-py)
- [kernelft/ui/qt/views/updates_dialog.py](#archivo-kernelft-ui-qt-views-updates-dialog-py)
- [kernelft/ui/qt/views/zone_editor.py](#archivo-kernelft-ui-qt-views-zone-editor-py)
- [kernelft/ui/qt/visual_system.py](#archivo-kernelft-ui-qt-visual-system-py)
- [kernelft/ui/qt/widgets/__init__.py](#archivo-kernelft-ui-qt-widgets---init---py)
- [kernelft/ui/qt/widgets/ascii_controls.py](#archivo-kernelft-ui-qt-widgets-ascii-controls-py)
- [kernelft/ui/qt/widgets/ascii_parameter_controls.py](#archivo-kernelft-ui-qt-widgets-ascii-parameter-controls-py)
- [kernelft/ui/qt/widgets/raster_image_view.py](#archivo-kernelft-ui-qt-widgets-raster-image-view-py)
- [kernelft/ui/qt/widgets/wrapping_layout.py](#archivo-kernelft-ui-qt-widgets-wrapping-layout-py)
- [kernelft/ui/themes.py](#archivo-kernelft-ui-themes-py)
- [packaging/github_release.py](#archivo-packaging-github-release-py)
- [packaging/launcher.py](#archivo-packaging-launcher-py)
- [packaging/prepare.py](#archivo-packaging-prepare-py)
- [packaging/stage_release.py](#archivo-packaging-stage-release-py)
- [tests/conftest.py](#archivo-tests-conftest-py)
- [tests/fuzz/test_fuzz_inputs.py](#archivo-tests-fuzz-test-fuzz-inputs-py)
- [tests/test_doc_examples.py](#archivo-tests-test-doc-examples-py)
- [tests/test_document.py](#archivo-tests-test-document-py)
- [tests/test_filter_settings.py](#archivo-tests-test-filter-settings-py)
- [tests/test_gallery.py](#archivo-tests-test-gallery-py)
- [tests/test_image_processor.py](#archivo-tests-test-image-processor-py)
- [tests/test_infrastructure.py](#archivo-tests-test-infrastructure-py)
- [tests/test_installer_components.py](#archivo-tests-test-installer-components-py)
- [tests/test_instructir_15.py](#archivo-tests-test-instructir-15-py)
- [tests/test_neural_edge.py](#archivo-tests-test-neural-edge-py)
- [tests/test_neural_edge_bundled.py](#archivo-tests-test-neural-edge-bundled-py)
- [tests/test_neural_edge_refinement_study.py](#archivo-tests-test-neural-edge-refinement-study-py)
- [tests/test_preview_cache.py](#archivo-tests-test-preview-cache-py)
- [tests/test_preview_history.py](#archivo-tests-test-preview-history-py)
- [tests/test_preview_queue.py](#archivo-tests-test-preview-queue-py)
- [tests/test_processing_baseline.py](#archivo-tests-test-processing-baseline-py)
- [tests/test_product_workflows.py](#archivo-tests-test-product-workflows-py)
- [tests/test_qt_docs.py](#archivo-tests-test-qt-docs-py)
- [tests/test_qt_edit_coordinator.py](#archivo-tests-test-qt-edit-coordinator-py)
- [tests/test_qt_editor_controls.py](#archivo-tests-test-qt-editor-controls-py)
- [tests/test_qt_gallery.py](#archivo-tests-test-qt-gallery-py)
- [tests/test_qt_history_worker.py](#archivo-tests-test-qt-history-worker-py)
- [tests/test_qt_kernel_editor.py](#archivo-tests-test-qt-kernel-editor-py)
- [tests/test_qt_load_coordinator.py](#archivo-tests-test-qt-load-coordinator-py)
- [tests/test_qt_neural_background.py](#archivo-tests-test-qt-neural-background-py)
- [tests/test_qt_neural_layout.py](#archivo-tests-test-qt-neural-layout-py)
- [tests/test_qt_phase3_regressions.py](#archivo-tests-test-qt-phase3-regressions-py)
- [tests/test_qt_raster_image_view.py](#archivo-tests-test-qt-raster-image-view-py)
- [tests/test_qt_read_queues.py](#archivo-tests-test-qt-read-queues-py)
- [tests/test_qt_scharr_workflow.py](#archivo-tests-test-qt-scharr-workflow-py)
- [tests/test_qt_settings.py](#archivo-tests-test-qt-settings-py)
- [tests/test_qt_shell.py](#archivo-tests-test-qt-shell-py)
- [tests/test_qt_shortcuts.py](#archivo-tests-test-qt-shortcuts-py)
- [tests/test_qt_themes_shortcuts.py](#archivo-tests-test-qt-themes-shortcuts-py)
- [tests/test_qt_undo_redo.py](#archivo-tests-test-qt-undo-redo-py)
- [tests/test_qt_updates.py](#archivo-tests-test-qt-updates-py)
- [tests/test_qt_wrapping_layout.py](#archivo-tests-test-qt-wrapping-layout-py)
- [tests/test_qt_zone_selection.py](#archivo-tests-test-qt-zone-selection-py)
- [tests/test_reconstruction_candidate_guard.py](#archivo-tests-test-reconstruction-candidate-guard-py)
- [tests/test_reconstruction_gain_preview.py](#archivo-tests-test-reconstruction-gain-preview-py)
- [tests/test_reconstruction_gain_preview_qt.py](#archivo-tests-test-reconstruction-gain-preview-qt-py)
- [tests/test_reconstruction_instructions.py](#archivo-tests-test-reconstruction-instructions-py)
- [tests/test_reconstruction_phase0_planner.py](#archivo-tests-test-reconstruction-phase0-planner-py)
- [tests/test_reconstruction_preview.py](#archivo-tests-test-reconstruction-preview-py)
- [tests/test_reconstruction_qwen_pipeline.py](#archivo-tests-test-reconstruction-qwen-pipeline-py)
- [tests/test_reconstruction_request_policy.py](#archivo-tests-test-reconstruction-request-policy-py)
- [tests/test_release_15.py](#archivo-tests-test-release-15-py)
- [tests/test_release_updates.py](#archivo-tests-test-release-updates-py)
- [tests/test_scharr_regression.py](#archivo-tests-test-scharr-regression-py)
- [tests/test_security_hardening.py](#archivo-tests-test-security-hardening-py)
- [tests/test_shell_status.py](#archivo-tests-test-shell-status-py)
- [tests/test_ui_logic.py](#archivo-tests-test-ui-logic-py)
- [tests/test_zone_kernel.py](#archivo-tests-test-zone-kernel-py)
- [tools/export_pidi_edge_model.py](#archivo-tools-export-pidi-edge-model-py)
- [tools/generate_architecture_reference.py](#archivo-tools-generate-architecture-reference-py)
- [tools/generate_doc_examples.py](#archivo-tools-generate-doc-examples-py)
- [tools/neural_edge_refinement_study.py](#archivo-tools-neural-edge-refinement-study-py)
- [tools/neural_reconstruction_gain_preview.py](#archivo-tools-neural-reconstruction-gain-preview-py)
- [tools/reconstruction_candidate_guard.py](#archivo-tools-reconstruction-candidate-guard-py)
- [tools/reconstruction_phase0_eval_cases.py](#archivo-tools-reconstruction-phase0-eval-cases-py)
- [tools/reconstruction_phase0_execute.py](#archivo-tools-reconstruction-phase0-execute-py)
- [tools/reconstruction_phase0_planner.py](#archivo-tools-reconstruction-phase0-planner-py)
- [tools/reconstruction_qwen_qt_smoke.py](#archivo-tools-reconstruction-qwen-qt-smoke-py)
- [tools/reconstruction_qwen_smoke.py](#archivo-tools-reconstruction-qwen-smoke-py)
- [tools/scharr_candidate.py](#archivo-tools-scharr-candidate-py)
- [tools/scharr_reference.py](#archivo-tools-scharr-reference-py)
- [tools/stage_reconstruction_planner.py](#archivo-tools-stage-reconstruction-planner-py)

<a id="archivo-app-py"></a>

## `app.py`

[Archivo](../app.py) · import: `app`.

KernelFT Qt entry point.

Dependencias internas: `kernelft.ui.qt.app`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft---init---py"></a>

## `kernelft/__init__.py`

[Archivo](../kernelft/__init__.py) · import: `kernelft`.

KernelFT desktop image editor.

Datos/constantes del módulo: `__version__`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/shell/layout.py`, `kernelft/ui/qt/views/updates_dialog.py`, `packaging/github_release.py`, `tests/test_release_updates.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-application---init---py"></a>

## `kernelft/application/__init__.py`

[Archivo](../kernelft/application/__init__.py) · import: `kernelft.application`.

Application services.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-application-document-py"></a>

## `kernelft/application/document.py`

[Archivo](../kernelft/application/document.py) · import: `kernelft.application.document`.

Dependencias internas: `kernelft.domain.operations`, `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/controllers/edit_coordinator.py`, `kernelft/ui/qt/controllers/neural_edge_coordinator.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/documents.py`, `kernelft/ui/qt/shell/editor.py`, `kernelft/ui/qt/shell/neural.py`, `kernelft/ui/qt/shell/status.py`, `tests/test_document.py`, `tests/test_infrastructure.py`, `tests/test_neural_edge.py`, `tests/test_preview_history.py`, `tests/test_qt_history_worker.py`, `tests/test_scharr_regression.py`, `tests/test_shell_status.py`, `tests/test_zone_kernel.py`.

#### Clase `DocumentState`

Base(s): `object`. [Código](../kernelft/application/document.py#L15).

Campos/contrato: `cursor: int`, `operation_count: int`, `can_undo: bool`, `can_redo: bool`, `revision: int`.

#### Clase `HistoryRenderCancelled`

Base(s): `Exception`. [Código](../kernelft/application/document.py#L23).

A superseded history render stopped between operations.

#### Clase `HistoryRenderResult`

Base(s): `object`. [Código](../kernelft/application/document.py#L28).

Campos/contrato: `image: ImageArray`, `checkpoints: tuple[tuple[int, ImageArray], ...]`.

#### Clase `HistoryRenderPlan`

Base(s): `object`. [Código](../kernelft/application/document.py#L34).

Stable references captured on the owner thread, copied before processing. Document rasters are replaced, never modified in place by the application. Keeping references pins evicted checkpoints without copying pixels on the UI. Operations must treat the source as read-only, as in synchronous replay.

Campos/contrato: `revision: int`, `cursor: int`, `target: int`, `start: int`, `base: ImageArray`, `source: ImageArray`, `operations: tuple[EditOperation, ...]`, `checkpoint_interval: int`, `checkpoint_bytes: int`.

- **`HistoryRenderPlan.label(self) -> str`** ([código](../kernelft/application/document.py#L53)) · decoradores: `property`
  Devuelve `str`.

- **`HistoryRenderPlan.render(self, processor: ImageProcessor, cancel: Event) -> HistoryRenderResult`** ([código](../kernelft/application/document.py#L56))
  Puede lanzar explícitamente: `HistoryRenderCancelled`. Devuelve `HistoryRenderResult`. Colabora mediante: `HistoryRenderCancelled`, `HistoryRenderResult`, `LRUCache`, `cancel.is_set`, `checkpoints.items`, `enumerate`, `image.copy`, `np.shares_memory`, `operation.apply`, `self.base.copy`, `tuple`.

#### Clase `ImageDocument`

Base(s): `object`. [Código](../kernelft/application/document.py#L78).

Cumulative non-destructive edit history with bounded raster checkpoints.

- **`ImageDocument.__init__(self, source: ImageArray, processor: ImageProcessor, source_path: Path | None=None, checkpoint_interval: int=10, checkpoint_bytes: int=256 * 1024 * 1024) -> None`** ([código](../kernelft/application/document.py#L81))
  Actualiza estado: `self._checkpoints`, `self._current`, `self.checkpoint_interval`, `self.cursor`, `self.operations`, `self.preview`, `self.processor`, `self.revision`, `self.source`, `self.source_path`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `LRUCache`, `ValueError`, `max`, `self._store_checkpoint`, `self.source.copy`, `source.copy`.

- **`ImageDocument.current(self) -> ImageArray`** ([código](../kernelft/application/document.py#L102)) · decoradores: `property`
  Devuelve `ImageArray`.

- **`ImageDocument.state(self) -> DocumentState`** ([código](../kernelft/application/document.py#L106)) · decoradores: `property`
  Devuelve `DocumentState`. Colabora mediante: `DocumentState`, `len`.

- **`ImageDocument._store_checkpoint(self, cursor: int, image: ImageArray) -> None`** ([código](../kernelft/application/document.py#L112))
  Colabora mediante: `image.copy`.

- **`ImageDocument._render(self, cursor: int) -> ImageArray`** ([código](../kernelft/application/document.py#L118))
  Devuelve `ImageArray`. Colabora mediante: `apply`, `copy`, `max`, `range`, `self._store_checkpoint`, `self.source.copy`.

- **`ImageDocument.preview_operation(self, operation: EditOperation) -> ImageArray`** ([código](../kernelft/application/document.py#L128))
  Actualiza estado: `self.preview`. Devuelve `ImageArray`. Colabora mediante: `operation.apply`, `self._current.copy`.

- **`ImageDocument.clear_preview(self) -> None`** ([código](../kernelft/application/document.py#L132))
  Actualiza estado: `self.preview`.

- **`ImageDocument.prepare_history_render(self, target: int) -> HistoryRenderPlan`** ([código](../kernelft/application/document.py#L135))
  Capture one adjacent history move without advancing document state. Puede lanzar explícitamente: `ValueError`. Devuelve `HistoryRenderPlan`. Colabora mediante: `HistoryRenderPlan`, `ValueError`, `abs`, `len`, `max`, `self.source.view`, `tuple`.

- **`ImageDocument.accept_history_render(self, plan: HistoryRenderPlan, result: HistoryRenderResult) -> bool`** ([código](../kernelft/application/document.py#L154))
  Adopt worker-owned buffers on the owner thread only if still current. The caller transfers ownership and must not modify result buffers later. Failed/stale work never advances the history cursor or revision. Actualiza estado: `self._current`, `self.cursor`, `self.preview`, `self.revision`. Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`.

- **`ImageDocument.commit(self, operation: EditOperation) -> ImageArray`** ([código](../kernelft/application/document.py#L173))
  Devuelve `ImageArray`. Colabora mediante: `operation.apply`, `self._current.copy`, `self.commit_precomputed`.

- **`ImageDocument.commit_precomputed(self, operation: EditOperation, result: ImageArray, *, force_checkpoint: bool=False) -> ImageArray`** ([código](../kernelft/application/document.py#L177))
  Actualiza estado: `self._current`, `self.cursor`, `self.preview`, `self.revision`. Devuelve `ImageArray`. Colabora mediante: `len`, `list`, `result.copy`, `self._store_checkpoint`, `self.operations.append`.

- **`ImageDocument.undo(self) -> ImageArray`** ([código](../kernelft/application/document.py#L198))
  Actualiza estado: `self._current`, `self.cursor`, `self.preview`, `self.revision`. Devuelve `ImageArray`. Colabora mediante: `self._render`.

- **`ImageDocument.redo(self) -> ImageArray`** ([código](../kernelft/application/document.py#L207))
  Actualiza estado: `self._current`, `self.cursor`, `self.preview`, `self.revision`. Devuelve `ImageArray`. Colabora mediante: `apply`, `copy`, `len`, `self._current.copy`, `self._store_checkpoint`.

<a id="archivo-kernelft-application-gallery-service-py"></a>

## `kernelft/application/gallery_service.py`

[Archivo](../kernelft/application/gallery_service.py) · import: `kernelft.application.gallery_service`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.protocols`, `kernelft.infrastructure.files`.

Consumido directamente por: `kernelft/application/image_export.py`, `kernelft/ui/qt/app.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_gallery.py`, `tests/test_infrastructure.py`, `tests/test_product_workflows.py`, `tests/test_qt_gallery.py`, `tests/test_security_hardening.py`.

#### Clase `GalleryService`

Base(s): `object`. [Código](../kernelft/application/gallery_service.py#L19).

- **`GalleryService.__init__(self, repository: GalleryRepository, settings: SettingsRepository, gallery_dir: Path, legacy_dir: Path | None=None) -> None`** ([código](../kernelft/application/gallery_service.py#L20))
  Actualiza estado: `self.gallery_dir`, `self.legacy_dir`, `self.repository`, `self.settings_repository`. Colabora mediante: `self.gallery_dir.mkdir`.

- **`GalleryService._checksum(path: Path) -> str`** ([código](../kernelft/application/gallery_service.py#L31)) · decoradores: `staticmethod`
  Devuelve `str`. Colabora mediante: `sha256_file`.

- **`GalleryService._validate_name(name: str) -> str`** ([código](../kernelft/application/gallery_service.py#L35)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`, `join`, `len`, `name.strip`, `split`.

- **`GalleryService._encode(image: ImageArray, image_format: ImageFormat) -> bytes`** ([código](../kernelft/application/gallery_service.py#L44)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `OSError`. Devuelve `bytes`. Colabora mediante: `OSError`, `cv2.imencode`, `encoded.tobytes`.

- **`GalleryService._atomic_image_write(self, path: Path, content: bytes) -> None`** ([código](../kernelft/application/gallery_service.py#L55))
  Colabora mediante: `atomic_write_bytes`.

- **`GalleryService.save(self, image: ImageArray, request: SaveGalleryRequest) -> GalleryItem`** ([código](../kernelft/application/gallery_service.py#L58))
  Devuelve `GalleryItem`. Colabora mediante: `GalleryItem`, `astimezone`, `datetime.now`, `int`, `path.unlink`, `self._atomic_image_write`, `self._checksum`, `self._encode`, `self._validate_name`, `self.repository.add`, `str`, `uuid.uuid4`.

- **`GalleryService.page(self, query: GalleryQuery) -> GalleryPage`** ([código](../kernelft/application/gallery_service.py#L76))
  Devuelve `GalleryPage`. Colabora mediante: `self.repository.query`.

- **`GalleryService.update_name(self, item_id: str, name: str) -> GalleryItem`** ([código](../kernelft/application/gallery_service.py#L79))
  Devuelve `GalleryItem`. Colabora mediante: `self._validate_name`, `self.repository.update_metadata`.

- **`GalleryService.update_date(self, item_id: str, value: datetime) -> GalleryItem`** ([código](../kernelft/application/gallery_service.py#L82))
  Devuelve `GalleryItem`. Colabora mediante: `self.repository.update_metadata`.

- **`GalleryService._managed_path(self, item: GalleryItem) -> Path`** ([código](../kernelft/application/gallery_service.py#L85))
  Puede lanzar explícitamente: `ValueError`. Devuelve `Path`. Colabora mediante: `ValueError`, `path.is_symlink`, `path.resolve`, `self.gallery_dir.resolve`.

- **`GalleryService.convert_format(self, item_id: str, target: ImageFormat) -> GalleryItem`** ([código](../kernelft/application/gallery_service.py#L95))
  Puede lanzar explícitamente: `KeyError`, `ValueError`. Devuelve `GalleryItem`. Colabora mediante: `KeyError`, `ValueError`, `new_path.unlink`, `original_path.unlink`, `read_image`, `self._atomic_image_write`, `self._checksum`, `self._encode`, `self._managed_path`, `self.repository.get`, `self.repository.is_trashed`, `self.repository.update_metadata`.

- **`GalleryService.set_trashed(self, item_id: str, trashed: bool) -> GalleryItem`** ([código](../kernelft/application/gallery_service.py#L121))
  Devuelve `GalleryItem`. Colabora mediante: `self.repository.set_trashed`.

- **`GalleryService.delete_permanently(self, item_id: str) -> None`** ([código](../kernelft/application/gallery_service.py#L124))
  Puede lanzar explícitamente: `KeyError`, `ValueError`. Colabora mediante: `KeyError`, `ValueError`, `path.unlink`, `self._managed_path`, `self.repository.delete_trashed`, `self.repository.get`, `self.repository.is_trashed`.

- **`GalleryService.import_legacy(self) -> tuple[int, int]`** ([código](../kernelft/application/gallery_service.py#L136))
  Devuelve `tuple[int, int]`. Colabora mediante: `GalleryItem`, `ImageFormat.from_path`, `astimezone`, `candidate.unlink`, `datetime.fromtimestamp`, `datetime.now`, `destination.unlink`, `destination.with_suffix`, `int`, `os.replace`, `path.is_file`, `path.suffix.lower`, `read_image`, `replace`, `self._atomic_image_write`, `self._checksum`, `self._encode`, `self.legacy_dir.exists`, `self.legacy_dir.iterdir`, `self.repository.add`, `self.repository.find_by_checksum`, `self.settings_repository.load`, `self.settings_repository.save`, `shutil.copy2`, `sorted`, `source.stat`, `source.suffix.lower`, `str`, `uuid.uuid4`.

<a id="archivo-kernelft-application-image-export-py"></a>

## `kernelft/application/image_export.py`

[Archivo](../kernelft/application/image_export.py) · import: `kernelft.application.image_export`.

Write a standalone image without changing the document or gallery.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.domain.models`.

Consumido directamente por: `kernelft/ui/qt/controllers/export_coordinator.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/views/neural_edge_view.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_product_workflows.py`.

#### Clase `ExportRequest`

Base(s): `object`. [Código](../kernelft/application/image_export.py#L15).

Campos/contrato: `path: Path`, `image_format: ImageFormat`, `overwrite: bool`.

- **`validate_export_destination(path: Path, *, source_path: Path | None=None, managed_gallery_dir: Path | None=None) -> None`** ([código](../kernelft/application/image_export.py#L21))
  Protect source images and gallery files whose metadata is managed by SQL. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `destination.is_relative_to`, `managed_gallery_dir.resolve`, `path.resolve`, `source_path.resolve`.

#### Clase `ImageExportService`

Base(s): `object`. [Código](../kernelft/application/image_export.py#L33).

- **`ImageExportService.save(self, source, request: ExportRequest) -> Path`** ([código](../kernelft/application/image_export.py#L34))
  Puede lanzar explícitamente: `ValueError`. Devuelve `Path`. Colabora mediante: `GalleryService._encode`, `ImageFormat.from_path`, `Path`, `ValueError`, `cv2.imdecode`, `handle.fileno`, `handle.flush`, `handle.write`, `isinstance`, `np.frombuffer`, `os.fdopen`, `os.fsync`, `os.link`, `os.rename`, `os.replace`, `source.read_bytes`, `tempfile.mkstemp`, `temporary.unlink`, `validate_export_destination`.

<a id="archivo-kernelft-application-preview-queue-py"></a>

## `kernelft/application/preview_queue.py`

[Archivo](../kernelft/application/preview_queue.py) · import: `kernelft.application.preview_queue`.

Datos/constantes del módulo: `T`.

Consumido directamente por: `tests/test_preview_queue.py`.

#### Clase `LatestRequestSlot`

Base(s): `Generic[T]`. [Código](../kernelft/application/preview_queue.py#L11).

Single-flight request slot: one active request and only the newest pending one.

Campos/contrato: `active: bool`, `pending: T | None`.

- **`LatestRequestSlot.offer(self, request: T) -> bool`** ([código](../kernelft/application/preview_queue.py#L17))
  Actualiza estado: `self.active`, `self.pending`. Devuelve `bool`.

- **`LatestRequestSlot.complete(self) -> T | None`** ([código](../kernelft/application/preview_queue.py#L24))
  Actualiza estado: `self.active`, `self.pending`. Devuelve `T | None`.

- **`LatestRequestSlot.cancel_pending(self) -> None`** ([código](../kernelft/application/preview_queue.py#L30))
  Actualiza estado: `self.pending`.

<a id="archivo-kernelft-application-reconstruction-gain-preview-py"></a>

## `kernelft/application/reconstruction_gain_preview.py`

[Archivo](../kernelft/application/reconstruction_gain_preview.py) · import: `kernelft.application.reconstruction_gain_preview`.

Pixel-exact composition for the experimental MIRAGE photometric preview. The suggestion is a UI starting point, never a hidden mandatory correction. RGB values are stored-image values, not physical RAW exposure values.

Datos/constantes del módulo: `MAX_GAIN_EV`.

Consumido directamente por: `tests/test_reconstruction_gain_preview.py`, `tools/neural_reconstruction_gain_preview.py`.

#### Clase `PhotometricTask`

Base(s): `str, Enum`. [Código](../kernelft/application/reconstruction_gain_preview.py#L17).

- **`gain_from_ev(ev: float) -> float`** ([código](../kernelft/application/reconstruction_gain_preview.py#L24))
  Puede lanzar explícitamente: `ValueError`. Devuelve `float`. Colabora mediante: `ValueError`, `isfinite`, `isinstance`.

- **`compose_photometric_preview(original: np.ndarray, denoised: np.ndarray, task: PhotometricTask, gain_ev: float) -> np.ndarray`** ([código](../kernelft/application/reconstruction_gain_preview.py#L30))
  Return a new RGB uint8 raster; preserve the source and model output. Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `all`, `astype`, `gain_from_ev`, `isinstance`, `np.clip`, `np.isfinite`, `np.issubdtype`, `np.rint`, `original.astype`, `original.copy`.

<a id="archivo-kernelft-application-reconstruction-instructions-py"></a>

## `kernelft/application/reconstruction_instructions.py`

[Archivo](../kernelft/application/reconstruction_instructions.py) · import: `kernelft.application.reconstruction_instructions`.

Conservative ES/EN grammar for a reconstruction request. Unknown wording is explicitly unresolved. Embedding similarity must never bypass this structural decision or be presented as a calibrated confidence probability. This pilot parser is not a general language understanding model.

Datos/constantes del módulo: `PARSER_VERSION`, `MAX_PROMPT_CHARS`, `_INSTRUCTIR_PROMPTS`, `_NOUNS`, `_DIRECT`, `_REMOVE`, `_LIGHT`, `_FIX`, `_KEEP`, `_NEG`, `_SUBJECT`, `_UNSUPPORTED`, `_EXTERNAL`.

Dependencias internas: `kernelft.domain.neural_reconstruction`.

Consumido directamente por: `tests/test_reconstruction_instructions.py`, `tests/test_reconstruction_preview.py`.

- **`instructir_prompt(request: Request) -> str`** ([código](../kernelft/application/reconstruction_instructions.py#L55))
  Map a validated single task to English for the original BGE + LMHead. These prompts express a task, not a guarantee of selective preservation. Region and blend are enforced during composition, outside the neural model. Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `INSTRUCTIR_SINGLE_TASK.incompatibility`, `ValueError`.

- **`_normalize(text: str) -> str`** ([código](../kernelft/application/reconstruction_instructions.py#L67))
  Devuelve `str`. Colabora mediante: `casefold`, `join`, `re.sub`, `replace`, `strip`, `unicodedata.combining`, `unicodedata.normalize`.

- **`_noun(text: str) -> Task | None`** ([código](../kernelft/application/reconstruction_instructions.py#L73))
  Devuelve `Task | None`. Colabora mediante: `_NOUNS.items`, `next`, `re.sub`.

- **`_action(clause: str) -> tuple[Task, bool] | None`** ([código](../kernelft/application/reconstruction_instructions.py#L78))
  Return the task and whether it must be preserved; full-match only. Devuelve `tuple[Task, bool] | None`. Colabora mediante: `_noun`, `bool`, `keep.end`, `match.groups`, `negated.end`, `re.fullmatch`, `re.match`.

- **`interpret_reconstruction(prompt: str, *, has_selection: bool=False, default_blend: float=0.5) -> Interpretation`** ([código](../kernelft/application/reconstruction_instructions.py#L106))
  Devuelve `Interpretation`. Colabora mediante: `Interpretation`, `Request`, `_EXTERNAL.search`, `_UNSUPPORTED.search`, `_action`, `_normalize`, `any`, `end`, `float`, `isinstance`, `len`, `list`, `part.strip`, `prompt.strip`, `re.compile`, `re.fullmatch`, `re.search`, `re.split`, `re.sub`, `region.finditer`, `region.sub`, `set`, `start`, `strength.start`, `strip`, `target.append`, `tuple`, `unicodedata.category`.

<a id="archivo-kernelft-application-reconstruction-pipeline-py"></a>

## `kernelft/application/reconstruction_pipeline.py`

[Archivo](../kernelft/application/reconstruction_pipeline.py) · import: `kernelft.application.reconstruction_pipeline`.

Execute a reviewed 8B plan with the existing warm InstructIR sessions.

Datos/constantes del módulo: `MODEL_PROMPTS`.

Dependencias internas: `kernelft.infrastructure.instructir`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tools/reconstruction_qwen_smoke.py`.

- **`execute_plan(runtime, image_bgr: np.ndarray, plan: dict, *, cancel: Event | None=None, token_limit: int=200) -> tuple[np.ndarray, list[dict]]`** ([código](../kernelft/application/reconstruction_pipeline.py#L24))
  Return a new raster and step records; never mutate the document image. Puede lanzar explícitamente: `ReconstructionCancelled`, `ValueError`. Devuelve `tuple[np.ndarray, list[dict]]`. Colabora mediante: `ReconstructionCancelled`, `ValueError`, `cancel.is_set`, `cv2.resize`, `float`, `image_bgr.copy`, `int`, `isinstance`, `len`, `plan.get`, `records.append`, `round`, `runtime.restore`, `time.perf_counter`.

<a id="archivo-kernelft-application-reconstruction-plan-guard-py"></a>

## `kernelft/application/reconstruction_plan_guard.py`

[Archivo](../kernelft/application/reconstruction_plan_guard.py) · import: `kernelft.application.reconstruction_plan_guard`.

Conservative safety gate for a proposed image-restoration plan. The gate abstains on contradictions. It never changes an LLM's actions or silently converts a vague request into an executable one. Lexical evidence is not a substitute for a human evaluation.

Datos/constantes del módulo: `TASKS`, `_EVIDENCE`, `_DIRECT`, `_NEGATIVE`, `_REGION`, `_NAMED_SIZE`, `_X2_REQUEST`, `_NOOP`, `_SPLIT`.

Dependencias internas: `kernelft.application.reconstruction_request_policy`.

Consumido directamente por: `kernelft/infrastructure/reconstruction_planner.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tools/reconstruction_candidate_guard.py`.

#### Clase `Review`

Base(s): `object`. [Código](../kernelft/application/reconstruction_plan_guard.py#L45).

Campos/contrato: `executable: bool`, `reason: str`.

- **`_normalize(value: str) -> str`** ([código](../kernelft/application/reconstruction_plan_guard.py#L50))
  Devuelve `str`. Colabora mediante: `join`, `unicodedata.combining`, `unicodedata.normalize`, `value.casefold`.

- **`review_candidate(request: str, candidate: object) -> Review`** ([código](../kernelft/application/reconstruction_plan_guard.py#L55))
  Return whether a candidate may run unattended; never repairs it. Devuelve `Review`. Colabora mediante: `Review`, `_NAMED_SIZE.search`, `_NEGATIVE.search`, `_NOOP.search`, `_REGION.search`, `_SPLIT.split`, `_X2_REQUEST.search`, `_normalize`, `any`, `bool`, `check_request`, `isinstance`, `iter`, `len`, `re.search`, `re.sub`, `request.strip`, `required.append`, `set`, `type`.

<a id="archivo-kernelft-application-reconstruction-preview-py"></a>

## `kernelft/application/reconstruction_preview.py`

[Archivo](../kernelft/application/reconstruction_preview.py) · import: `kernelft.application.reconstruction_preview`.

Compose an already computed RGB preview without mutating its inputs. This boundary does not load models, execute text or commit document history. Only a ready interpretation compatible with the chosen backend may be composed.

Dependencias internas: `kernelft.domain.neural_reconstruction`.

Consumido directamente por: `tests/test_reconstruction_preview.py`.

- **`compose_reconstruction_preview(original: np.ndarray, restored: np.ndarray, interpretation: ReconstructionInterpretation, capability: ReconstructionCapability, *, selection: np.ndarray | None=None) -> np.ndarray`** ([código](../kernelft/application/reconstruction_preview.py#L18))
  Mix uint8 original and float RGB restoration, preserving masked pixels. Model output may overshoot 0..1; clamp before mixing. Selections are explicit boolean masks. Feathered or semantic masks are not part of this contract. Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `all`, `astype`, `capability.incompatibility`, `np.clip`, `np.isfinite`, `np.issubdtype`, `np.rint`, `original.astype`, `original.copy`, `restored.astype`, `selection.any`.

<a id="archivo-kernelft-application-reconstruction-request-policy-py"></a>

## `kernelft/application/reconstruction_request_policy.py`

[Archivo](../kernelft/application/reconstruction_request_policy.py) · import: `kernelft.application.reconstruction_request_policy`.

Fast, conservative preflight for free-text image-restoration requests. This layer handles requests that must not reach a visual model unchanged. It does not choose a restoration task; a language planner remains responsible for that. All checks are local and operate only on the instruction string.

Datos/constantes del módulo: `_REMOVAL_TARGET`, `_RESTORATIVE_ADDITION`, `_ADDITION_PHRASE`, `_RESTORABLE_TARGET`, `_RAIN_STREAKS`, `_REPLACEMENT`, `_GENERATION`, `_COLORIZATION`, `_POSE_ACTION`, `_BODY_POSE`, `_LIGHT_ACTION`, `_EXTERNAL`, `_NAMED_SIZE`, `_REGION`, `_RESTORE_CUE`, `_RESOLUTION`, `_NOOP`, `_VAGUE`, `_OTHER_EDIT`, `_POSITIVE_EDIT`.

Consumido directamente por: `kernelft/application/reconstruction_plan_guard.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_reconstruction_request_policy.py`.

#### Clase `RequestDecision`

Base(s): `object`. [Código](../kernelft/application/reconstruction_request_policy.py#L15).

Campos/contrato: `status: str`, `reason: str`, `message: str`.

- **`_plain(value: str) -> str`** ([código](../kernelft/application/reconstruction_request_policy.py#L21))
  Devuelve `str`. Colabora mediante: `join`, `re.sub`, `strip`, `unicodedata.combining`, `unicodedata.normalize`, `value.casefold`.

- **`normalize_restoration_prompt(prompt: str) -> str`** ([código](../kernelft/application/reconstruction_request_policy.py#L109))
  Correct narrow, high-confidence task typos before preflight and inference. Devuelve `str`. Colabora mediante: `isinstance`, `re.sub`.

- **`check_request(prompt: str, *, has_selection: bool=False) -> RequestDecision`** ([código](../kernelft/application/reconstruction_request_policy.py#L116))
  Classify only hard boundaries; never infer an action from a vague goal. Devuelve `RequestDecision`. Colabora mediante: `RequestDecision`, `_ADDITION_PHRASE.finditer`, `_BODY_POSE.search`, `_COLORIZATION.search`, `_EXTERNAL.search`, `_GENERATION.search`, `_LIGHT_ACTION.sub`, `_NAMED_SIZE.search`, `_NOOP.search`, `_OTHER_EDIT.search`, `_POSE_ACTION.search`, `_POSITIVE_EDIT.search`, `_RAIN_STREAKS.search`, `_REGION.search`, `_REMOVAL_TARGET.search`, `_REPLACEMENT.search`, `_RESOLUTION.search`, `_RESTORATIVE_ADDITION.fullmatch`, `_RESTORE_CUE.search`, `_VAGUE.search`, `_plain`, `any`, `isinstance`, `len`, `match.group`, `normalize_restoration_prompt`, `prompt.strip`, `re.sub`, `removed.group`, `removed.start`.

- **`requests_resolution(prompt: str) -> bool`** ([código](../kernelft/application/reconstruction_request_policy.py#L157))
  Whether the prompt asks for a dimensional or resolution outcome. Devuelve `bool`. Colabora mediante: `_RESOLUTION.search`, `_plain`, `bool`, `isinstance`.

<a id="archivo-kernelft-application-settings-service-py"></a>

## `kernelft/application/settings_service.py`

[Archivo](../kernelft/application/settings_service.py) · import: `kernelft.application.settings_service`.

Application service for atomic, category-scoped settings updates.

Datos/constantes del módulo: `SETTINGS_CATEGORIES`, `__all__`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/ui/qt/app.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/views/settings_view.py`, `tests/test_filter_settings.py`, `tests/test_neural_edge.py`, `tests/test_product_workflows.py`, `tests/test_qt_neural_background.py`, `tests/test_qt_settings.py`.

#### Clase `SettingsService`

Base(s): `object`. [Código](../kernelft/application/settings_service.py#L16).

- **`SettingsService.__init__(self, repository: SettingsRepository) -> None`** ([código](../kernelft/application/settings_service.py#L17))
  Actualiza estado: `self.current`, `self.repository`. Colabora mediante: `repository.load`.

- **`SettingsService.reload(self) -> AppSettings`** ([código](../kernelft/application/settings_service.py#L21))
  Actualiza estado: `self.current`. Devuelve `AppSettings`. Colabora mediante: `self.repository.load`.

- **`SettingsService.apply_category(self, category: str, value: object) -> AppSettings`** ([código](../kernelft/application/settings_service.py#L25))
  Puede lanzar explícitamente: `TypeError`, `ValueError`. Devuelve `AppSettings`. Colabora mediante: `TypeError`, `ValueError`, `getattr`, `isinstance`, `replace`, `self.apply`, `type`.

- **`SettingsService.apply(self, settings: AppSettings) -> AppSettings`** ([código](../kernelft/application/settings_service.py#L34))
  Persist one validated Settings draft with at most one repository write. Actualiza estado: `self.current`. Puede lanzar explícitamente: `TypeError`. Devuelve `AppSettings`. Colabora mediante: `TypeError`, `appearance.select`, `isinstance`, `replace`, `self.repository.save`.

- **`SettingsService.reset_category(self, category: str) -> object`** ([código](../kernelft/application/settings_service.py#L48))
  Puede lanzar explícitamente: `ValueError`. Devuelve `object`. Colabora mediante: `AppSettings`, `ValueError`, `getattr`.

- **`SettingsService.reset_all(self) -> AppSettings`** ([código](../kernelft/application/settings_service.py#L53))
  Actualiza estado: `self.current`. Devuelve `AppSettings`. Colabora mediante: `AppSettings`, `dict`, `replace`, `self.repository.save`.

#### Clase `MemorySettingsRepository`

Base(s): `object`. [Código](../kernelft/application/settings_service.py#L65).

Non-persistent fallback used by isolated Qt compositions and tests.

- **`MemorySettingsRepository.__init__(self, settings: AppSettings | None=None) -> None`** ([código](../kernelft/application/settings_service.py#L68))
  Actualiza estado: `self.settings`. Colabora mediante: `AppSettings`.

- **`MemorySettingsRepository.load(self) -> AppSettings`** ([código](../kernelft/application/settings_service.py#L71))
  Devuelve `AppSettings`.

- **`MemorySettingsRepository.save(self, settings: AppSettings) -> None`** ([código](../kernelft/application/settings_service.py#L74))
  Actualiza estado: `self.settings`.

<a id="archivo-kernelft-domain---init---py"></a>

## `kernelft/domain/__init__.py`

[Archivo](../kernelft/domain/__init__.py) · import: `kernelft.domain`.

Domain models and contracts.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-domain-adjustments-py"></a>

## `kernelft/domain/adjustments.py`

[Archivo](../kernelft/domain/adjustments.py) · import: `kernelft.domain.adjustments`.

Shared numeric contracts for RGB/tone and kernel adjustment controls.

Datos/constantes del módulo: `TONE_SPECS`, `KERNEL_PARAMETER_SPECS`, `__all__`.

Consumido directamente por: `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/views/kernel_editor.py`, `kernelft/ui/qt/widgets/ascii_parameter_controls.py`, `tests/test_qt_edit_coordinator.py`, `tests/test_qt_editor_controls.py`.

#### Clase `AdjustmentSpec`

Base(s): `object`. [Código](../kernelft/domain/adjustments.py#L12).

UI-neutral range/default metadata already enforced by KernelFT controls.

Campos/contrato: `key: str`, `label: str`, `minimum: float`, `maximum: float`, `step: float`, `default: float`, `kind: str`.

- **`AdjustmentSpec.normalize(self, value: object) -> float`** ([código](../kernelft/domain/adjustments.py#L23))
  Puede lanzar explícitamente: `ValueError`. Devuelve `float`. Colabora mediante: `ValueError`, `float`, `isfinite`, `round`.

<a id="archivo-kernelft-domain-filter-catalog-py"></a>

## `kernelft/domain/filter_catalog.py`

[Archivo](../kernelft/domain/filter_catalog.py) · import: `kernelft.domain.filter_catalog`.

Presentation groups for image filters and kernel presets. Processing still uses the complete registries in ''filters'' and ''kernels''.

Datos/constantes del módulo: `FILTERS_REQUIRING_VISIBLE_PARAMETERS`.

Dependencias internas: `kernelft.domain.filters`, `kernelft.domain.kernels`.

Consumido directamente por: `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/views/kernel_editor.py`, `kernelft/ui/qt/views/settings_view.py`, `kernelft/ui/qt/widgets/ascii_parameter_controls.py`, `tests/test_filter_settings.py`.

- **`grouped_names(mode: str) -> tuple[str, ...]`** ([código](../kernelft/domain/filter_catalog.py#L32))
  Devuelve `tuple[str, ...]`. Colabora mediante: `tuple`.

- **`grouped_filter_specs(specs: tuple[FilterSpec, ...]) -> tuple[FilterSpec, ...]`** ([código](../kernelft/domain/filter_catalog.py#L37))
  Devuelve `tuple[FilterSpec, ...]`. Colabora mediante: `grouped_names`, `ordered.extend`, `set`, `tuple`.

<a id="archivo-kernelft-domain-filters-py"></a>

## `kernelft/domain/filters.py`

[Archivo](../kernelft/domain/filters.py) · import: `kernelft.domain.filters`.

Datos/constantes del módulo: `FilterValue`, `FILTER_SPECS`, `FILTER_SPEC_BY_NAME`.

Consumido directamente por: `kernelft/domain/filter_catalog.py`, `kernelft/domain/operations.py`, `kernelft/domain/protocols.py`, `kernelft/infrastructure/image_processor.py`, `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/widgets/ascii_parameter_controls.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_filter_settings.py`, `tests/test_processing_baseline.py`, `tools/scharr_candidate.py`, `tools/scharr_reference.py`.

#### Clase `FilterParameterSpec`

Base(s): `object`. [Código](../kernelft/domain/filters.py#L13).

Campos/contrato: `key: str`, `label: str`, `kind: str`, `default: FilterValue`, `minimum: float | None`, `maximum: float | None`, `step: float | None`, `choices: tuple[FilterValue, ...]`, `unit: str`, `odd: bool`.

- **`FilterParameterSpec.normalize(self, value: object) -> FilterValue`** ([código](../kernelft/domain/filters.py#L25))
  Puede lanzar explícitamente: `ValueError`. Devuelve `FilterValue`. Colabora mediante: `ValueError`, `float`, `int`, `isfinite`, `isinstance`, `number.is_integer`, `value.lower`.

#### Clase `FilterSpec`

Base(s): `object`. [Código](../kernelft/domain/filters.py#L58).

Campos/contrato: `name: str`, `parameters: tuple[FilterParameterSpec, ...]`.

- **`FilterSpec.defaults(self) -> Mapping[str, FilterValue]`** ([código](../kernelft/domain/filters.py#L63)) · decoradores: `property`
  Devuelve `Mapping[str, FilterValue]`. Colabora mediante: `MappingProxyType`.

- **`FilterSpec.normalize(self, values: Mapping[str, object] | None=None) -> dict[str, FilterValue]`** ([código](../kernelft/domain/filters.py#L66))
  Puede lanzar explícitamente: `ValueError`. Devuelve `dict[str, FilterValue]`. Colabora mediante: `ValueError`, `join`, `parameter.normalize`, `self._validate_combination`, `set`, `sorted`, `supplied.get`.

- **`FilterSpec._validate_combination(self, values: Mapping[str, FilterValue]) -> None`** ([código](../kernelft/domain/filters.py#L79))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `float`, `int`, `sum`.

- **`number(key: str, label: str, default: float, minimum: float, maximum: float, step: float, unit: str='') -> FilterParameterSpec`** ([código](../kernelft/domain/filters.py#L86))
  Devuelve `FilterParameterSpec`. Colabora mediante: `FilterParameterSpec`.

- **`integer(key: str, label: str, default: int, minimum: int, maximum: int, step: int=1, unit: str='', odd: bool=False) -> FilterParameterSpec`** ([código](../kernelft/domain/filters.py#L93))
  Devuelve `FilterParameterSpec`. Colabora mediante: `FilterParameterSpec`.

- **`choice(key: str, label: str, default: FilterValue, choices: tuple[FilterValue, ...]) -> FilterParameterSpec`** ([código](../kernelft/domain/filters.py#L102))
  Devuelve `FilterParameterSpec`. Colabora mediante: `FilterParameterSpec`.

- **`boolean(key: str, label: str, default: bool) -> FilterParameterSpec`** ([código](../kernelft/domain/filters.py#L106))
  Devuelve `FilterParameterSpec`. Colabora mediante: `FilterParameterSpec`.

- **`normalize_filter_parameters(name: str, values: Mapping[str, object] | None=None) -> dict[str, FilterValue]`** ([código](../kernelft/domain/filters.py#L197))
  Puede lanzar explícitamente: `ValueError`. Devuelve `dict[str, FilterValue]`. Colabora mediante: `ValueError`, `spec.normalize`.

<a id="archivo-kernelft-domain-instructir-py"></a>

## `kernelft/domain/instructir.py`

[Archivo](../kernelft/domain/instructir.py) · import: `kernelft.domain.instructir`.

Deterministic history snapshot for Neural Reconstruction.

Dependencias internas: `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/ui/qt/controllers/reconstruction_coordinator.py`.

#### Clase `InstructIROperation`

Base(s): `object`. [Código](../kernelft/domain/instructir.py#L10).

Campos/contrato: `prompt: str`, `result: ImageArray`, `token_limit: int`.

- **`InstructIROperation.label(self) -> str`** ([código](../kernelft/domain/instructir.py#L16)) · decoradores: `property`
  Devuelve `str`.

- **`InstructIROperation.apply(self, image: ImageArray, source: ImageArray, processor: ImageProcessor) -> ImageArray`** ([código](../kernelft/domain/instructir.py#L19))
  Puede lanzar explícitamente: `ValueError`. Devuelve `ImageArray`. Colabora mediante: `ValueError`, `self.result.copy`.

<a id="archivo-kernelft-domain-kernels-py"></a>

## `kernelft/domain/kernels.py`

[Archivo](../kernelft/domain/kernels.py) · import: `kernelft.domain.kernels`.

Datos/constantes del módulo: `KernelMatrix`, `KERNEL_PRESETS`.

Consumido directamente por: `kernelft/domain/filter_catalog.py`, `kernelft/ui/qt/controllers/document_controller.py`, `tests/test_filter_settings.py`, `tests/test_zone_kernel.py`, `tools/generate_doc_examples.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-domain-models-py"></a>

## `kernelft/domain/models.py`

[Archivo](../kernelft/domain/models.py) · import: `kernelft.domain.models`.

Consumido directamente por: `kernelft/application/gallery_service.py`, `kernelft/application/image_export.py`, `kernelft/application/settings_service.py`, `kernelft/domain/protocols.py`, `kernelft/infrastructure/gallery_repository.py`, `kernelft/infrastructure/release_diagnostics.py`, `kernelft/infrastructure/settings.py`, `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/controllers/gallery_coordinator.py`, `kernelft/ui/qt/controllers/gallery_save_coordinator.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/shell/settings.py`, `kernelft/ui/qt/views/gallery_view.py`, `kernelft/ui/qt/views/save_dialog.py`, `kernelft/ui/qt/views/settings_view.py`, `kernelft/ui/themes.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_filter_settings.py`, `tests/test_gallery.py`, `tests/test_infrastructure.py`, `tests/test_neural_edge.py`, `tests/test_neural_edge_bundled.py`, `tests/test_product_workflows.py`, `tests/test_qt_gallery.py`, `tests/test_qt_settings.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_release_15.py`, `tests/test_security_hardening.py`.

#### Clase `ImageFormat`

Base(s): `str, Enum`. [Código](../kernelft/domain/models.py#L9).

- **`ImageFormat.extension(self) -> str`** ([código](../kernelft/domain/models.py#L15)) · decoradores: `property`
  Devuelve `str`.

- **`ImageFormat.from_path(cls, path: Path) -> 'ImageFormat'`** ([código](../kernelft/domain/models.py#L19)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `'ImageFormat'`. Colabora mediante: `ValueError`, `path.suffix.lower`.

#### Clase `GalleryItem`

Base(s): `object`. [Código](../kernelft/domain/models.py#L31).

Campos/contrato: `id: str`, `display_name: str`, `file_path: Path`, `image_format: ImageFormat`, `display_date: datetime`, `created_at: datetime`, `updated_at: datetime`, `width: int`, `height: int`, `checksum: str`.

#### Clase `GalleryQuery`

Base(s): `object`. [Código](../kernelft/domain/models.py#L45).

Campos/contrato: `text: str`, `formats: tuple[ImageFormat, ...]`, `date_from: datetime | None`, `date_to: datetime | None`, `newest_first: bool`, `page: int`, `page_size: int`, `trashed: bool`.

#### Clase `GalleryPage`

Base(s): `object`. [Código](../kernelft/domain/models.py#L57).

Campos/contrato: `items: tuple[GalleryItem, ...]`, `page: int`, `page_size: int`, `total_items: int`, `total_pages: int`.

#### Clase `SaveGalleryRequest`

Base(s): `object`. [Código](../kernelft/domain/models.py#L66).

Campos/contrato: `display_name: str`, `image_format: ImageFormat`, `display_date: datetime`.

#### Clase `GeneralSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L73).

Campos/contrato: `startup_page: str`, `default_gallery_format: str`, `remember_last_folders: bool`.

#### Clase `AppearanceSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L80).

Campos/contrato: `theme: str`, `recent_themes: tuple[str, ...]`.

- **`AppearanceSettings.select(self, theme: str) -> 'AppearanceSettings'`** ([código](../kernelft/domain/models.py#L84))
  Devuelve `'AppearanceSettings'`. Colabora mediante: `dict.fromkeys`, `replace`, `tuple`.

#### Clase `ZoneSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L92).

Campos/contrato: `custom_grid_default: int`, `custom_grid_maximum: int`, `grid_visible: bool`.

#### Clase `PerformanceSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L99).

Campos/contrato: `ai_threads: int`, `ai_tile_size: int`.

#### Clase `AiSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L105).

Campos/contrato: `inference_enabled: bool`, `preferred_model_id: str | None`, `provider: str`, `model_source: str`, `model_sha256: str | None`, `text_token_limit: int`.

#### Clase `WarningSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L115).

Campos/contrato: `suppress_ai_cpu_warning: bool`, `suppress_ai_fidelity_warning: bool`.

#### Clase `FilterSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L121).

Campos/contrato: `disabled_editor: tuple[str, ...]`, `disabled_zones: tuple[str, ...]`, `disabled_kernel: tuple[str, ...]`, `show_editor_parameters: bool`, `show_zone_parameters: bool`, `show_kernel_parameters: bool`.

- **`FilterSettings.disabled(self, mode: str) -> tuple[str, ...]`** ([código](../kernelft/domain/models.py#L129))
  Devuelve `tuple[str, ...]`. Colabora mediante: `getattr`.

- **`FilterSettings.parameters_visible(self, mode: str) -> bool`** ([código](../kernelft/domain/models.py#L133))
  Devuelve `bool`. Colabora mediante: `getattr`.

#### Clase `AppSettings`

Base(s): `object`. [Código](../kernelft/domain/models.py#L143).

Campos/contrato: `schema_version: int`, `general: GeneralSettings`, `appearance: AppearanceSettings`, `zones: ZoneSettings`, `performance: PerformanceSettings`, `ai: AiSettings`, `warnings: WarningSettings`, `filters: FilterSettings`, `legacy_import_complete: bool`, `extra: dict[str, object]`.

- **`AppSettings.theme(self) -> str`** ([código](../kernelft/domain/models.py#L156)) · decoradores: `property`
  Compatibility accessor for callers written against schema v1. Devuelve `str`.

<a id="archivo-kernelft-domain-neural-edge-py"></a>

## `kernelft/domain/neural_edge.py`

[Archivo](../kernelft/domain/neural_edge.py) · import: `kernelft.domain.neural_edge`.

Stable domain contract for neural edge inference and history operations.

Datos/constantes del módulo: `NEURAL_EDGE_INTERPRETATIONS_ENABLED`, `__all__`.

Dependencias internas: `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/infrastructure/neural_edge.py`, `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/controllers/neural_edge_coordinator.py`, `kernelft/ui/qt/shell/neural.py`, `kernelft/ui/qt/views/neural_edge_view.py`, `tests/test_neural_edge.py`, `tests/test_neural_edge_bundled.py`, `tests/test_qt_neural_background.py`.

#### Clase `NeuralEdgeParameters`

Base(s): `object`. [Código](../kernelft/domain/neural_edge.py#L24).

Post-processing controls that never alter source RGB values.

Campos/contrato: `detail: float`, `threshold: float`, `width: int`, `refinement: str`, `preset_id: str`, `preset_version: int`, `weak_ratio: float`.

- **`NeuralEdgeParameters.refined(cls, threshold: float=0.8, width: int=1, *, preset_id: str='balanced', preset_version: int=1, weak_ratio: float=0.5) -> 'NeuralEdgeParameters'`** ([código](../kernelft/domain/neural_edge.py#L36)) · decoradores: `classmethod`
  Devuelve `'NeuralEdgeParameters'`. Colabora mediante: `cls`.

- **`NeuralEdgeParameters.preset(cls, preset_id: str, table: 'Mapping[str, tuple[float, float]] | None'=None) -> 'NeuralEdgeParameters'`** ([código](../kernelft/domain/neural_edge.py#L51)) · decoradores: `classmethod`
  Return one frozen interpretation with all effective values. ''table'' comes from the active model's contract (thresholds are model-specific); without one the 1.x calibration is used. Puede lanzar explícitamente: `ValueError`. Devuelve `'NeuralEdgeParameters'`. Colabora mediante: `ValueError`, `cls.refined`.

- **`NeuralEdgeParameters.__post_init__(self) -> None`** ([código](../kernelft/domain/neural_edge.py#L70))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `isfinite`, `sorted`.

#### Clase `NeuralEdgeProcessor`

Base(s): `Protocol`. [Código](../kernelft/domain/neural_edge.py#L90).

- **`NeuralEdgeProcessor.active_model_sha256(self) -> str | None`** ([código](../kernelft/domain/neural_edge.py#L92)) · decoradores: `property`
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`NeuralEdgeProcessor.process(self, image: ImageArray, parameters: NeuralEdgeParameters, *, model_sha256: str | None=None, preview: bool=False) -> ImageArray`** ([código](../kernelft/domain/neural_edge.py#L94))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `NeuralEdgeOperation`

Base(s): `object`. [Código](../kernelft/domain/neural_edge.py#L105).

Reproducible history entry pinned to one immutable model artifact.

Campos/contrato: `runtime: NeuralEdgeProcessor`, `model_sha256: str`, `parameters: NeuralEdgeParameters`, `preprocessing_id: str`.

- **`NeuralEdgeOperation.label(self) -> str`** ([código](../kernelft/domain/neural_edge.py#L114)) · decoradores: `property`
  Devuelve `str`. Colabora mediante: `self.parameters.preset_id.title`.

- **`NeuralEdgeOperation.apply(self, image: ImageArray, source: ImageArray, processor: ImageProcessor) -> ImageArray`** ([código](../kernelft/domain/neural_edge.py#L118))
  Devuelve `ImageArray`. Colabora mediante: `self.runtime.process`.

<a id="archivo-kernelft-domain-neural-reconstruction-py"></a>

## `kernelft/domain/neural_reconstruction.py`

[Archivo](../kernelft/domain/neural_reconstruction.py) · import: `kernelft.domain.neural_reconstruction`.

Validated reconstruction intents; no model, filesystem or UI dependencies.

Datos/constantes del módulo: `MIRAGE_AUTOMATIC`, `INSTRUCTIR_SINGLE_TASK`.

Consumido directamente por: `kernelft/application/reconstruction_instructions.py`, `kernelft/application/reconstruction_preview.py`, `tests/test_reconstruction_instructions.py`, `tests/test_reconstruction_preview.py`.

#### Clase `ReconstructionTask`

Base(s): `str, Enum`. [Código](../kernelft/domain/neural_reconstruction.py#L9).

#### Clase `ReconstructionScope`

Base(s): `str, Enum`. [Código](../kernelft/domain/neural_reconstruction.py#L18).

#### Clase `InterpretationStatus`

Base(s): `str, Enum`. [Código](../kernelft/domain/neural_reconstruction.py#L23).

#### Clase `ReconstructionRequest`

Base(s): `object`. [Código](../kernelft/domain/neural_reconstruction.py#L32).

Campos/contrato: `tasks: tuple[ReconstructionTask, ...]`, `preserve: tuple[ReconstructionTask, ...]`, `scope: ReconstructionScope`, `blend: float`, `parser_version: str`.

- **`ReconstructionRequest.__post_init__(self)`** ([código](../kernelft/domain/neural_reconstruction.py#L40))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `any`, `isfinite`, `isinstance`, `len`, `set`.

#### Clase `ReconstructionInterpretation`

Base(s): `object`. [Código](../kernelft/domain/neural_reconstruction.py#L58).

Campos/contrato: `status: InterpretationStatus`, `reason: str`, `request: ReconstructionRequest | None`.

#### Clase `ReconstructionCapability`

Base(s): `object`. [Código](../kernelft/domain/neural_reconstruction.py#L65).

Capabilities are granted by validation, never inferred from model size.

Campos/contrato: `model_id: str`, `tasks: frozenset[ReconstructionTask]`, `selective_preservation: bool`, `multiple_tasks: bool`.

- **`ReconstructionCapability.incompatibility(self, request: ReconstructionRequest) -> str | None`** ([código](../kernelft/domain/neural_reconstruction.py#L72))
  Devuelve `str | None`. Colabora mediante: `len`, `set`.

<a id="archivo-kernelft-domain-operations-py"></a>

## `kernelft/domain/operations.py`

[Archivo](../kernelft/domain/operations.py) · import: `kernelft.domain.operations`.

Datos/constantes del módulo: `FilterParameters`.

Dependencias internas: `kernelft.domain.filters`, `kernelft.domain.protocols`, `kernelft.domain.selections`.

Consumido directamente por: `kernelft/application/document.py`, `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/controllers/edit_coordinator.py`, `kernelft/ui/qt/shell/editor.py`, `kernelft/ui/qt/shell/neural.py`, `tests/test_document.py`, `tests/test_infrastructure.py`, `tests/test_preview_history.py`, `tests/test_processing_baseline.py`, `tests/test_qt_edit_coordinator.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_history_worker.py`, `tests/test_qt_scharr_workflow.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_qt_zone_selection.py`, `tests/test_scharr_regression.py`, `tests/test_shell_status.py`, `tests/test_zone_kernel.py`, `tools/generate_doc_examples.py`.

- **`freeze_filter_parameters(values: Mapping[str, FilterValue] | None=None) -> FilterParameters`** ([código](../kernelft/domain/operations.py#L15))
  Devuelve `FilterParameters`. Colabora mediante: `items`, `sorted`, `tuple`.

#### Clase `EditOperation`

Base(s): `Protocol`. [Código](../kernelft/domain/operations.py#L19).

- **`EditOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L21)) · decoradores: `property`
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`EditOperation.apply(self, image: ImageArray, source: ImageArray, processor: ImageProcessor) -> ImageArray`** ([código](../kernelft/domain/operations.py#L22))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `FilterOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L26).

Campos/contrato: `name: str`, `parameters: FilterParameters`.

- **`FilterOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L31)) · decoradores: `property`
  Devuelve `str`.

- **`FilterOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L34))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `dict`, `processor.apply_filter`.

#### Clase `ZoneFilterOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L39).

Campos/contrato: `name: str`, `cells: frozenset[tuple[int, int]]`, `grid_size: int`, `parameters: FilterParameters`.

- **`ZoneFilterOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L46)) · decoradores: `property`
  Devuelve `str`.

- **`ZoneFilterOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L49))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `dict`, `processor.apply_filter_to_cells`.

#### Clase `MaskFilterOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L56).

Campos/contrato: `name: str`, `mask: PackedMask`, `parameters: FilterParameters`.

- **`MaskFilterOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L62)) · decoradores: `property`
  Devuelve `str`.

- **`MaskFilterOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L65))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `dict`, `processor.apply_filter_to_mask`.

#### Clase `ToneOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L72).

Campos/contrato: `red: float`, `green: float`, `blue: float`, `brightness: float`, `contrast: float`.

- **`ToneOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L80)) · decoradores: `property`
  Devuelve `str`.

- **`ToneOperation.is_identity(self) -> bool`** ([código](../kernelft/domain/operations.py#L84)) · decoradores: `property`
  Devuelve `bool`.

- **`ToneOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L90))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `processor.apply_tone`.

#### Clase `CompositeOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L97).

Apply several draft operations in order without losing their context.

Campos/contrato: `operations: tuple[EditOperation, ...]`.

- **`CompositeOperation.__post_init__(self) -> None`** ([código](../kernelft/domain/operations.py#L102))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`.

- **`CompositeOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L107)) · decoradores: `property`
  Devuelve `str`. Colabora mediante: `join`.

- **`CompositeOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L110))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `operation.apply`.

#### Clase `KernelOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L118).

Campos/contrato: `kernel: tuple[tuple[float, ...], ...]`, `intensity: float`, `red: float`, `green: float`, `blue: float`, `brightness: float`, `contrast: float`.

- **`KernelOperation.__post_init__(self) -> None`** ([código](../kernelft/domain/operations.py#L127))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `all`, `any`, `float`, `isfinite`, `len`, `values.extend`.

- **`KernelOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L137)) · decoradores: `property`
  Devuelve `str`.

- **`KernelOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L140))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `processor.apply_kernel`.

#### Clase `ResetOperation`

Base(s): `object`. [Código](../kernelft/domain/operations.py#L148).

- **`ResetOperation.label(self) -> str`** ([código](../kernelft/domain/operations.py#L150)) · decoradores: `property`
  Devuelve `str`.

- **`ResetOperation.apply(self, image, source, processor)`** ([código](../kernelft/domain/operations.py#L153))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `source.copy`.

<a id="archivo-kernelft-domain-protocols-py"></a>

## `kernelft/domain/protocols.py`

[Archivo](../kernelft/domain/protocols.py) · import: `kernelft.domain.protocols`.

Datos/constantes del módulo: `ImageArray`.

Dependencias internas: `kernelft.domain.filters`, `kernelft.domain.models`, `kernelft.domain.selections`.

Consumido directamente por: `kernelft/application/document.py`, `kernelft/application/gallery_service.py`, `kernelft/application/settings_service.py`, `kernelft/domain/instructir.py`, `kernelft/domain/neural_edge.py`, `kernelft/domain/operations.py`, `kernelft/infrastructure/neural_edge.py`, `kernelft/ui/qt/app.py`, `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/controllers/edit_coordinator.py`, `kernelft/ui/qt/controllers/gallery_coordinator.py`, `kernelft/ui/qt/controllers/gallery_save_coordinator.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/editor.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/shell/neural.py`, `kernelft/ui/themes.py`.

#### Clase `ImageProcessor`

Base(s): `Protocol`. [Código](../kernelft/domain/protocols.py#L16).

- **`ImageProcessor.filter_specs(self) -> tuple[FilterSpec, ...]`** ([código](../kernelft/domain/protocols.py#L18)) · decoradores: `property`
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.filter_names(self) -> tuple[str, ...]`** ([código](../kernelft/domain/protocols.py#L21)) · decoradores: `property`
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.read(self, path: Path) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L23))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.apply_filter(self, image: ImageArray, name: str, parameters: Mapping[str, FilterValue] | None=None) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L24))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.apply_filter_to_cells(self, image: ImageArray, cells: frozenset[tuple[int, int]], grid_size: int, name: str, parameters: Mapping[str, FilterValue] | None=None) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L28))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.apply_filter_to_mask(self, image: ImageArray, mask: PackedMask, name: str, parameters: Mapping[str, FilterValue] | None=None) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L32))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.apply_tone(self, image: ImageArray, red: float, green: float, blue: float, brightness: float, contrast: float) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L36))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`ImageProcessor.apply_kernel(self, image: ImageArray, kernel: tuple[tuple[float, ...], ...], intensity: float, red: float, green: float, blue: float, brightness: float, contrast: float) -> ImageArray`** ([código](../kernelft/domain/protocols.py#L40))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `GalleryRepository`

Base(s): `Protocol`. [Código](../kernelft/domain/protocols.py#L46).

- **`GalleryRepository.delete_trashed(self, item_id: str) -> None`** ([código](../kernelft/domain/protocols.py#L47))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.set_trashed(self, item_id: str, trashed: bool) -> GalleryItem`** ([código](../kernelft/domain/protocols.py#L48))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.is_trashed(self, item_id: str) -> bool`** ([código](../kernelft/domain/protocols.py#L49))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.add(self, item: GalleryItem) -> GalleryItem`** ([código](../kernelft/domain/protocols.py#L50))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.get(self, item_id: str) -> GalleryItem | None`** ([código](../kernelft/domain/protocols.py#L51))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.find_by_checksum(self, checksum: str) -> GalleryItem | None`** ([código](../kernelft/domain/protocols.py#L52))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.query(self, query: GalleryQuery) -> GalleryPage`** ([código](../kernelft/domain/protocols.py#L53))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`GalleryRepository.update_metadata(self, item_id: str, *, display_name: str | None=None, display_date=None, image_format: ImageFormat | None=None, file_path: Path | None=None, checksum: str | None=None) -> GalleryItem`** ([código](../kernelft/domain/protocols.py#L54))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `SettingsRepository`

Base(s): `Protocol`. [Código](../kernelft/domain/protocols.py#L61).

- **`SettingsRepository.load(self) -> AppSettings`** ([código](../kernelft/domain/protocols.py#L62))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`SettingsRepository.save(self, settings: AppSettings) -> None`** ([código](../kernelft/domain/protocols.py#L63))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

<a id="archivo-kernelft-domain-selections-py"></a>

## `kernelft/domain/selections.py`

[Archivo](../kernelft/domain/selections.py) · import: `kernelft.domain.selections`.

Consumido directamente por: `kernelft/domain/operations.py`, `kernelft/domain/protocols.py`, `kernelft/infrastructure/image_processor.py`, `kernelft/ui/qt/controllers/document_controller.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_processing_baseline.py`, `tests/test_scharr_regression.py`, `tests/test_zone_kernel.py`.

#### Clase `PackedMask`

Base(s): `object`. [Código](../kernelft/domain/selections.py#L10).

Immutable, compressed binary mask suitable for edit history entries.

Campos/contrato: `height: int`, `width: int`, `data: bytes`.

- **`PackedMask.from_array(cls, mask: np.ndarray) -> 'PackedMask'`** ([código](../kernelft/domain/selections.py#L18)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `'PackedMask'`. Colabora mediante: `ValueError`, `array.reshape`, `cls`, `int`, `np.asarray`, `np.packbits`, `tobytes`, `zlib.compress`.

- **`PackedMask.to_array(self) -> np.ndarray`** ([código](../kernelft/domain/selections.py#L25))
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `astype`, `np.frombuffer`, `np.unpackbits`, `unpacked.reshape`, `zlib.decompress`.

<a id="archivo-kernelft-infrastructure---init---py"></a>

## `kernelft/infrastructure/__init__.py`

[Archivo](../kernelft/infrastructure/__init__.py) · import: `kernelft.infrastructure`.

Infrastructure adapters.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `tests/test_installer_components.py`, `tests/test_neural_edge_bundled.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-infrastructure-bundled-model-py"></a>

## `kernelft/infrastructure/bundled_model.py`

[Archivo](../kernelft/infrastructure/bundled_model.py) · import: `kernelft.infrastructure.bundled_model`.

Install only the bundled, hash-validated model; never depend on a lab folder.

Datos/constantes del módulo: `BUNDLED_DIR`, `PREVIOUS_BUNDLED`.

Dependencias internas: `kernelft.infrastructure.neural_edge`.

Consumido directamente por: `kernelft/ui/qt/app.py`.

- **`seed_model(manager, repository, *, first_launch: bool) -> None`** ([código](../kernelft/infrastructure/bundled_model.py#L17))
  Colabora mediante: `NeuralEdgeModelContract.read`, `contract_path.is_file`, `is_file`, `manager.install`, `manager.set_managed_default`, `replace`, `repository.load`, `repository.save`.

<a id="archivo-kernelft-infrastructure-files-py"></a>

## `kernelft/infrastructure/files.py`

[Archivo](../kernelft/infrastructure/files.py) · import: `kernelft.infrastructure.files`.

Shared file primitives: content hashing, atomic writes and Unicode-safe image decoding. The SHA-256 helper was previously copied in four modules (gallery, Neural Edge, InstructIR, planner); the gallery's atomic write and image reads also live here now. One implementation means one place to get right.

Datos/constantes del módulo: `MAX_IMAGE_PIXELS`, `_BLOCK`.

Consumido directamente por: `kernelft/application/gallery_service.py`, `kernelft/infrastructure/image_processor.py`, `kernelft/infrastructure/instructir.py`, `kernelft/infrastructure/neural_edge.py`, `kernelft/infrastructure/reconstruction_planner.py`, `tests/test_neural_edge_bundled.py`.

- **`sha256_file(path: Path) -> str`** ([código](../kernelft/infrastructure/files.py#L25))
  Devuelve `str`. Colabora mediante: `Path`, `digest.hexdigest`, `digest.update`, `hashlib.sha256`, `iter`, `open`.

- **`atomic_write_bytes(path: Path, content: bytes, *, prefix: str='.kernelft-', replace: bool=True) -> None`** ([código](../kernelft/infrastructure/files.py#L33))
  Write next to the target, fsync, then rename. A failure leaves the target untouched. replace=False refuses to overwrite an existing file (exclusive rename on Windows, hard link elsewhere), so two exports can never silently clobber each other. Colabora mediante: `Path`, `handle.fileno`, `handle.flush`, `handle.write`, `os.fdopen`, `os.fsync`, `os.link`, `os.rename`, `os.replace`, `tempfile.mkstemp`, `temporary.unlink`.

- **`read_image(path: Path) -> np.ndarray | None`** ([código](../kernelft/infrastructure/files.py#L59))
  Decode a BGR image from any path, including non-ASCII ones on Windows. cv2.imread passes a narrow string to fopen on Windows and fails for paths such as a folder named 'Imágenes' or a user named 'José'. Reading bytes in Python and decoding in memory avoids that. Returns None for unreadable or over-limit images. ASCII paths keep using cv2.imread: differential testing showed it recovers partial pixels from truncated JPEGs where imdecode returns nothing, and that behaviour is preserved. Devuelve `np.ndarray | None`. Colabora mediante: `cv2.imdecode`, `cv2.imread`, `np.fromfile`, `str`, `text.isascii`.

<a id="archivo-kernelft-infrastructure-gallery-repository-py"></a>

## `kernelft/infrastructure/gallery_repository.py`

[Archivo](../kernelft/infrastructure/gallery_repository.py) · import: `kernelft.infrastructure.gallery_repository`.

Dependencias internas: `kernelft.domain.models`.

Consumido directamente por: `kernelft/ui/qt/app.py`, `tests/test_gallery.py`, `tests/test_infrastructure.py`, `tests/test_product_workflows.py`, `tests/test_qt_gallery.py`.

#### Clase `Base`

Base(s): `DeclarativeBase`. [Código](../kernelft/infrastructure/gallery_repository.py#L13).

#### Clase `GalleryRecord`

Base(s): `Base`. [Código](../kernelft/infrastructure/gallery_repository.py#L17).

Campos/contrato: `id: Mapped[str]`, `display_name: Mapped[str]`, `file_path: Mapped[str]`, `image_format: Mapped[str]`, `display_date: Mapped[datetime]`, `created_at: Mapped[datetime]`, `updated_at: Mapped[datetime]`, `width: Mapped[int]`, `height: Mapped[int]`, `checksum: Mapped[str]`.

#### Clase `SchemaVersion`

Base(s): `Base`. [Código](../kernelft/infrastructure/gallery_repository.py#L32).

Campos/contrato: `id: Mapped[int]`, `version: Mapped[int]`.

#### Clase `GalleryTrash`

Base(s): `Base`. [Código](../kernelft/infrastructure/gallery_repository.py#L39).

Campos/contrato: `item_id: Mapped[str]`.

#### Clase `SqlAlchemyGalleryRepository`

Base(s): `object`. [Código](../kernelft/infrastructure/gallery_repository.py#L44).

- **`SqlAlchemyGalleryRepository.__init__(self, database_path: Path) -> None`** ([código](../kernelft/infrastructure/gallery_repository.py#L45))
  Actualiza estado: `self.engine`. Colabora mediante: `Base.metadata.create_all`, `SchemaVersion`, `Session`, `create_engine`, `database_path.parent.mkdir`, `session.add`, `session.commit`, `session.get`.

- **`SqlAlchemyGalleryRepository._item(record: GalleryRecord) -> GalleryItem`** ([código](../kernelft/infrastructure/gallery_repository.py#L58)) · decoradores: `staticmethod`
  Devuelve `GalleryItem`. Colabora mediante: `GalleryItem`, `ImageFormat`, `Path`.

- **`SqlAlchemyGalleryRepository.add(self, item: GalleryItem) -> GalleryItem`** ([código](../kernelft/infrastructure/gallery_repository.py#L72))
  Devuelve `GalleryItem`. Colabora mediante: `GalleryRecord`, `Session`, `session.add`, `session.commit`, `str`.

- **`SqlAlchemyGalleryRepository.get(self, item_id: str) -> GalleryItem | None`** ([código](../kernelft/infrastructure/gallery_repository.py#L83))
  Devuelve `GalleryItem | None`. Colabora mediante: `Session`, `self._item`, `session.get`.

- **`SqlAlchemyGalleryRepository.find_by_checksum(self, checksum: str) -> GalleryItem | None`** ([código](../kernelft/infrastructure/gallery_repository.py#L88))
  Devuelve `GalleryItem | None`. Colabora mediante: `Session`, `select`, `self._item`, `session.scalar`, `where`.

- **`SqlAlchemyGalleryRepository.query(self, query: GalleryQuery) -> GalleryPage`** ([código](../kernelft/infrastructure/gallery_repository.py#L93))
  Devuelve `GalleryPage`. Colabora mediante: `GalleryPage`, `GalleryRecord.display_date.asc`, `GalleryRecord.display_date.desc`, `GalleryRecord.id.in_`, `GalleryRecord.image_format.in_`, `Session`, `all`, `conditions.append`, `contains`, `count_stmt.where`, `func.count`, `func.lower`, `int`, `limit`, `lower`, `math.ceil`, `max`, `min`, `order_by`, `query.text.strip`, `select`, `select_from`, `self._item`, `session.scalar`, `session.scalars`, `statement.offset`, `statement.where`, `tuple`.

- **`SqlAlchemyGalleryRepository.update_metadata(self, item_id: str, *, display_name: str | None=None, display_date=None, image_format: ImageFormat | None=None, file_path: Path | None=None, checksum: str | None=None) -> GalleryItem`** ([código](../kernelft/infrastructure/gallery_repository.py#L125))
  Puede lanzar explícitamente: `KeyError`, `ValueError`. Devuelve `GalleryItem`. Colabora mediante: `KeyError`, `Session`, `ValueError`, `astimezone`, `datetime.now`, `self._item`, `session.commit`, `session.get`, `session.refresh`, `str`.

- **`SqlAlchemyGalleryRepository.is_trashed(self, item_id: str) -> bool`** ([código](../kernelft/infrastructure/gallery_repository.py#L151))
  Devuelve `bool`. Colabora mediante: `Session`, `session.get`.

- **`SqlAlchemyGalleryRepository.delete_trashed(self, item_id: str) -> None`** ([código](../kernelft/infrastructure/gallery_repository.py#L155))
  Puede lanzar explícitamente: `KeyError`, `ValueError`. Colabora mediante: `KeyError`, `Session`, `ValueError`, `session.commit`, `session.delete`, `session.get`.

- **`SqlAlchemyGalleryRepository.set_trashed(self, item_id: str, trashed: bool) -> GalleryItem`** ([código](../kernelft/infrastructure/gallery_repository.py#L167))
  Puede lanzar explícitamente: `KeyError`. Devuelve `GalleryItem`. Colabora mediante: `GalleryTrash`, `KeyError`, `Session`, `self._item`, `session.add`, `session.commit`, `session.delete`, `session.get`.

<a id="archivo-kernelft-infrastructure-image-processor-py"></a>

## `kernelft/infrastructure/image_processor.py`

[Archivo](../kernelft/infrastructure/image_processor.py) · import: `kernelft.infrastructure.image_processor`.

Dependencias internas: `kernelft.domain.filters`, `kernelft.domain.selections`, `kernelft.infrastructure.files`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/app.py`, `tests/test_document.py`, `tests/test_filter_settings.py`, `tests/test_image_processor.py`, `tests/test_infrastructure.py`, `tests/test_instructir_15.py`, `tests/test_neural_edge.py`, `tests/test_preview_history.py`, `tests/test_processing_baseline.py`, `tests/test_product_workflows.py`, `tests/test_qt_edit_coordinator.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_gallery.py`, `tests/test_qt_history_worker.py`, `tests/test_qt_kernel_editor.py`, `tests/test_qt_neural_background.py`, `tests/test_qt_phase3_regressions.py`, `tests/test_qt_raster_image_view.py`, `tests/test_qt_settings.py`, `tests/test_qt_shell.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_qt_undo_redo.py`, `tests/test_qt_wrapping_layout.py`, `tests/test_qt_zone_selection.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tests/test_security_hardening.py`, `tests/test_shell_status.py`, `tests/test_zone_kernel.py`, `tools/generate_doc_examples.py`, `tools/reconstruction_qwen_qt_smoke.py`, `tools/scharr_candidate.py`, `tools/scharr_reference.py`.

#### Clase `OpenCVImageProcessor`

Base(s): `object`. [Código](../kernelft/infrastructure/image_processor.py#L18).

- **`OpenCVImageProcessor.filter_specs(self) -> tuple[FilterSpec, ...]`** ([código](../kernelft/infrastructure/image_processor.py#L20)) · decoradores: `property`
  Devuelve `tuple[FilterSpec, ...]`.

- **`OpenCVImageProcessor.filter_names(self) -> tuple[str, ...]`** ([código](../kernelft/infrastructure/image_processor.py#L24)) · decoradores: `property`
  Devuelve `tuple[str, ...]`. Colabora mediante: `tuple`.

- **`OpenCVImageProcessor.read(self, path: Path) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L27))
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `read_image`.

- **`OpenCVImageProcessor._bgr(image: np.ndarray) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L34)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `cv2.cvtColor`.

- **`OpenCVImageProcessor._gray(image: np.ndarray) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L44)) · decoradores: `staticmethod`
  Devuelve `np.ndarray`. Colabora mediante: `cv2.cvtColor`.

- **`OpenCVImageProcessor._threshold_gradient(image: np.ndarray, threshold: int) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L48)) · decoradores: `staticmethod`
  Devuelve `np.ndarray`. Colabora mediante: `cv2.convertScaleAbs`, `cv2.cvtColor`, `cv2.threshold`.

- **`OpenCVImageProcessor.apply_filter(self, image: np.ndarray, name: str, parameters: Mapping[str, FilterValue] | None=None) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L54))
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `astype`, `blurred.astype`, `bool`, `copy`, `cv2.Canny`, `cv2.GaussianBlur`, `cv2.Laplacian`, `cv2.Scharr`, `cv2.Sobel`, `cv2.adaptiveThreshold`, `cv2.addWeighted`, `cv2.bilateralFilter`, `cv2.convertScaleAbs`, `cv2.cvtColor`, `cv2.filter2D`, `cv2.getGaborKernel`, `cv2.getRotationMatrix2D`, `cv2.getStructuringElement`, `cv2.magnitude`, `cv2.medianBlur`, `cv2.morphologyEx`, `cv2.warpAffine`, `float`, `gray`, `int`, `max`, `normalize_filter_parameters`, `np.abs`, `np.array`, `np.clip`, `np.finfo`, `np.max`, `np.sum`, `self._bgr`, `self._threshold_gradient`, `source.astype`, `source.copy`, `str`, `sum`.

- **`OpenCVImageProcessor.apply_filter_to_cells(self, image, cells, grid_size, name, parameters: Mapping[str, FilterValue] | None=None)`** ([código](../kernelft/infrastructure/image_processor.py#L188))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ValueError`, `astype`, `image.copy`, `int`, `np.arange`, `np.asarray`, `np.diff`, `np.repeat`, `np.rint`, `np.zeros`, `self._bgr`, `self.apply_filter`.

- **`OpenCVImageProcessor.apply_filter_to_mask(self, image: np.ndarray, mask: PackedMask, name: str, parameters: Mapping[str, FilterValue] | None=None) -> np.ndarray`** ([código](../kernelft/infrastructure/image_processor.py#L216))
  Devuelve `np.ndarray`. Colabora mediante: `astype`, `cv2.resize`, `image.copy`, `mask.to_array`, `selected.any`, `selected.astype`, `self._bgr`, `self.apply_filter`.

- **`OpenCVImageProcessor.apply_tone(self, image, red, green, blue, brightness, contrast)`** ([código](../kernelft/infrastructure/image_processor.py#L238))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `cv2.LUT`, `cv2.merge`, `cv2.split`, `float`, `np.arange`, `np.clip`, `self._bgr`, `tables.append`, `tuple`, `zip`.

- **`OpenCVImageProcessor.apply_kernel(self, image, kernel, intensity, red, green, blue, brightness, contrast)`** ([código](../kernelft/infrastructure/image_processor.py#L247))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ValueError`, `all`, `cv2.addWeighted`, `cv2.filter2D`, `np.asarray`, `np.isfinite`, `self._bgr`, `self.apply_tone`.

<a id="archivo-kernelft-infrastructure-inference-stop-py"></a>

## `kernelft/infrastructure/inference_stop.py`

[Archivo](../kernelft/infrastructure/inference_stop.py) · import: `kernelft.infrastructure.inference_stop`.

Per-run ONNX cancellation token shared by the UI and inference worker.

Consumido directamente por: `kernelft/infrastructure/instructir.py`, `kernelft/infrastructure/neural_edge.py`, `kernelft/ui/qt/controllers/neural_edge_coordinator.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `tests/test_instructir_15.py`.

#### Clase `InferenceStop`

Base(s): `Event`. [Código](../kernelft/infrastructure/inference_stop.py#L7).

- **`InferenceStop.__init__(self) -> None`** ([código](../kernelft/infrastructure/inference_stop.py#L8))
  Actualiza estado: `self._lock`, `self._run_options`. Colabora mediante: `Lock`, `__init__`, `super`.

- **`InferenceStop.run_options(self)`** ([código](../kernelft/infrastructure/inference_stop.py#L13))
  Create options once; a prior stop also terminates a pending run. Actualiza estado: `self._run_options`, `self._run_options.terminate`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ort.RunOptions`, `self.is_set`.

- **`InferenceStop.set(self) -> None`** ([código](../kernelft/infrastructure/inference_stop.py#L24))
  Actualiza estado: `self._run_options.terminate`. Colabora mediante: `set`, `super`.

<a id="archivo-kernelft-infrastructure-instructir-py"></a>

## `kernelft/infrastructure/instructir.py`

[Archivo](../kernelft/infrastructure/instructir.py) · import: `kernelft.infrastructure.instructir`.

Bundled, pinned InstructIR-7D CPU inference; no network or model download.

Datos/constantes del módulo: `ARTIFACTS`, `MAX_PIXELS`, `TOKEN_LIMITS`, `_sha256`, `BUNDLED_DIR`.

Dependencias internas: `kernelft.infrastructure.files`, `kernelft.infrastructure.inference_stop`, `kernelft.infrastructure.instructir_wordpiece`.

Consumido directamente por: `kernelft/application/reconstruction_pipeline.py`, `kernelft/infrastructure/reconstruction_planner.py`, `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `tests/test_installer_components.py`, `tests/test_instructir_15.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tools/reconstruction_qwen_smoke.py`.

#### Clase `ReconstructionCancelled`

Base(s): `Exception`. [Código](../kernelft/infrastructure/instructir.py#L27).

The result was discarded after a user cancellation.

#### Clase `InstructIRFiles`

Base(s): `object`. [Código](../kernelft/infrastructure/instructir.py#L37).

Campos/contrato: `visual: Path`, `language: Path`, `tokenizer: Path`, `head: Path`.

- **`InstructIRFiles.bundled(cls) -> 'InstructIRFiles'`** ([código](../kernelft/infrastructure/instructir.py#L44)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `FileNotFoundError`. Devuelve `'InstructIRFiles'`. Colabora mediante: `FileNotFoundError`, `cls.from_directory`, `is_file`.

- **`InstructIRFiles.from_directory(cls, directory: Path) -> 'InstructIRFiles'`** ([código](../kernelft/infrastructure/instructir.py#L52)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `'InstructIRFiles'`. Colabora mediante: `ValueError`, `cls`, `directory.resolve`, `root.is_dir`, `visual.is_file`.

- **`InstructIRFiles.verify(self) -> None`** ([código](../kernelft/infrastructure/instructir.py#L63))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `_sha256`, `path.is_file`, `path.is_symlink`.

#### Clase `InstructIRRuntime`

Base(s): `object`. [Código](../kernelft/infrastructure/instructir.py#L71).

The Space's BGE → trained projection → visual decoder, on CPU FP32.

- **`InstructIRRuntime.__init__(self, files: InstructIRFiles, *, threads: int=6)`** ([código](../kernelft/infrastructure/instructir.py#L74))
  Actualiza estado: `self.bias`, `self.files`, `self.language`, `self.tokenizer`, `self.visual`, `self.weight`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `BertWordPiece`, `ValueError`, `copy`, `files.verify`, `min`, `np.load`, `ort.InferenceSession`, `ort.SessionOptions`, `os.cpu_count`, `self.visual.get_inputs`, `str`.

- **`InstructIRRuntime.token_ids(self, prompt: str, token_limit: int=200) -> np.ndarray`** ([código](../kernelft/infrastructure/instructir.py#L105))
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `isinstance`, `len`, `np.asarray`, `prompt.strip`, `self.tokenizer.encode`.

- **`InstructIRRuntime._run(session, feed: dict, cancel: Event | None)`** ([código](../kernelft/infrastructure/instructir.py#L116)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `ReconstructionCancelled`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ReconstructionCancelled`, `cancel.is_set`, `cancel.run_options`, `isinstance`, `session.run`.

- **`InstructIRRuntime.embed(self, prompt: str, *, token_limit: int=200, cancel: Event | None=None) -> np.ndarray`** ([código](../kernelft/infrastructure/instructir.py#L127))
  Devuelve `np.ndarray`. Colabora mediante: `mask.sum`, `np.ascontiguousarray`, `np.linalg.norm`, `np.maximum`, `np.ones_like`, `np.zeros_like`, `projected.astype`, `self._run`, `self.language.get_inputs`, `self.token_ids`, `sum`.

- **`InstructIRRuntime.restore(self, bgr: np.ndarray, prompt: str, *, cancel: Event | None=None, token_limit: int=200) -> tuple[np.ndarray, dict[str, float]]`** ([código](../kernelft/infrastructure/instructir.py#L142))
  Puede lanzar explícitamente: `ReconstructionCancelled`, `ValueError`. Devuelve `tuple[np.ndarray, dict[str, float]]`. Colabora mediante: `ReconstructionCancelled`, `ValueError`, `all`, `astype`, `cancel.is_set`, `min`, `np.ascontiguousarray`, `np.clip`, `np.isfinite`, `np.rint`, `self._run`, `self.embed`, `time.perf_counter`, `transpose`.

<a id="archivo-kernelft-infrastructure-instructir-wordpiece-py"></a>

## `kernelft/infrastructure/instructir_wordpiece.py`

[Archivo](../kernelft/infrastructure/instructir_wordpiece.py) · import: `kernelft.infrastructure.instructir_wordpiece`.

Pure-Python BERT WordPiece reader for the pinned BGE tokenizer.json. It avoids adding a binary tokenizer dependency to the Kernelft runtime. Golden cases are checked against Hugging Face tokenizers in the research env.

Consumido directamente por: `kernelft/infrastructure/instructir.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_instructir_15.py`.

- **`_is_punctuation(char: str) -> bool`** ([código](../kernelft/infrastructure/instructir_wordpiece.py#L13))
  Devuelve `bool`. Colabora mediante: `ord`, `startswith`, `unicodedata.category`.

- **`_is_chinese(char: str) -> bool`** ([código](../kernelft/infrastructure/instructir_wordpiece.py#L19))
  Devuelve `bool`. Colabora mediante: `ord`.

#### Clase `BertWordPiece`

Base(s): `object`. [Código](../kernelft/infrastructure/instructir_wordpiece.py#L27).

- **`BertWordPiece.__init__(self, tokenizer_path: Path)`** ([código](../kernelft/infrastructure/instructir_wordpiece.py#L28))
  Actualiza estado: `self.cls`, `self.lowercase`, `self.max_chars`, `self.sep`, `self.strip_accents`, `self.unknown`, `self.vocab`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `json.loads`, `tokenizer_path.read_text`.

- **`BertWordPiece.encode(self, text: str) -> list[int]`** ([código](../kernelft/infrastructure/instructir_wordpiece.py#L45))
  Devuelve `list[int]`. Colabora mediante: `_is_chinese`, `_is_punctuation`, `category.startswith`, `char.isspace`, `cleaned.append`, `cleaned.extend`, `ids.append`, `ids.extend`, `join`, `len`, `max`, `normalized.lower`, `pieces.append`, `range`, `unicodedata.category`, `unicodedata.normalize`, `word.append`, `words.append`.

<a id="archivo-kernelft-infrastructure-neural-edge-py"></a>

## `kernelft/infrastructure/neural_edge.py`

[Archivo](../kernelft/infrastructure/neural_edge.py) · import: `kernelft.infrastructure.neural_edge`.

Validated ONNX runtime and deterministic RGB edge composition.

Datos/constantes del módulo: `PREPROCESSING_ID`, `PREPROCESSING_V2_ID`, `PREPROCESSING_RGB_ID`, `_GUIDED_CHANNELS`, `INPUT_CHANNELS`, `NO_MODEL_MESSAGE`, `POSTPROCESSING_ID`, `_V2_GUIDES`, `PREPROCESSORS`, `ProgressCallback`, `__all__`.

Dependencias internas: `kernelft.domain.neural_edge`, `kernelft.domain.protocols`, `kernelft.infrastructure.files`, `kernelft.infrastructure.inference_stop`, `kernelft.infrastructure.resource_budget`.

Consumido directamente por: `kernelft/infrastructure/bundled_model.py`, `kernelft/ui/qt/app.py`, `kernelft/ui/qt/controllers/neural_edge_coordinator.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/views/settings_view.py`, `packaging/prepare.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_installer_components.py`, `tests/test_neural_edge.py`, `tests/test_neural_edge_bundled.py`, `tests/test_security_hardening.py`, `tools/neural_edge_refinement_study.py`.

#### Clase `NeuralEdgeError`

Base(s): `RuntimeError`. [Código](../kernelft/infrastructure/neural_edge.py#L40).

Controlled product-facing inference or artifact error.

#### Clase `NeuralEdgeCancelled`

Base(s): `NeuralEdgeError`. [Código](../kernelft/infrastructure/neural_edge.py#L44).

#### Clase `NeuralEdgeModelContract`

Base(s): `object`. [Código](../kernelft/infrastructure/neural_edge.py#L49).

Campos/contrato: `format_version: int`, `model_id: str`, `version: str`, `profile: str`, `model_sha256: str`, `input_name: str`, `output_name: str`, `input_channels: tuple[str, ...]`, `color: str`, `layout: str`, `value_range: tuple[float, float]`, `stride: int`, `training_patch: int`, `recommended_tile: int`, `overlap: int`, `preprocessing_id: str`, `postprocessing_id: str`, `default_detail: float`, `default_threshold: float`, `default_width: int`, `support_threshold: float`, `parameters: int`, `presets: tuple[tuple[str, float, float], ...]`.

- **`NeuralEdgeModelContract.from_mapping(cls, payload: dict[str, object]) -> 'NeuralEdgeModelContract'`** ([código](../kernelft/infrastructure/neural_edge.py#L77)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `'NeuralEdgeModelContract'`. Colabora mediante: `NeuralEdgeError`, `cls._from_mapping`.

- **`NeuralEdgeModelContract._from_mapping(cls, payload: dict[str, object]) -> 'NeuralEdgeModelContract'`** ([código](../kernelft/infrastructure/neural_edge.py#L88)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `'NeuralEdgeModelContract'`. Colabora mediante: `NeuralEdgeError`, `_parse_presets`, `cls`, `contract.validate`, `defaults.get`, `float`, `int`, `isinstance`, `lower`, `payload.get`, `str`, `strip`, `tuple`.

- **`NeuralEdgeModelContract.read(cls, path: Path) -> 'NeuralEdgeModelContract'`** ([código](../kernelft/infrastructure/neural_edge.py#L123)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `'NeuralEdgeModelContract'`. Colabora mediante: `NeuralEdgeError`, `cls.from_mapping`, `isinstance`, `json.loads`, `path.read_text`.

- **`NeuralEdgeModelContract.validate(self) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L132))
  Puede lanzar explícitamente: `NeuralEdgeError`. Colabora mediante: `NeuralEdgeError`, `NeuralEdgeParameters`, `NeuralEdgeParameters.refined`, `any`, `len`.

- **`NeuralEdgeModelContract.preset_table(self) -> dict[str, tuple[float, float]] | None`** ([código](../kernelft/infrastructure/neural_edge.py#L171)) · decoradores: `property`
  Devuelve `dict[str, tuple[float, float]] | None`.

- **`NeuralEdgeModelContract.to_mapping(self) -> dict[str, object]`** ([código](../kernelft/infrastructure/neural_edge.py#L174))
  Devuelve `dict[str, object]`. Colabora mediante: `asdict`, `payload.pop`.

- **`_parse_presets(value: object) -> tuple[tuple[str, float, float], ...]`** ([código](../kernelft/infrastructure/neural_edge.py#L188))
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `tuple[tuple[str, float, float], ...]`. Colabora mediante: `NeuralEdgeError`, `float`, `isinstance`, `len`, `parsed.append`, `sorted`, `str`, `tuple`, `value.items`.

#### Clase `InstalledNeuralEdgeModel`

Base(s): `object`. [Código](../kernelft/infrastructure/neural_edge.py#L202).

Campos/contrato: `directory: Path`, `model_path: Path`, `contract_path: Path`, `sha256: str`, `contract: NeuralEdgeModelContract`.

#### Clase `NeuralEdgeModelManager`

Base(s): `object`. [Código](../kernelft/infrastructure/neural_edge.py#L212).

Install artifacts atomically and address them by immutable content hash.

- **`NeuralEdgeModelManager.__init__(self, root: Path, *, maximum_bytes: int=1000000000, validate_onnx: bool=True) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L215))
  Actualiza estado: `self.maximum_bytes`, `self.root`, `self.validate_onnx`.

- **`NeuralEdgeModelManager._validate_onnx_graph(model_path: Path, contract: NeuralEdgeModelContract) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L227)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `NeuralEdgeError`. Colabora mediante: `NeuralEdgeError`, `any`, `len`, `onnx.checker.check_model`, `onnx.load`, `str`, `versions.get`.

- **`NeuralEdgeModelManager.install(self, model_path: Path, contract_path: Path | None=None) -> InstalledNeuralEdgeModel`** ([código](../kernelft/infrastructure/neural_edge.py#L271))
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `InstalledNeuralEdgeModel`. Colabora mediante: `InstalledNeuralEdgeModel`, `NeuralEdgeError`, `NeuralEdgeModelContract.read`, `Path`, `candidate_contract.is_file`, `contract.to_mapping`, `destination.exists`, `json.dumps`, `model_path.is_file`, `model_path.resolve`, `model_path.stat`, `model_path.suffix.lower`, `model_path.with_suffix`, `os.replace`, `self._validate_onnx_graph`, `self.resolve`, `self.root.mkdir`, `sha256_file`, `shutil.copy2`, `shutil.rmtree`, `sibling.is_file`, `tempfile.mkdtemp`, `write_text`.

- **`NeuralEdgeModelManager.resolve(self, digest: str) -> InstalledNeuralEdgeModel`** ([código](../kernelft/infrastructure/neural_edge.py#L311))
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `InstalledNeuralEdgeModel`. Colabora mediante: `InstalledNeuralEdgeModel`, `NeuralEdgeError`, `NeuralEdgeModelContract.read`, `any`, `contract_path.is_file`, `digest.strip`, `len`, `lower`, `model_path.is_file`, `sha256_file`.

- **`NeuralEdgeModelManager.managed_default_sha256(self) -> str | None`** ([código](../kernelft/infrastructure/neural_edge.py#L328))
  Devuelve `str | None`. Colabora mediante: `json.loads`, `marker.is_file`, `marker.read_text`, `self.resolve`, `str`.

- **`NeuralEdgeModelManager.set_managed_default(self, digest: str) -> InstalledNeuralEdgeModel`** ([código](../kernelft/infrastructure/neural_edge.py#L340))
  Devuelve `InstalledNeuralEdgeModel`. Colabora mediante: `json.dumps`, `os.replace`, `self.resolve`, `self.root.mkdir`, `temporary.write_text`.

- **`_normalized(response: np.ndarray) -> np.ndarray`** ([código](../kernelft/infrastructure/neural_edge.py#L352))
  Devuelve `np.ndarray`. Colabora mediante: `astype`, `float`, `max`, `np.asarray`, `np.clip`, `np.percentile`.

- **`build_rgb_guidance(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]`** ([código](../kernelft/infrastructure/neural_edge.py#L358))
  Return six-channel RGB/guidance input and the fused classical support base. Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `tuple[np.ndarray, np.ndarray]`. Colabora mediante: `NeuralEdgeError`, `_normalized`, `astype`, `cv2.Laplacian`, `cv2.cvtColor`, `cv2.split`, `guidance.max`, `np.ascontiguousarray`, `np.concatenate`, `np.sqrt`, `np.square`, `np.stack`, `np.sum`, `transpose`, `vector_gradient`.

- **`build_rgb_guidance.<local>.vector_gradient(operator: Callable[..., np.ndarray], kernel: int | None=None) -> np.ndarray`** ([código](../kernelft/infrastructure/neural_edge.py#L364))
  Devuelve `np.ndarray`. Colabora mediante: `cv2.split`, `np.maximum`, `np.sqrt`, `np.sum`, `operator`, `values.append`.

- **`_v2_response(rgb: np.ndarray, operator: str, sigma: float, size: int, ksize: int, scale: float) -> np.ndarray`** ([código](../kernelft/infrastructure/neural_edge.py#L391))
  Devuelve `np.ndarray`. Colabora mediante: `cv2.GaussianBlur`, `cv2.Laplacian`, `derivative`, `mean`, `np.maximum`, `np.sqrt`, `np.square`.

- **`_v2_gains() -> tuple[float, ...]`** ([código](../kernelft/infrastructure/neural_edge.py#L403))
  Fixed unit-step normalization, never estimated from the user's image. Devuelve `tuple[float, ...]`. Colabora mediante: `_v2_response`, `float`, `max`, `np.zeros`, `tuple`.

- **`build_rgb_guidance_v2(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]`** ([código](../kernelft/infrastructure/neural_edge.py#L413))
  Six-channel input of the Unión 512 model and its max-guide support base. Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `tuple[np.ndarray, np.ndarray]`. Colabora mediante: `NeuralEdgeError`, `_v2_gains`, `_v2_response`, `astype`, `cv2.cvtColor`, `guidance.max`, `np.ascontiguousarray`, `np.clip`, `np.concatenate`, `np.stack`, `transpose`, `zip`.

- **`build_rgb(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]`** ([código](../kernelft/infrastructure/neural_edge.py#L427))
  Three-channel PiDi-Edge input; without guides the classical support is empty. Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `tuple[np.ndarray, np.ndarray]`. Colabora mediante: `NeuralEdgeError`, `astype`, `np.ascontiguousarray`, `np.zeros`, `transpose`.

- **`compose_rgb_edges(image_bgr: ImageArray, probability: np.ndarray, support_base: np.ndarray, parameters: NeuralEdgeParameters, *, support_threshold: float) -> ImageArray`** ([código](../kernelft/infrastructure/neural_edge.py#L442))
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `ImageArray`. Colabora mediante: `NeuralEdgeError`, `all`, `cv2.dilate`, `mask.astype`, `np.clip`, `np.isfinite`, `np.ones`, `np.zeros_like`, `probability.astype`, `refined_edge_mask`, `support.astype`, `support_base.astype`.

- **`refined_edge_mask(image: ImageArray, probability: np.ndarray, support: np.ndarray, parameters: NeuralEdgeParameters) -> np.ndarray`** ([código](../kernelft/infrastructure/neural_edge.py#L476))
  Frozen calibrated v2: colour-vector NMS, hysteresis, no component pruning. Devuelve `np.ndarray`. Colabora mediante: `cv2.GaussianBlur`, `cv2.Sobel`, `cv2.connectedComponents`, `cv2.dilate`, `cv2.getStructuringElement`, `cv2.remap`, `image.astype`, `mask.astype`, `np.arctan2`, `np.cos`, `np.indices`, `np.sin`, `np.unique`, `np.where`, `np.zeros`, `sum`, `weak.astype`.

#### Clase `_InferenceSession`

Base(s): `Protocol`. [Código](../kernelft/infrastructure/neural_edge.py#L502).

- **`_InferenceSession.run(self, output_names: list[str], feeds: dict[str, np.ndarray]) -> list[np.ndarray]`** ([código](../kernelft/infrastructure/neural_edge.py#L503))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `OnnxNeuralEdgeRuntime`

Base(s): `object`. [Código](../kernelft/infrastructure/neural_edge.py#L509).

Lazy CPU ONNX inference with deterministic tiling and probability caching.

- **`OnnxNeuralEdgeRuntime.__init__(self, manager: NeuralEdgeModelManager, *, model_sha256: str | None=None, threads: int=0, tile_size: int=0, session_factory: Callable[[Path, int], _InferenceSession] | None=None, cache_entries: int=3, cache_bytes: int=128 * 1024 * 1024, session_entries: int=2) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L512))
  Actualiza estado: `self._active_model_sha256`, `self._cache`, `self._cache_bytes`, `self._cache_entries`, `self._contracts`, `self._lock`, `self._session_entries`, `self._session_factory`, `self._sessions`, `self.manager`, `self.threads`, `self.tile_size`. Colabora mediante: `OrderedDict`, `RLock`, `int`, `max`.

- **`OnnxNeuralEdgeRuntime.active_model_sha256(self) -> str | None`** ([código](../kernelft/infrastructure/neural_edge.py#L539)) · decoradores: `property`
  Devuelve `str | None`.

- **`OnnxNeuralEdgeRuntime.activate(self, digest: str | None) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L542))
  Actualiza estado: `self._active_model_sha256`. Colabora mediante: `self.manager.resolve`.

- **`OnnxNeuralEdgeRuntime.configure(self, *, threads: int, tile_size: int) -> None`** ([código](../kernelft/infrastructure/neural_edge.py#L547))
  Actualiza estado: `self.threads`, `self.tile_size`. Colabora mediante: `int`, `max`, `self._sessions.clear`.

- **`OnnxNeuralEdgeRuntime.status(self) -> tuple[bool, str]`** ([código](../kernelft/infrastructure/neural_edge.py#L557))
  Devuelve `tuple[bool, str]`. Colabora mediante: `self._session`, `self.manager.resolve`, `str`, `upper`.

- **`OnnxNeuralEdgeRuntime.prepare(self, digest: str | None, *, threads: int, tile_size: int) -> tuple[bool, str]`** ([código](../kernelft/infrastructure/neural_edge.py#L570))
  Validate and warm a selected model once; call from a serialized worker. UI readiness is cached by its coordinator, never used to bypass the model integrity validation performed by probability() before inference. Actualiza estado: `self._active_model_sha256`. Devuelve `tuple[bool, str]`. Colabora mediante: `self._session`, `self.configure`, `self.manager.resolve`.

- **`OnnxNeuralEdgeRuntime.preprocessing_id(self, digest: str) -> str`** ([código](../kernelft/infrastructure/neural_edge.py#L586))
  Devuelve `str`. Colabora mediante: `self._contracts.get`.

- **`OnnxNeuralEdgeRuntime.preset_table(self, digest: str) -> dict[str, tuple[float, float]] | None`** ([código](../kernelft/infrastructure/neural_edge.py#L590))
  Devuelve `dict[str, tuple[float, float]] | None`. Colabora mediante: `self._contracts.get`.

- **`OnnxNeuralEdgeRuntime._create_session(model_path: Path, threads: int) -> _InferenceSession`** ([código](../kernelft/infrastructure/neural_edge.py#L595)) · decoradores: `staticmethod`
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `_InferenceSession`. Colabora mediante: `NeuralEdgeError`, `inference_threads`, `ort.InferenceSession`, `ort.SessionOptions`, `str`.

- **`OnnxNeuralEdgeRuntime._session(self, installed: InstalledNeuralEdgeModel) -> _InferenceSession`** ([código](../kernelft/infrastructure/neural_edge.py#L614))
  Puede lanzar explícitamente: `NeuralEdgeError`. Devuelve `_InferenceSession`. Colabora mediante: `NeuralEdgeError`, `hasattr`, `len`, `self._session_factory`, `self._sessions.get`, `self._sessions.move_to_end`, `self._sessions.popitem`, `session.get_inputs`, `session.get_outputs`.

- **`OnnxNeuralEdgeRuntime._positions(length: int, tile: int, overlap: int) -> list[int]`** ([código](../kernelft/infrastructure/neural_edge.py#L638)) · decoradores: `staticmethod`
  Devuelve `list[int]`. Colabora mediante: `list`, `max`, `range`, `values.append`.

- **`OnnxNeuralEdgeRuntime._infer_probability(self, features: np.ndarray, installed: InstalledNeuralEdgeModel, *, preview: bool, cancel_event: Event | None, progress: ProgressCallback | None, tile_size: int=0) -> np.ndarray`** ([código](../kernelft/infrastructure/neural_edge.py#L647))
  Puede lanzar explícitamente: `NeuralEdgeCancelled`, `NeuralEdgeError`. Devuelve `np.ndarray`. Colabora mediante: `NeuralEdgeCancelled`, `NeuralEdgeError`, `astype`, `cancel_event.is_set`, `cancel_event.run_options`, `isinstance`, `len`, `max`, `np.asarray`, `np.ascontiguousarray`, `np.hanning`, `np.maximum`, `np.outer`, `np.pad`, `np.zeros`, `np.zeros_like`, `progress`, `self._positions`, `self._session`, `session.run`.

- **`OnnxNeuralEdgeRuntime.probability(self, image: ImageArray, *, model_sha256: str | None=None, preview: bool=False, cancel_event: Event | None=None, progress: ProgressCallback | None=None, tile_size: int=0) -> tuple[np.ndarray, np.ndarray, NeuralEdgeModelContract]`** ([código](../kernelft/infrastructure/neural_edge.py#L716))
  Puede lanzar explícitamente: `NeuralEdgeCancelled`, `NeuralEdgeError`. Devuelve `tuple[np.ndarray, np.ndarray, NeuralEdgeModelContract]`. Colabora mediante: `NeuralEdgeCancelled`, `NeuralEdgeError`, `cancel_event.is_set`, `hashlib.sha256`, `hexdigest`, `len`, `memoryview`, `np.ascontiguousarray`, `probability.copy`, `self._cache.get`, `self._cache.move_to_end`, `self._cache.pop`, `self._cache.popitem`, `self._cache.values`, `self._infer_probability`, `self.manager.resolve`, `sum`, `support.copy`.

- **`OnnxNeuralEdgeRuntime.process(self, image: ImageArray, parameters: NeuralEdgeParameters, *, model_sha256: str | None=None, preview: bool=False, cancel_event: Event | None=None, progress: ProgressCallback | None=None) -> ImageArray`** ([código](../kernelft/infrastructure/neural_edge.py#L760))
  Puede lanzar explícitamente: `NeuralEdgeCancelled`. Devuelve `ImageArray`. Colabora mediante: `NeuralEdgeCancelled`, `cancel_event.is_set`, `compose_rgb_edges`, `self.probability`.

<a id="archivo-kernelft-infrastructure-paths-py"></a>

## `kernelft/infrastructure/paths.py`

[Archivo](../kernelft/infrastructure/paths.py) · import: `kernelft.infrastructure.paths`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/app.py`, `packaging/launcher.py`, `tests/test_infrastructure.py`, `tests/test_installer_components.py`, `tests/test_release_15.py`.

#### Clase `AppPaths`

Base(s): `object`. [Código](../kernelft/infrastructure/paths.py#L10).

Campos/contrato: `data_root: Path`, `gallery_dir: Path`, `database_dir: Path`, `config_dir: Path`, `cache_dir: Path`, `models_dir: Path`.

- **`AppPaths.create(cls) -> 'AppPaths'`** ([código](../kernelft/infrastructure/paths.py#L19)) · decoradores: `classmethod`
  Devuelve `'AppPaths'`. Colabora mediante: `Path`, `cls`, `directory.mkdir`, `user_cache_dir`, `user_data_dir`.

<a id="archivo-kernelft-infrastructure-preview-cache-py"></a>

## `kernelft/infrastructure/preview_cache.py`

[Archivo](../kernelft/infrastructure/preview_cache.py) · import: `kernelft.infrastructure.preview_cache`.

Worker-side gallery thumbnails with a byte-bounded LRU cache.

Consumido directamente por: `kernelft/ui/qt/controllers/gallery_coordinator.py`, `tests/test_preview_cache.py`.

#### Clase `PreviewCache`

Base(s): `object`. [Código](../kernelft/infrastructure/preview_cache.py#L9).

- **`PreviewCache.__init__(self, max_bytes=64 * 1024 * 1024, max_side=1024, max_entries=128)`** ([código](../kernelft/infrastructure/preview_cache.py#L10))
  Actualiza estado: `self._closed`, `self._entries`, `self._lock`, `self.bytes_used`, `self.max_bytes`, `self.max_entries`, `self.max_side`. Colabora mediante: `Lock`, `OrderedDict`, `int`, `max`.

- **`PreviewCache.read(self, path, reader)`** ([código](../kernelft/infrastructure/preview_cache.py#L19))
  Actualiza estado: `self.bytes_used`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `cv2.resize`, `image.setflags`, `len`, `list`, `max`, `path.resolve`, `path.stat`, `reader`, `round`, `self._entries.move_to_end`, `self._entries.pop`, `self._entries.popitem`, `str`.

- **`PreviewCache.clear(self)`** ([código](../kernelft/infrastructure/preview_cache.py#L52))
  Actualiza estado: `self.bytes_used`. Colabora mediante: `self._entries.clear`.

- **`PreviewCache.close(self)`** ([código](../kernelft/infrastructure/preview_cache.py#L57))
  Actualiza estado: `self._closed`, `self.bytes_used`. Colabora mediante: `self._entries.clear`.

<a id="archivo-kernelft-infrastructure-reconstruction-planner-py"></a>

## `kernelft/infrastructure/reconstruction_planner.py`

[Archivo](../kernelft/infrastructure/reconstruction_planner.py) · import: `kernelft.infrastructure.reconstruction_planner`.

Local, opt-in Qwen3-8B planner for ordered InstructIR restoration. The GGUF and llama.cpp executable are staged beside the application. A private loopback server remains loaded across prompts and is stopped with the app.

Datos/constantes del módulo: `MODEL_NAME`, `MODEL_SHA256`, `SERVER_SHA256`, `RUNTIME_MANIFEST_SHA256`, `SCHEMA`, `SYSTEM`, `_hash`, `BUNDLED_DIR`, `_CHAT_MARKERS`.

Dependencias internas: `kernelft.application.reconstruction_plan_guard`, `kernelft.infrastructure.files`, `kernelft.infrastructure.instructir`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_installer_components.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tests/test_security_hardening.py`, `tools/reconstruction_qwen_smoke.py`, `tools/stage_reconstruction_planner.py`.

#### Clase `PlannerFiles`

Base(s): `object`. [Código](../kernelft/infrastructure/reconstruction_planner.py#L63).

Campos/contrato: `model: Path`, `executable: Path`.

- **`PlannerFiles.bundled(cls) -> 'PlannerFiles'`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L68)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `FileNotFoundError`. Devuelve `'PlannerFiles'`. Colabora mediante: `FileNotFoundError`, `cls`, `is_file`.

- **`PlannerFiles.verify(self) -> None`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L75))
  Puede lanzar explícitamente: `FileNotFoundError`, `ValueError`. Colabora mediante: `FileNotFoundError`, `Path`, `ValueError`, `_hash`, `hashlib.sha256`, `hexdigest`, `json.loads`, `manifest.items`, `manifest_path.is_file`, `manifest_path.is_symlink`, `manifest_path.read_bytes`, `name.endswith`, `path.is_file`, `path.is_symlink`, `self.model.stat`.

- **`user_turn(request: str) -> str`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L102))
  One ChatML user turn. Chat-control markers typed in the request are removed so the request cannot close its own turn and inject system/assistant text (fuzzed). Devuelve `str`. Colabora mediante: `any`, `cleaned.replace`.

#### Clase `QwenPlanner`

Base(s): `object`. [Código](../kernelft/infrastructure/reconstruction_planner.py#L112).

- **`QwenPlanner.__init__(self, files: PlannerFiles, *, threads: int=6)`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L113))
  Actualiza estado: `self.files`, `self.key`, `self.port`, `self.process`, `self.threads`. Colabora mediante: `files.verify`, `max`, `min`, `os.cpu_count`, `secrets.token_urlsafe`.

- **`QwenPlanner._url(self, endpoint: str) -> str`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L121))
  Devuelve `str`. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción.

- **`QwenPlanner.start(self, cancel: Event | None=None) -> None`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L125))
  Actualiza estado: `self.port`, `self.process`. Puede lanzar explícitamente: `ReconstructionCancelled`, `RuntimeError`, `TimeoutError`. Colabora mediante: `ReconstructionCancelled`, `Request`, `RuntimeError`, `TimeoutError`, `cancel.is_set`, `get`, `json.load`, `self._url`, `self.close`, `self.process.poll`, `sock.bind`, `sock.getsockname`, `socket.socket`, `str`, `subprocess.Popen`, `time.monotonic`, `time.sleep`, `urlopen`.

- **`QwenPlanner._complete(self, prompt: str, cancel: Event | None) -> dict`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L162))
  Puede lanzar explícitamente: `ReconstructionCancelled`. Devuelve `dict`. Colabora mediante: `ReconstructionCancelled`, `Request`, `cancel.is_set`, `encode`, `json.dumps`, `json.load`, `json.loads`, `self._url`, `urlopen`.

- **`QwenPlanner.plan(self, request: str, *, cancel: Event | None=None) -> tuple[dict, float]`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L181))
  Puede lanzar explícitamente: `ValueError`. Devuelve `tuple[dict, float]`. Colabora mediante: `ValueError`, `get`, `json.dumps`, `review_candidate`, `self._complete`, `self.start`, `time.perf_counter`, `user_turn`.

- **`QwenPlanner.close(self) -> None`** ([código](../kernelft/infrastructure/reconstruction_planner.py#L205))
  Colabora mediante: `process.kill`, `process.poll`, `process.terminate`, `process.wait`.

<a id="archivo-kernelft-infrastructure-release-diagnostics-py"></a>

## `kernelft/infrastructure/release_diagnostics.py`

[Archivo](../kernelft/infrastructure/release_diagnostics.py) · import: `kernelft.infrastructure.release_diagnostics`.

Opt-in installed-runtime smoke diagnostic using synthetic data only.

Dependencias internas: `kernelft`, `kernelft.application.reconstruction_pipeline`, `kernelft.domain.filters`, `kernelft.domain.models`, `kernelft.domain.neural_edge`, `kernelft.infrastructure`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.paths`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.ui.qt.app`, `kernelft.ui.qt.views.updates_dialog`.

Consumido directamente por: `packaging/launcher.py`.

- **`self_test(output_name: str) -> int`** ([código](../kernelft/infrastructure/release_diagnostics.py#L8))
  Puede lanzar explícitamente: `RuntimeError`. Devuelve `int`. Colabora mediante: `AppPaths`, `GalleryQuery`, `InstructIRFiles.bundled`, `InstructIRRuntime`, `NeuralEdgeParameters.refined`, `OpenCVImageProcessor`, `Path`, `PlannerFiles.bundled`, `QwenPlanner`, `RuntimeError`, `SaveGalleryRequest`, `UpdatesDialog`, `_build_runtime_services`, `app.processEvents`, `astimezone`, `copy`, `create_application`, `create_main_window`, `datetime.now`, `dialog.check_updates.isEnabled`, `dialog.close`, `dialog.notes.toPlainText`, `execute_plan`, `gallery.page`, `gallery.repository.engine.dispose`, `gallery.save`, `integers`, `is_file`, `json.dumps`, `len`, `list`, `manager.managed_default_sha256`, `np.array_equal`, `np.random.default_rng`, `os.environ.get`, `output.parent.mkdir`, `output.write_text`, `path.mkdir`, `planner.close`, `planner.plan`, `processor.apply_filter`, `reconstruction.restore`, `resolve`, `result.update`, `runtime.prepare`, `runtime.process`, `set`, `tempfile.TemporaryDirectory`, `traceback.format_exc`, `window._show_page`, `window.close`, `window.show`.

<a id="archivo-kernelft-infrastructure-resource-budget-py"></a>

## `kernelft/infrastructure/resource_budget.py`

[Archivo](../kernelft/infrastructure/resource_budget.py) · import: `kernelft.infrastructure.resource_budget`.

Optional native pool thread ceiling; set before application startup.

Consumido directamente por: `kernelft/infrastructure/neural_edge.py`, `kernelft/ui/qt/app.py`, `tests/test_preview_cache.py`.

- **`cpu_thread_limit()`** ([código](../kernelft/infrastructure/resource_budget.py#L6))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ValueError`, `int`, `min`, `os.cpu_count`, `os.environ.get`, `strip`.

- **`inference_threads(requested)`** ([código](../kernelft/infrastructure/resource_budget.py#L19))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `cpu_thread_limit`, `min`.

- **`configure_native_cpu()`** ([código](../kernelft/infrastructure/resource_budget.py#L26))
  Colabora mediante: `cpu_thread_limit`, `cv2.setNumThreads`.

<a id="archivo-kernelft-infrastructure-settings-py"></a>

## `kernelft/infrastructure/settings.py`

[Archivo](../kernelft/infrastructure/settings.py) · import: `kernelft.infrastructure.settings`.

Dependencias internas: `kernelft.domain.models`.

Consumido directamente por: `kernelft/ui/qt/app.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_filter_settings.py`, `tests/test_gallery.py`, `tests/test_infrastructure.py`, `tests/test_product_workflows.py`, `tests/test_qt_gallery.py`, `tests/test_qt_settings.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_release_15.py`, `tests/test_security_hardening.py`.

- **`_mapping(value: object) -> dict[str, object]`** ([código](../kernelft/infrastructure/settings.py#L21))
  Devuelve `dict[str, object]`. Colabora mediante: `dict`, `isinstance`.

- **`_integer(value: object, default: int) -> int`** ([código](../kernelft/infrastructure/settings.py#L25))
  Devuelve `int`. Colabora mediante: `int`.

- **`_disabled_names(value: object) -> tuple[str, ...]`** ([código](../kernelft/infrastructure/settings.py#L32))
  Devuelve `tuple[str, ...]`. Colabora mediante: `dict.fromkeys`, `isinstance`, `tuple`.

- **`_validated_settings(payload: dict[str, object]) -> AppSettings`** ([código](../kernelft/infrastructure/settings.py#L38))
  Load old and current schemas without allowing unsafe values into the UI. Devuelve `AppSettings`. Colabora mediante: `AiSettings`, `AppSettings`, `AppearanceSettings`, `FilterSettings`, `GeneralSettings`, `PerformanceSettings`, `WarningSettings`, `ZoneSettings`, `_disabled_names`, `_integer`, `_mapping`, `ai_data.get`, `any`, `appearance_data.get`, `bool`, `dict.fromkeys`, `filter_data.get`, `general_data.get`, `isinstance`, `len`, `lower`, `max`, `min`, `payload.get`, `performance_data.get`, `str`, `strip`, `tuple`, `upper`, `warning_data.get`, `zones_data.get`.

#### Clase `JsonSettingsRepository`

Base(s): `object`. [Código](../kernelft/infrastructure/settings.py#L125).

- **`JsonSettingsRepository.__init__(self, path: Path) -> None`** ([código](../kernelft/infrastructure/settings.py#L126))
  Actualiza estado: `self.path`.

- **`JsonSettingsRepository.load(self) -> AppSettings`** ([código](../kernelft/infrastructure/settings.py#L129))
  Devuelve `AppSettings`. Colabora mediante: `AppSettings`, `_validated_settings`, `isinstance`, `json.loads`, `self.path.exists`, `self.path.read_text`.

- **`JsonSettingsRepository.save(self, settings: AppSettings) -> None`** ([código](../kernelft/infrastructure/settings.py#L140))
  Colabora mediante: `asdict`, `current_section.setdefault`, `existing.get`, `existing.items`, `handle.fileno`, `handle.flush`, `isinstance`, `json.dump`, `json.loads`, `os.fdopen`, `os.fsync`, `os.replace`, `os.unlink`, `payload.get`, `previous_section.items`, `self.path.parent.mkdir`, `self.path.read_text`, `set`, `tempfile.mkstemp`.

<a id="archivo-kernelft-ui---init---py"></a>

## `kernelft/ui/__init__.py`

[Archivo](../kernelft/ui/__init__.py) · import: `kernelft.ui`.

Textual user interface.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-documentation-py"></a>

## `kernelft/ui/documentation.py`

[Archivo](../kernelft/ui/documentation.py) · import: `kernelft.ui.documentation`.

Beginner-first, framework-neutral documentation content.

Datos/constantes del módulo: `_UNORDERED_TOPICS`, `_CONTROL_PARAGRAPH`, `READ_IN_FULL`, `CHAPTERS`, `_BY_KEY`, `DOCUMENT_TOPICS`, `DOC_TOPIC_BY_KEY`, `__all__`.

Consumido directamente por: `kernelft/ui/qt/views/docs_view.py`, `tests/test_qt_docs.py`.

#### Clase `DocImage`

Base(s): `object`. [Código](../kernelft/ui/documentation.py#L10).

Campos/contrato: `filename: str`, `caption: str`.

#### Clase `DocBlock`

Base(s): `object`. [Código](../kernelft/ui/documentation.py#L16).

Campos/contrato: `kind: str`, `text: str`, `items: tuple[str, ...]`, `matrix: tuple[tuple[float, ...], ...]`, `images: tuple[DocImage, ...]`.

#### Clase `DocTopic`

Base(s): `object`. [Código](../kernelft/ui/documentation.py#L25).

Campos/contrato: `key: str`, `title: str`, `blocks: tuple[DocBlock, ...]`, `chapter: str`.

- **`paragraph(text: str) -> DocBlock`** ([código](../kernelft/ui/documentation.py#L32))
  Devuelve `DocBlock`. Colabora mediante: `DocBlock`.

- **`note(text: str) -> DocBlock`** ([código](../kernelft/ui/documentation.py#L36))
  Devuelve `DocBlock`. Colabora mediante: `DocBlock`.

- **`steps(*items: str) -> DocBlock`** ([código](../kernelft/ui/documentation.py#L40))
  Devuelve `DocBlock`. Colabora mediante: `DocBlock`, `tuple`.

- **`matrix(values: tuple[tuple[float, ...], ...], explanation: str) -> DocBlock`** ([código](../kernelft/ui/documentation.py#L44))
  Devuelve `DocBlock`. Colabora mediante: `DocBlock`.

- **`comparison(*images: tuple[str, str]) -> DocBlock`** ([código](../kernelft/ui/documentation.py#L48))
  Devuelve `DocBlock`. Colabora mediante: `DocBlock`, `DocImage`, `tuple`.

- **`_with_reference(topic: DocTopic) -> DocTopic`** ([código](../kernelft/ui/documentation.py#L329))
  Devuelve `DocTopic`. Colabora mediante: `DocBlock`, `DocTopic`, `_CONTROL_PARAGRAPH.match`, `enumerate`, `tuple`.

<a id="archivo-kernelft-ui-editor-logic-py"></a>

## `kernelft/ui/editor_logic.py`

[Archivo](../kernelft/ui/editor_logic.py) · import: `kernelft.ui.editor_logic`.

Consumido directamente por: `kernelft/ui/qt/controllers/document_controller.py`, `kernelft/ui/qt/views/kernel_editor.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_zone_kernel.py`.

- **`line_points(start: tuple[int, int], end: tuple[int, int])`** ([código](../kernelft/ui/editor_logic.py#L8))
  Yield every integer point on a line, including both endpoints. Produce elementos de forma incremental. Colabora mediante: `abs`.

- **`toroidal_target(row: int, column: int, row_delta: int, column_delta: int, size: int) -> tuple[int, int]`** ([código](../kernelft/ui/editor_logic.py#L28))
  Puede lanzar explícitamente: `ValueError`. Devuelve `tuple[int, int]`. Colabora mediante: `ValueError`.

- **`identity_matrix(size: int) -> list[list[float]]`** ([código](../kernelft/ui/editor_logic.py#L36))
  Puede lanzar explícitamente: `ValueError`. Devuelve `list[list[float]]`. Colabora mediante: `ValueError`, `range`.

#### Clase `ZoneDrafts`

Base(s): `object`. [Código](../kernelft/ui/editor_logic.py#L45).

Campos/contrato: `grid_cells: dict[str, set[tuple[int, int]]]`, `pixel_mask: np.ndarray | None`.

- **`ZoneDrafts.reset(self, shape: tuple[int, int]) -> None`** ([código](../kernelft/ui/editor_logic.py#L49))
  Actualiza estado: `self.pixel_mask`. Colabora mediante: `np.zeros`, `self.grid_cells.clear`.

- **`ZoneDrafts.cells(self, size: int) -> set[tuple[int, int]]`** ([código](../kernelft/ui/editor_logic.py#L53))
  Devuelve `set[tuple[int, int]]`. Colabora mediante: `self.grid_cells.setdefault`, `set`.

- **`ZoneDrafts.pixels(self, shape: tuple[int, int]) -> np.ndarray`** ([código](../kernelft/ui/editor_logic.py#L56))
  Actualiza estado: `self.pixel_mask`. Devuelve `np.ndarray`. Colabora mediante: `np.zeros`.

#### Clase `KernelDrafts`

Base(s): `object`. [Código](../kernelft/ui/editor_logic.py#L63).

Campos/contrato: `matrices: dict[int, list[list[float]]]`.

- **`KernelDrafts.matrix(self, size: int) -> list[list[float]]`** ([código](../kernelft/ui/editor_logic.py#L66))
  Devuelve `list[list[float]]`. Colabora mediante: `identity_matrix`.

- **`KernelDrafts.replace(self, size: int, values) -> None`** ([código](../kernelft/ui/editor_logic.py#L71))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `any`, `float`, `len`.

- **`KernelDrafts.reset(self) -> None`** ([código](../kernelft/ui/editor_logic.py#L77))
  Colabora mediante: `self.matrices.clear`.

<a id="archivo-kernelft-ui-messages-py"></a>

## `kernelft/ui/messages.py`

[Archivo](../kernelft/ui/messages.py) · import: `kernelft.ui.messages`.

Centralized user-facing messages for the desktop UI. The editor intentionally keeps a compact terminal/ASCII vocabulary so status messages, validation errors and empty states look consistent in every view.

Consumido directamente por: `kernelft/ui/qt/shell/documents.py`, `kernelft/ui/qt/shell/editor.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/shell/navigation.py`, `kernelft/ui/qt/shell/neural.py`, `kernelft/ui/qt/shell/settings.py`, `kernelft/ui/qt/shell/status.py`.

#### Clase `MessageCatalog`

Base(s): `object`. [Código](../kernelft/ui/messages.py#L11).

Small presentation catalog; no view should invent status copy inline.

- **`MessageCatalog.format(cls, label: str, text: object) -> str`** ([código](../kernelft/ui/messages.py#L30)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.single_line`.

- **`MessageCatalog.single_line(value: object) -> str`** ([código](../kernelft/ui/messages.py#L35)) · decoradores: `staticmethod`
  Devuelve `str`. Colabora mediante: `re.sub`, `str`, `strip`.

- **`MessageCatalog.ensure(cls, value: object) -> str`** ([código](../kernelft/ui/messages.py#L39)) · decoradores: `classmethod`
  Normalize legacy callers while keeping one central visual format. Devuelve `str`. Colabora mediante: `cls.format`, `cls.single_line`, `text.startswith`.

- **`MessageCatalog.ready(cls) -> str`** ([código](../kernelft/ui/messages.py#L45)) · decoradores: `classmethod`
  Devuelve `str`.

- **`MessageCatalog.loaded(cls, name: object) -> str`** ([código](../kernelft/ui/messages.py#L49)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.applying(cls, label: object) -> str`** ([código](../kernelft/ui/messages.py#L53)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.applied(cls, label: object) -> str`** ([código](../kernelft/ui/messages.py#L57)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.ok(cls, message: object) -> str`** ([código](../kernelft/ui/messages.py#L61)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.error(cls, error: object) -> str`** ([código](../kernelft/ui/messages.py#L65)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.warning(cls, message: object) -> str`** ([código](../kernelft/ui/messages.py#L69)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.preview(cls, message: object) -> str`** ([código](../kernelft/ui/messages.py#L73)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`.

- **`MessageCatalog.entry_placeholder(cls, kind: str) -> str`** ([código](../kernelft/ui/messages.py#L77)) · decoradores: `classmethod`
  Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`.

- **`MessageCatalog.loading_card(cls, name: object) -> str`** ([código](../kernelft/ui/messages.py#L84)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`, `cls.single_line`.

- **`MessageCatalog.unreadable_card(cls, name: object) -> str`** ([código](../kernelft/ui/messages.py#L88)) · decoradores: `classmethod`
  Devuelve `str`. Colabora mediante: `cls.format`, `cls.single_line`.

- **`MessageCatalog.placeholder(cls, kind: str) -> str`** ([código](../kernelft/ui/messages.py#L92)) · decoradores: `classmethod`
  Devuelve `str`.

<a id="archivo-kernelft-ui-qt---init---py"></a>

## `kernelft/ui/qt/__init__.py`

[Archivo](../kernelft/ui/qt/__init__.py) · import: `kernelft.ui.qt`.

PySide6 frontend for the incremental KernelFT UI migration.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt---main---py"></a>

## `kernelft/ui/qt/__main__.py`

[Archivo](../kernelft/ui/qt/__main__.py) · import: `kernelft.ui.qt.__main__`.

Run the isolated Qt frontend with ''python -m kernelft.ui.qt''.

Dependencias internas: `kernelft.ui.qt.app`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-app-py"></a>

## `kernelft/ui/qt/app.py`

[Archivo](../kernelft/ui/qt/app.py) · import: `kernelft.ui.qt.app`.

Qt application bootstrap for the incremental KernelFT frontend.

Datos/constantes del módulo: `_QSS_TOKEN`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.application.settings_service`, `kernelft.domain.protocols`, `kernelft.infrastructure.bundled_model`, `kernelft.infrastructure.gallery_repository`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.neural_edge`, `kernelft.infrastructure.paths`, `kernelft.infrastructure.resource_budget`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.themes`.

Consumido directamente por: `app.py`, `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/__init__.py`, `kernelft/ui/qt/__main__.py`, `kernelft/ui/qt/shell/settings.py`, `packaging/launcher.py`, `tests/test_filter_settings.py`, `tests/test_installer_components.py`, `tests/test_instructir_15.py`, `tests/test_neural_edge.py`, `tests/test_product_workflows.py`, `tests/test_qt_docs.py`, `tests/test_qt_edit_coordinator.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_gallery.py`, `tests/test_qt_history_worker.py`, `tests/test_qt_kernel_editor.py`, `tests/test_qt_load_coordinator.py`, `tests/test_qt_neural_background.py`, `tests/test_qt_neural_layout.py`, `tests/test_qt_phase3_regressions.py`, `tests/test_qt_raster_image_view.py`, `tests/test_qt_read_queues.py`, `tests/test_qt_scharr_workflow.py`, `tests/test_qt_settings.py`, `tests/test_qt_shell.py`, `tests/test_qt_shortcuts.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_qt_undo_redo.py`, `tests/test_qt_updates.py`, `tests/test_qt_wrapping_layout.py`, `tests/test_qt_zone_selection.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tests/test_release_15.py`, `tools/reconstruction_qwen_qt_smoke.py`.

- **`_monospace_family() -> str`** ([código](../kernelft/ui/qt/app.py#L30)) · decoradores: `lru_cache(maxsize=1)`
  Devuelve `str`. Colabora mediante: `QFontDatabase.families`, `QFontDatabase.systemFont`, `family`, `lru_cache`, `set`.

- **`_stylesheet_template() -> str`** ([código](../kernelft/ui/qt/app.py#L39)) · decoradores: `lru_cache(maxsize=1)`
  Devuelve `str`. Colabora mediante: `joinpath`, `lru_cache`, `read_text`, `resources.files`.

- **`load_stylesheet(theme_key: str='blue_amber') -> str`** ([código](../kernelft/ui/qt/app.py#L48)) · decoradores: `lru_cache(maxsize=len(THEMES))`
  Render shell QSS from the shared palette and semantic visual roles. Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`, `_QSS_TOKEN.sub`, `_monospace_family`, `_stylesheet_template`, `getattr`, `len`, `lru_cache`, `values.update`.

- **`load_stylesheet.<local>.substitute(match: re.Match[str]) -> str`** ([código](../kernelft/ui/qt/app.py#L73))
  Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`, `match.group`.

- **`preload_stylesheets() -> None`** ([código](../kernelft/ui/qt/app.py#L83))
  Render every small theme stylesheet once before interactive switching. Colabora mediante: `load_stylesheet`.

- **`apply_popup_palette(application: QApplication, theme_key: str) -> None`** ([código](../kernelft/ui/qt/app.py#L89))
  Update popup colors immediately without repolishing the widget tree. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `application.setProperty`.

- **`apply_stylesheet(target: QApplication | QWidget, theme_key: str='blue_amber') -> bool`** ([código](../kernelft/ui/qt/app.py#L102))
  Apply one cached theme, scoped to ''target'', unless it is already active. Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `QApplication.instance`, `ValueError`, `application.property`, `application.styleSheet`, `apply_popup_palette`, `isinstance`, `load_stylesheet`, `target.property`, `target.setProperty`, `target.setStyleSheet`, `target.styleSheet`.

- **`create_application(argv: Sequence[str] | None=None) -> QApplication`** ([código](../kernelft/ui/qt/app.py#L131))
  Return the process QApplication without constructing core services. Devuelve `QApplication`. Colabora mediante: `QApplication`, `QApplication.instance`, `QFont`, `QIcon`, `_monospace_family`, `application.setApplicationDisplayName`, `application.setApplicationName`, `application.setFont`, `application.setOrganizationName`, `application.setWindowIcon`, `apply_stylesheet`, `configure_native_cpu`, `existing.setApplicationDisplayName`, `isinstance`, `joinpath`, `list`, `preload_stylesheets`, `resources.files`, `str`.

- **`create_main_window(processor: ImageProcessor | None=None, gallery_service: object | None=None, theme_manager: ThemeManager | None=None, settings_service: SettingsService | None=None, neural_edge_runtime: object | None=None, neural_edge_model_manager: object | None=None) -> MainWindow`** ([código](../kernelft/ui/qt/app.py#L152))
  Compose Qt adapters while keeping storage and processing in shared services. Devuelve `MainWindow`. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`.

- **`_build_runtime_services(paths=None, *, legacy_dir: Path | None=None) -> tuple[object, ThemeManager, SettingsService, object, object]`** ([código](../kernelft/ui/qt/app.py#L175))
  Devuelve `tuple[object, ThemeManager, SettingsService, object, object]`. Colabora mediante: `AppPaths.create`, `GalleryService`, `JsonSettingsRepository`, `NeuralEdgeModelManager`, `OnnxNeuralEdgeRuntime`, `Path`, `SettingsService`, `SqlAlchemyGalleryRepository`, `ThemeManager`, `exists`, `gallery.import_legacy`, `getattr`, `resolve`, `seed_model`.

- **`main(argv: Sequence[str] | None=None) -> int`** ([código](../kernelft/ui/qt/app.py#L216))
  Devuelve `int`. Colabora mediante: `_build_runtime_services`, `application.exec`, `create_application`, `create_main_window`, `window.show`.

<a id="archivo-kernelft-ui-qt-ascii-frame-py"></a>

## `kernelft/ui/qt/ascii_frame.py`

[Archivo](../kernelft/ui/qt/ascii_frame.py) · import: `kernelft.ui.qt.ascii_frame`.

Compatibility name for the first Qt shell's panel primitive.

Datos/constantes del módulo: `AsciiFrame`, `__all__`.

Dependencias internas: `kernelft.ui.qt.visual_system`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-controllers---init---py"></a>

## `kernelft/ui/qt/controllers/__init__.py`

[Archivo](../kernelft/ui/qt/controllers/__init__.py) · import: `kernelft.ui.qt.controllers`.

Thin Qt adapters around the shared KernelFT application layer.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.controllers.document_controller`, `kernelft.ui.qt.controllers.edit_coordinator`, `kernelft.ui.qt.controllers.gallery_coordinator`, `kernelft.ui.qt.controllers.gallery_save_coordinator`, `kernelft.ui.qt.controllers.load_coordinator`, `kernelft.ui.qt.controllers.neural_edge_coordinator`, `kernelft.ui.qt.controllers.reconstruction_coordinator`.

Consumido directamente por: `kernelft/ui/qt/__init__.py`, `kernelft/ui/qt/app.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/views/editor_inspector.py`, `kernelft/ui/qt/views/gallery_view.py`, `kernelft/ui/qt/views/kernel_editor.py`, `kernelft/ui/qt/views/zone_editor.py`, `tests/test_filter_settings.py`, `tests/test_instructir_15.py`, `tests/test_neural_edge.py`, `tests/test_product_workflows.py`, `tests/test_qt_edit_coordinator.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_gallery.py`, `tests/test_qt_history_worker.py`, `tests/test_qt_kernel_editor.py`, `tests/test_qt_load_coordinator.py`, `tests/test_qt_neural_background.py`, `tests/test_qt_phase3_regressions.py`, `tests/test_qt_raster_image_view.py`, `tests/test_qt_read_queues.py`, `tests/test_qt_scharr_workflow.py`, `tests/test_qt_settings.py`, `tests/test_qt_shell.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_qt_undo_redo.py`, `tests/test_qt_wrapping_layout.py`, `tests/test_qt_zone_selection.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tools/reconstruction_qwen_qt_smoke.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-controllers-document-controller-py"></a>

## `kernelft/ui/qt/controllers/document_controller.py`

[Archivo](../kernelft/ui/qt/controllers/document_controller.py) · import: `kernelft.ui.qt.controllers.document_controller`.

Minimal Qt adapter over the shared KernelFT document and operations.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.adjustments`, `kernelft.domain.filter_catalog`, `kernelft.domain.filters`, `kernelft.domain.kernels`, `kernelft.domain.models`, `kernelft.domain.operations`, `kernelft.domain.protocols`, `kernelft.domain.selections`, `kernelft.ui.editor_logic`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`, `kernelft/ui/qt/controllers/edit_coordinator.py`, `kernelft/ui/qt/controllers/load_coordinator.py`, `kernelft/ui/qt/controllers/neural_edge_coordinator.py`, `kernelft/ui/qt/controllers/reconstruction_coordinator.py`.

#### Clase `QtDocumentController`

Base(s): `object`. [Código](../kernelft/ui/qt/controllers/document_controller.py#L35).

Own one shared document and UI drafts; processing stays in the core.

- **`QtDocumentController.__init__(self, processor: ImageProcessor, *, custom_grid_default: int=10, custom_grid_maximum: int=48) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L38))
  Actualiza estado: `self._enabled_filters`, `self._enabled_presets`, `self._parameter_visibility`, `self._selected_filters`, `self._stroke_add`, `self._stroke_previous`, `self.active_mode`, `self.custom_grid_default`, `self.custom_grid_maximum`, `self.custom_grid_size`, `self.document`, `self.filter_specs`, `self.filter_values`, `self.kernel_dirty`, `self.kernel_drafts`, `self.kernel_size`, `self.kernel_values`, `self.main_filter_dirty`, `self.processor`, `self.selected_kernel_cell`, `self.selected_preset`, `self.tone_dirty`, `self.tone_values`, `self.zone_dirty`, `self.zone_drafts`, `self.zone_mode`. Colabora mediante: `KernelDrafts`, `ZoneDrafts`, `dict`, `float`, `getattr`, `grouped_filter_specs`, `grouped_names`, `self.configure_zone_policy`, `tuple`.

- **`QtDocumentController.read_path(self, path: Path) -> ImageArray`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L85))
  Delegate decoding unchanged; safe to execute in a UI worker. Devuelve `ImageArray`. Colabora mediante: `self.processor.read`.

- **`QtDocumentController.accept_loaded(self, path: Path, image: ImageArray) -> ImageDocument`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L89))
  Install one shared ImageDocument on the UI thread. Actualiza estado: `self._stroke_add`, `self._stroke_previous`, `self.active_mode`, `self.custom_grid_size`, `self.document`, `self.kernel_dirty`, `self.kernel_drafts`, `self.kernel_size`, `self.main_filter_dirty`, `self.selected_kernel_cell`, `self.zone_dirty`, `self.zone_drafts`, `self.zone_mode`. Devuelve `ImageDocument`. Colabora mediante: `ImageDocument`, `KernelDrafts`, `ZoneDrafts`, `int`, `self.reset_tone`, `self.zone_drafts.reset`, `tuple`.

- **`QtDocumentController.selected_filter(self) -> str`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L109)) · decoradores: `property`
  Devuelve `str`.

- **`QtDocumentController.selected_filter_for(self, mode: str) -> str`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L112))
  Devuelve `str`.

- **`QtDocumentController.enabled_filter_specs(self, mode: str) -> tuple[FilterSpec, ...]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L115))
  Devuelve `tuple[FilterSpec, ...]`. Colabora mediante: `set`, `tuple`.

- **`QtDocumentController.enabled_kernel_presets(self) -> tuple[str, ...]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L120)) · decoradores: `property`
  Devuelve `tuple[str, ...]`.

- **`QtDocumentController.parameters_visible(self, mode: str) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L123))
  Devuelve `bool`.

- **`QtDocumentController.configure_filter_visibility(self, settings: FilterSettings) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L126))
  Actualiza estado: `self._enabled_presets`, `self._parameter_visibility`, `self.main_filter_dirty`, `self.zone_dirty`. Colabora mediante: `disabled.update`, `grouped_names`, `set`, `settings.disabled`, `settings.parameters_visible`, `tuple`.

- **`QtDocumentController.load_path(self, path: Path) -> ImageDocument`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L148))
  Synchronous seam for tests and non-interactive composition. Devuelve `ImageDocument`. Colabora mediante: `self.accept_loaded`, `self.read_path`.

- **`QtDocumentController.set_filter(self, name: str) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L152))
  Actualiza estado: `self.main_filter_dirty`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `self._mark_nonempty_zones_dirty`.

- **`QtDocumentController.set_filter_parameter(self, key: str, value: object) -> FilterValue`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L164))
  Actualiza estado: `self.main_filter_dirty`. Puede lanzar explícitamente: `ValueError`. Devuelve `FilterValue`. Colabora mediante: `ValueError`, `dict`, `self._mark_nonempty_zones_dirty`, `spec.normalize`.

- **`QtDocumentController.reset_filter_parameters(self) -> dict[str, FilterValue]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L180))
  Actualiza estado: `self.main_filter_dirty`. Puede lanzar explícitamente: `ValueError`. Devuelve `dict[str, FilterValue]`. Colabora mediante: `ValueError`, `dict`, `self._mark_nonempty_zones_dirty`.

- **`QtDocumentController.filter_operation(self) -> FilterOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L191))
  Puede lanzar explícitamente: `ValueError`. Devuelve `FilterOperation`. Colabora mediante: `FilterOperation`, `ValueError`, `freeze_filter_parameters`, `normalize`.

- **`QtDocumentController.set_tone_value(self, key: str, value: object) -> float`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L203))
  Actualiza estado: `self.tone_dirty`. Puede lanzar explícitamente: `ValueError`. Devuelve `float`. Colabora mediante: `ValueError`, `self.tone_operation`, `spec.normalize`.

- **`QtDocumentController.seed_tone_values(self, values: dict[str, object]) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L213))
  Load retained UI values without creating a new tone draft. Actualiza estado: `self.tone_dirty`. Colabora mediante: `float`, `self.tone_values.update`, `spec.normalize`, `values.get`.

- **`QtDocumentController.tone_operation(self) -> ToneOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L222))
  Devuelve `ToneOperation`. Colabora mediante: `ToneOperation`.

- **`QtDocumentController.reset_tone(self) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L231))
  Actualiza estado: `self.tone_dirty`. Colabora mediante: `float`.

- **`QtDocumentController.set_active_mode(self, mode: str) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L236))
  Actualiza estado: `self.active_mode`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`.

- **`QtDocumentController._zone_key(self) -> str`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L241))
  Devuelve `str`. Colabora mediante: `int`.

- **`QtDocumentController._zone_size(self) -> int`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L248))
  Devuelve `int`. Colabora mediante: `int`.

- **`QtDocumentController.zone_grid_size(self) -> int`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L252)) · decoradores: `property`
  Devuelve `int`. Colabora mediante: `self._zone_size`.

- **`QtDocumentController.zone_cells(self) -> set[tuple[int, int]]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L255))
  Devuelve `set[tuple[int, int]]`. Colabora mediante: `self._zone_key`, `self.zone_drafts.cells`.

- **`QtDocumentController.zone_mask(self) -> np.ndarray`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L258))
  Puede lanzar explícitamente: `ValueError`. Devuelve `np.ndarray`. Colabora mediante: `ValueError`, `int`, `self.zone_drafts.pixels`, `tuple`.

- **`QtDocumentController.zone_selection_count(self) -> int`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L263))
  Devuelve `int`. Colabora mediante: `int`, `len`, `self.zone_cells`, `self.zone_mask`, `sum`.

- **`QtDocumentController.zone_has_selection(self) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L268))
  Devuelve `bool`. Colabora mediante: `self.zone_selection_count`.

- **`QtDocumentController.set_zone_mode(self, mode: str) -> str`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L271))
  Actualiza estado: `self._stroke_previous`, `self.zone_mode`. Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`.

- **`QtDocumentController.set_custom_grid_size(self, value: object) -> int`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L278))
  Actualiza estado: `self._stroke_previous`, `self.custom_grid_size`, `self.zone_mode`. Puede lanzar explícitamente: `ValueError`. Devuelve `int`. Colabora mediante: `ValueError`, `int`.

- **`QtDocumentController.configure_zone_policy(self, maximum: object, default: object | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L294))
  Update future grid validation without clipping an active larger draft. Actualiza estado: `self.custom_grid_default`, `self.custom_grid_maximum`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `int`.

- **`QtDocumentController._mark_nonempty_zones_dirty(self) -> None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L308))
  Colabora mediante: `self.zone_drafts.grid_cells.items`, `self.zone_drafts.pixel_mask.any`.

- **`QtDocumentController.clear_zone_selection(self) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L315))
  Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`, `bool`, `cells.clear`, `mask.any`, `mask.fill`, `self._zone_key`, `self.zone_cells`, `self.zone_mask`.

- **`QtDocumentController.select_all_zones(self) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L330))
  Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`, `bool`, `cells.clear`, `cells.update`, `mask.all`, `mask.fill`, `range`, `self._zone_key`, `self._zone_size`, `self.zone_cells`, `self.zone_mask`.

- **`QtDocumentController.invert_zone_selection(self) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L348))
  Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`, `np.logical_not`, `range`, `self._zone_key`, `self._zone_size`, `self.zone_cells`, `self.zone_mask`, `symmetric_difference_update`.

- **`QtDocumentController._source_cell(self, point: tuple[int, int]) -> tuple[int, int]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L362))
  Puede lanzar explícitamente: `ValueError`. Devuelve `tuple[int, int]`. Colabora mediante: `ValueError`, `int`, `max`, `min`, `self._zone_size`.

- **`QtDocumentController._zone_selected_at(self, point: tuple[int, int]) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L372))
  Devuelve `bool`. Colabora mediante: `bool`, `self._source_cell`, `self.zone_cells`, `self.zone_mask`.

- **`QtDocumentController._paint_zone_line(self, start: tuple[int, int], end: tuple[int, int]) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L378))
  Devuelve `bool`. Colabora mediante: `bool`, `cells.add`, `cells.remove`, `line_points`, `self._source_cell`, `self._zone_key`, `self.zone_cells`, `self.zone_mask`.

- **`QtDocumentController.handle_zone_pointer(self, action: str, point: tuple[int, int] | None) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L401))
  Actualiza estado: `self._stroke_add`, `self._stroke_previous`. Devuelve `bool`. Colabora mediante: `self._paint_zone_line`, `self._zone_selected_at`.

- **`QtDocumentController.handle_zone_rectangle(self, start: tuple[int, int], end: tuple[int, int]) -> bool`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L419))
  Add or remove every zone cell inside an image-space rectangle. Actualiza estado: `self._stroke_add`. Devuelve `bool`. Colabora mediante: `bool`, `cells.difference_update`, `cells.update`, `int`, `len`, `max`, `min`, `np.any`, `range`, `self._source_cell`, `self._zone_key`, `self.zone_cells`, `self.zone_mask`, `sorted`.

- **`QtDocumentController.zone_operation(self)`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L462))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `MaskFilterOperation`, `PackedMask.from_array`, `ValueError`, `ZoneFilterOperation`, `frozenset`, `self._zone_size`, `self.filter_operation`, `self.zone_cells`, `self.zone_has_selection`, `self.zone_mask`.

- **`QtDocumentController.zone_commit_operation(self)`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L476))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `ValueError`, `self.zone_operation`.

- **`QtDocumentController.set_kernel_size(self, size: int) -> int`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L481))
  Actualiza estado: `self.kernel_size`, `self.selected_kernel_cell`. Puede lanzar explícitamente: `ValueError`. Devuelve `int`. Colabora mediante: `ValueError`, `int`, `self.kernel_drafts.matrix`.

- **`QtDocumentController.set_kernel_cell(self, row: int, column: int, value: object) -> float`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L490))
  Actualiza estado: `self.selected_kernel_cell`. Puede lanzar explícitamente: `ValueError`. Devuelve `float`. Colabora mediante: `ValueError`, `float`, `isfinite`, `list`, `self.kernel_drafts.matrix`, `self.kernel_drafts.replace`.

- **`QtDocumentController.set_kernel_preset(self, name: str) -> str`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L508))
  Actualiza estado: `self.selected_kernel_cell`, `self.selected_preset`. Puede lanzar explícitamente: `ValueError`. Devuelve `str`. Colabora mediante: `ValueError`, `self.kernel_drafts.replace`, `self.set_kernel_size`.

- **`QtDocumentController.set_kernel_parameter(self, key: str, value: object) -> float`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L522))
  Puede lanzar explícitamente: `ValueError`. Devuelve `float`. Colabora mediante: `ValueError`, `spec.normalize`.

- **`QtDocumentController.kernel_matrix(self) -> tuple[tuple[float, ...], ...]`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L532))
  Devuelve `tuple[tuple[float, ...], ...]`. Colabora mediante: `self.kernel_drafts.matrix`, `tuple`.

- **`QtDocumentController.kernel_operation(self) -> KernelOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L535))
  Devuelve `KernelOperation`. Colabora mediante: `KernelOperation`, `self.kernel_matrix`.

- **`QtDocumentController.kernel_commit_operation(self) -> KernelOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L546))
  Puede lanzar explícitamente: `ValueError`. Devuelve `KernelOperation`. Colabora mediante: `ValueError`, `self.kernel_operation`.

- **`QtDocumentController.pending_preview_operation(self) -> EditOperation | None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L551))
  Devuelve `EditOperation | None`. Colabora mediante: `CompositeOperation`, `len`, `operations.append`, `self._zone_key`, `self.filter_operation`, `self.kernel_operation`, `self.tone_operation`, `self.zone_dirty.get`, `self.zone_has_selection`, `self.zone_operation`, `tuple`.

- **`QtDocumentController.filter_commit_operation(self) -> FilterOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L567))
  Puede lanzar explícitamente: `ValueError`. Devuelve `FilterOperation`. Colabora mediante: `ValueError`, `self.filter_operation`.

- **`QtDocumentController.tone_commit_operation(self) -> EditOperation`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L574))
  Puede lanzar explícitamente: `ValueError`. Devuelve `EditOperation`. Colabora mediante: `ValueError`, `self.tone_operation`.

- **`QtDocumentController.accept_edit_result(self, document: ImageDocument, revision: int, operation: EditOperation, result: ImageArray, *, force_checkpoint: bool=False) -> ImageDocument | None`** ([código](../kernelft/ui/qt/controllers/document_controller.py#L582))
  Commit a precomputed result only if its shared state is still current. Actualiza estado: `self.main_filter_dirty`. Devuelve `ImageDocument | None`. Colabora mediante: `document.commit_precomputed`, `isinstance`, `len`, `self._zone_key`, `self.reset_tone`.

<a id="archivo-kernelft-ui-qt-controllers-edit-coordinator-py"></a>

## `kernelft/ui/qt/controllers/edit_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/edit_coordinator.py) · import: `kernelft.ui.qt.controllers.edit_coordinator`.

Qt worker coordination for previewing and committing shared operations.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.domain.protocols`, `kernelft.ui.qt.controllers.document_controller`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_OperationSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/edit_coordinator.py#L18).

#### Clase `_OperationTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/edit_coordinator.py#L23).

- **`_OperationTask.__init__(self, mode: str, generation: int, document: ImageDocument, revision: int, operation: EditOperation, image: ImageArray, source: ImageArray, processor: ImageProcessor) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L24))
  Actualiza estado: `self.document`, `self.generation`, `self.image`, `self.mode`, `self.operation`, `self.processor`, `self.revision`, `self.signals`, `self.source`. Colabora mediante: `_OperationSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_OperationTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L51)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.operation.apply`, `self.signals.completed.emit`, `self.signals.failed.emit`, `type`.

#### Clase `_HistoryTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/edit_coordinator.py#L78).

- **`_HistoryTask.__init__(self, generation: int, document: ImageDocument, plan: HistoryRenderPlan) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L79))
  Actualiza estado: `self.cancel`, `self.document`, `self.generation`, `self.plan`, `self.signals`. Colabora mediante: `Event`, `_OperationSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_HistoryTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L89)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.plan.render`, `self.signals.completed.emit`, `self.signals.failed.emit`, `type`.

#### Clase `QtEditCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/edit_coordinator.py#L105).

Debounce previews, run core operations, and enforce latest-result-wins.

- **`QtEditCoordinator.__init__(self, controller: QtDocumentController, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L118))
  Actualiza estado: `self._busy`, `self._commit_generation`, `self._pending_preview`, `self._pool`, `self._preview_generation`, `self._preview_timer`, `self._tasks`, `self.controller`. Colabora mediante: `QThreadPool`, `QTimer`, `__init__`, `self._pool.setMaxThreadCount`, `self._preview_timer.setSingleShot`, `self._preview_timer.timeout.connect`, `super`.

- **`QtEditCoordinator.busy(self) -> bool`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L139)) · decoradores: `property`
  Devuelve `bool`.

- **`QtEditCoordinator.preview_generation(self) -> int`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L143)) · decoradores: `property`
  Devuelve `int`.

- **`QtEditCoordinator._set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L146))
  Actualiza estado: `self._busy`. Colabora mediante: `self.busy_changed.emit`.

- **`QtEditCoordinator._remove_queued_previews(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L152))
  Colabora mediante: `self._pool.tryTake`, `self._tasks.items`, `self._tasks.pop`, `tuple`.

- **`QtEditCoordinator.cancel_previews(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L157))
  Actualiza estado: `self._pending_preview`, `self._preview_generation`. Colabora mediante: `self._preview_timer.stop`, `self._remove_queued_previews`.

- **`QtEditCoordinator.schedule_preview(self, operation: EditOperation | None, *, delay_ms: int=150) -> bool`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L163))
  Actualiza estado: `self._pending_preview`. Devuelve `bool`. Colabora mediante: `max`, `self._preview_timer.start`, `self.cancel_previews`.

- **`QtEditCoordinator._start_pending_preview(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L184)) · decoradores: `Slot()`
  Actualiza estado: `self._pending_preview`. Colabora mediante: `Slot`, `self._start_task`.

- **`QtEditCoordinator.request_commit(self, operation: EditOperation) -> bool`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L204))
  Actualiza estado: `self._commit_generation`. Devuelve `bool`. Colabora mediante: `self._set_busy`, `self._start_task`, `self.cancel_previews`, `self.commit_started.emit`.

- **`QtEditCoordinator.request_history(self, direction: str) -> bool`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L222))
  Actualiza estado: `self._commit_generation`. Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`, `_HistoryTask`, `document.prepare_history_render`, `len`, `self._pool.start`, `self._set_busy`, `self.cancel_previews`, `self.history_started.emit`, `task.signals.completed.connect`, `task.signals.failed.connect`.

- **`QtEditCoordinator._start_task(self, mode: str, generation: int, document: ImageDocument, revision: int, operation: EditOperation) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L245))
  Colabora mediante: `_OperationTask`, `document.current.copy`, `document.source.copy`, `self._pool.start`, `task.signals.completed.connect`, `task.signals.failed.connect`.

- **`QtEditCoordinator._accept_completed(self, mode: str, generation: int, document: ImageDocument, revision: int, operation: EditOperation | HistoryRenderPlan, result: ImageArray | HistoryRenderResult | None) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L269)) · decoradores: `Slot(str, int, object, int, object, object)`
  Colabora mediante: `Slot`, `document.accept_history_render`, `isinstance`, `self._set_busy`, `self._tasks.pop`, `self.commit_failed.emit`, `self.commit_succeeded.emit`, `self.controller.accept_edit_result`, `self.history_failed.emit`, `self.history_succeeded.emit`, `self.preview_ready.emit`, `type`.

- **`QtEditCoordinator._accept_failed(self, mode: str, generation: int, document: ImageDocument, revision: int, operation: EditOperation, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L323)) · decoradores: `Slot(str, int, object, int, object, str)`
  Colabora mediante: `Slot`, `self._set_busy`, `self._tasks.pop`, `self.commit_failed.emit`, `self.history_failed.emit`, `self.preview_failed.emit`.

- **`QtEditCoordinator.cancel_all(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L346))
  Actualiza estado: `self._commit_generation`. Colabora mediante: `isinstance`, `self._pool.tryTake`, `self._set_busy`, `self._tasks.items`, `self._tasks.pop`, `self.cancel_previews`, `task.cancel.set`, `tuple`.

- **`QtEditCoordinator.wait_for_done(self, timeout_ms: int=-1) -> bool`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L356))
  Devuelve `bool`. Colabora mediante: `self._pool.waitForDone`.

- **`QtEditCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/edit_coordinator.py#L359))
  Colabora mediante: `self._pool.clear`, `self.cancel_all`.

<a id="archivo-kernelft-ui-qt-controllers-export-coordinator-py"></a>

## `kernelft/ui/qt/controllers/export_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/export_coordinator.py) · import: `kernelft.ui.qt.controllers.export_coordinator`.

One export at a time; encoding and disk I/O stay off the GUI thread.

Dependencias internas: `kernelft.application.image_export`.

Consumido directamente por: `kernelft/ui/qt/main_window.py`.

#### Clase `_Signals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/export_coordinator.py#L9).

#### Clase `_ExportTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/export_coordinator.py#L13).

- **`_ExportTask.__init__(self, source, request)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L14))
  Actualiza estado: `self.signals`. Colabora mediante: `_Signals`, `__init__`, `super`.

- **`_ExportTask.run(self)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L19))
  Colabora mediante: `ImageExportService`, `save`, `self.signals.completed.emit`, `str`.

#### Clase `QtExportCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/export_coordinator.py#L28).

- **`QtExportCoordinator.__init__(self, parent=None)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L32))
  Actualiza estado: `self.busy`, `self.closed`, `self.pool`. Colabora mediante: `QThreadPool`, `__init__`, `self.pool.setMaxThreadCount`, `super`.

- **`QtExportCoordinator.save(self, source, request)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L39))
  Actualiza estado: `self.busy`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `_ExportTask`, `isinstance`, `self.busy_changed.emit`, `self.pool.start`, `source.copy`, `task.signals.completed.connect`.

- **`QtExportCoordinator._completed(self, path, error)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L49))
  Actualiza estado: `self.busy`. Colabora mediante: `self.busy_changed.emit`, `self.completed.emit`.

- **`QtExportCoordinator.close(self)`** ([código](../kernelft/ui/qt/controllers/export_coordinator.py#L55))
  Actualiza estado: `self.closed`. Colabora mediante: `self.pool.waitForDone`.

<a id="archivo-kernelft-ui-qt-controllers-gallery-coordinator-py"></a>

## `kernelft/ui/qt/controllers/gallery_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/gallery_coordinator.py) · import: `kernelft.ui.qt.controllers.gallery_coordinator`.

Qt workers for Gallery queries, previews, and metadata operations.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.protocols`, `kernelft.infrastructure.preview_cache`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_GalleryTaskSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L17).

#### Clase `_GalleryTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L23).

- **`_GalleryTask.__init__(self, function: Callable[[], object], kind: str, generation: int=0, item_id: str='') -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L24))
  Actualiza estado: `self.function`, `self.generation`, `self.item_id`, `self.kind`, `self.signals`. Colabora mediante: `_GalleryTaskSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_GalleryTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L34)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.function`, `self.signals.completed.emit`, `self.signals.failed.emit`, `type`.

#### Clase `QtGalleryCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L41).

Keep gallery I/O off the GUI thread and discard stale page/preview work.

- **`QtGalleryCoordinator.__init__(self, service: object, processor: ImageProcessor, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L54))
  Actualiza estado: `self._closed`, `self._metadata_lock`, `self._metadata_queues`, `self._page_generation`, `self._preview_generation`, `self._tasks`, `self.pool`, `self.preview_cache`, `self.processor`, `self.service`. Colabora mediante: `Lock`, `PreviewCache`, `QThreadPool`, `__init__`, `self.pool.setMaxThreadCount`, `set`, `super`.

- **`QtGalleryCoordinator._start(self, task: _GalleryTask) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L68))
  Puede lanzar explícitamente: `RuntimeError`. Colabora mediante: `RuntimeError`, `self._tasks.add`, `self.pool.start`, `task.signals.completed.connect`, `task.signals.failed.connect`, `task.signals.finished.connect`.

- **`QtGalleryCoordinator._finished(self, task: _GalleryTask) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L78)) · decoradores: `Slot(object)`
  Colabora mediante: `Slot`, `self._tasks.discard`.

- **`QtGalleryCoordinator._remove_queued(self, kind: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L81))
  Colabora mediante: `self._tasks.discard`, `self.pool.tryTake`, `tuple`.

- **`QtGalleryCoordinator._completed(self, task: _GalleryTask, result: object) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L87)) · decoradores: `Slot(object, object)`
  Colabora mediante: `Slot`, `isinstance`, `self._page_done`, `self._preview_done`, `self._tasks.discard`, `self.item_deleted.emit`, `self.metadata_saved.emit`, `self.mutation_failed.emit`, `self.preview_cache.clear`, `self.trash_changed.emit`.

- **`QtGalleryCoordinator._failed(self, task: _GalleryTask, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L107)) · decoradores: `Slot(object, str)`
  Colabora mediante: `Slot`, `self._page_error`, `self._preview_error`, `self._tasks.discard`, `self.metadata_failed.emit`.

- **`QtGalleryCoordinator.load_page(self, query: GalleryQuery) -> int`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L119))
  Actualiza estado: `self._page_generation`. Devuelve `int`. Colabora mediante: `_GalleryTask`, `self._remove_queued`, `self._start`.

- **`QtGalleryCoordinator._page_done(self, page: GalleryPage, generation: int) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L126))
  Colabora mediante: `self.page_loaded.emit`.

- **`QtGalleryCoordinator._page_error(self, error: str, generation: int) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L130))
  Colabora mediante: `self.page_failed.emit`.

- **`QtGalleryCoordinator.load_preview(self, item: GalleryItem) -> int`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L134))
  Actualiza estado: `self._preview_generation`. Devuelve `int`. Colabora mediante: `_GalleryTask`, `self._remove_queued`, `self._start`.

- **`QtGalleryCoordinator._preview_done(self, item_id: str, generation: int, image: ImageArray) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L143))
  Colabora mediante: `self.preview_loaded.emit`.

- **`QtGalleryCoordinator._preview_error(self, item_id: str, generation: int, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L147))
  Colabora mediante: `self.preview_failed.emit`.

- **`QtGalleryCoordinator.update_name(self, item_id: str, name: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L151))
  Colabora mediante: `self._start_metadata`.

- **`QtGalleryCoordinator.set_trashed(self, item_id: str, trashed: bool) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L154))
  Colabora mediante: `self._start_mutation`.

- **`QtGalleryCoordinator.delete_permanently(self, item_id: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L157))
  Colabora mediante: `self._start_mutation`.

- **`QtGalleryCoordinator.delete_permanently.<local>.remove()`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L158))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `_DeleteResult`, `self.service.delete_permanently`.

- **`QtGalleryCoordinator._start_mutation(self, item_id, function)`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L163))
  Colabora mediante: `self._start_metadata`.

- **`QtGalleryCoordinator._start_mutation.<local>.guarded()`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L164))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `_MutationFailure`, `function`, `type`.

- **`QtGalleryCoordinator.update_date(self, item_id: str, value: datetime) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L171))
  Colabora mediante: `self._start_metadata`.

- **`QtGalleryCoordinator.convert_format(self, item_id: str, target: ImageFormat) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L174))
  Colabora mediante: `self._start_metadata`.

- **`QtGalleryCoordinator._start_metadata(self, item_id: str, function: Callable[[], object]) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L177))
  Puede lanzar explícitamente: `RuntimeError`. Colabora mediante: `RuntimeError`, `_MetadataTask`, `append`, `deque`, `self._start`.

- **`QtGalleryCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L187))
  Actualiza estado: `self._closed`, `self._page_generation`, `self._preview_generation`. Colabora mediante: `self._remove_queued`, `self.pool.waitForDone`, `self.preview_cache.close`.

#### Clase `_TrashResult`

Base(s): `object`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L198).

- **`_TrashResult.__init__(self, item)`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L199))
  Actualiza estado: `self.item`.

#### Clase `_DeleteResult`

Base(s): `object`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L203).

- **`_DeleteResult.__init__(self, item_id)`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L204))
  Actualiza estado: `self.item_id`.

#### Clase `_MutationFailure`

Base(s): `object`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L208).

- **`_MutationFailure.__init__(self, item_id, error)`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L209))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

#### Clase `_MetadataTask`

Base(s): `_GalleryTask`. [Código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L213).

Drain one item's writes without blocking another pool worker on a lock.

- **`_MetadataTask.__init__(self, owner: QtGalleryCoordinator, item_id: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L216))
  Actualiza estado: `self.owner`. Colabora mediante: `__init__`, `super`.

- **`_MetadataTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_coordinator.py#L221)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `function`, `queue.popleft`, `self.signals.completed.emit`, `self.signals.failed.emit`, `self.signals.finished.emit`, `type`.

<a id="archivo-kernelft-ui-qt-controllers-gallery-save-coordinator-py"></a>

## `kernelft/ui/qt/controllers/gallery_save_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/gallery_save_coordinator.py) · import: `kernelft.ui.qt.controllers.gallery_save_coordinator`.

Asynchronous adapter for GalleryService.save used by Apply & Save.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_GallerySaveSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L11).

#### Clase `_GallerySaveTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L16).

- **`_GallerySaveTask.__init__(self, service: object, image: ImageArray, request: SaveGalleryRequest) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L17))
  Actualiza estado: `self.image`, `self.request`, `self.service`, `self.signals`. Colabora mediante: `_GallerySaveSignals`, `__init__`, `super`.

- **`_GallerySaveTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L25)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.service.save`, `self.signals.failed.emit`, `self.signals.saved.emit`, `type`.

#### Clase `QtGallerySaveCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L34).

Run gallery encoding/storage off the GUI thread and report one result.

- **`QtGallerySaveCoordinator.__init__(self, service: object, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L41))
  Actualiza estado: `self._busy`, `self.pool`, `self.service`. Colabora mediante: `QThreadPool`, `__init__`, `self.pool.setMaxThreadCount`, `super`.

- **`QtGallerySaveCoordinator.busy(self) -> bool`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L49)) · decoradores: `property`
  Devuelve `bool`.

- **`QtGallerySaveCoordinator.save(self, image: ImageArray, request: SaveGalleryRequest) -> bool`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L52))
  Actualiza estado: `self._busy`. Devuelve `bool`. Colabora mediante: `_GallerySaveTask`, `image.copy`, `self.busy_changed.emit`, `self.pool.start`, `task.signals.failed.connect`, `task.signals.saved.connect`.

- **`QtGallerySaveCoordinator._saved(self, item: GalleryItem) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L63))
  Actualiza estado: `self._busy`. Colabora mediante: `self.busy_changed.emit`, `self.saved.emit`.

- **`QtGallerySaveCoordinator._failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L68))
  Actualiza estado: `self._busy`. Colabora mediante: `self.busy_changed.emit`, `self.failed.emit`.

- **`QtGallerySaveCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/gallery_save_coordinator.py#L73))
  Colabora mediante: `self.pool.clear`, `self.pool.waitForDone`.

<a id="archivo-kernelft-ui-qt-controllers-load-coordinator-py"></a>

## `kernelft/ui/qt/controllers/load_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/load_coordinator.py) · import: `kernelft.ui.qt.controllers.load_coordinator`.

Qt-threaded image load coordination with latest-result-wins semantics.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.controllers.document_controller`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_LoadSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/load_coordinator.py#L13).

#### Clase `_LoadTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/load_coordinator.py#L18).

- **`_LoadTask.__init__(self, generation: int, path: Path, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L19))
  Actualiza estado: `self.controller`, `self.generation`, `self.path`, `self.signals`. Colabora mediante: `_LoadSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_LoadTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L33)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.controller.read_path`, `self.signals.failed.emit`, `self.signals.loaded.emit`, `type`.

#### Clase `QtImageLoadCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/load_coordinator.py#L46).

Run decoding off-thread and install only the newest result.

- **`QtImageLoadCoordinator.__init__(self, controller: QtDocumentController, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L52))
  Actualiza estado: `self._closed`, `self._generation`, `self._pool`, `self._tasks`, `self.controller`. Colabora mediante: `QThreadPool`, `__init__`, `self._pool.setMaxThreadCount`, `super`.

- **`QtImageLoadCoordinator.generation(self) -> int`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L66)) · decoradores: `property`
  Devuelve `int`.

- **`QtImageLoadCoordinator.load(self, path: Path) -> int`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L69))
  Actualiza estado: `self._generation`. Puede lanzar explícitamente: `RuntimeError`. Devuelve `int`. Colabora mediante: `RuntimeError`, `_LoadTask`, `self._pool.start`, `self._remove_queued`, `task.signals.failed.connect`, `task.signals.loaded.connect`.

- **`QtImageLoadCoordinator._remove_queued(self) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L84))
  Colabora mediante: `self._pool.tryTake`, `self._tasks.items`, `self._tasks.pop`, `tuple`.

- **`QtImageLoadCoordinator._accept_loaded(self, generation: int, path: Path, image: object) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L90)) · decoradores: `Slot(int, object, object)`
  Colabora mediante: `Slot`, `self._tasks.pop`, `self.controller.accept_loaded`, `self.document_loaded.emit`, `self.load_failed.emit`, `type`.

- **`QtImageLoadCoordinator._accept_failed(self, generation: int, path: Path, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L102)) · decoradores: `Slot(int, object, str)`
  Colabora mediante: `Slot`, `self._tasks.pop`, `self.load_failed.emit`.

- **`QtImageLoadCoordinator.wait_for_done(self, timeout_ms: int=-1) -> bool`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L107))
  Devuelve `bool`. Colabora mediante: `self._pool.waitForDone`.

- **`QtImageLoadCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/load_coordinator.py#L110))
  Actualiza estado: `self._closed`, `self._generation`. Colabora mediante: `self._remove_queued`.

<a id="archivo-kernelft-ui-qt-controllers-model-install-coordinator-py"></a>

## `kernelft/ui/qt/controllers/model_install_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/model_install_coordinator.py) · import: `kernelft.ui.qt.controllers.model_install_coordinator`.

Serialized model-store jobs; settings drafts are only updated on the GUI thread.

Consumido directamente por: `kernelft/ui/qt/views/settings_view.py`.

#### Clase `_Signals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L5).

#### Clase `_Task`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L9).

- **`_Task.__init__(self, manager, generation, source, model_path, contract_path)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L10))
  Actualiza estado: `self.contract_path`, `self.generation`, `self.manager`, `self.model_path`, `self.signals`, `self.source`. Colabora mediante: `_Signals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_Task.run(self)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L21)) · decoradores: `Slot()`
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `Slot`, `ValueError`, `self.manager.install`, `self.manager.managed_default_sha256`, `self.manager.resolve`, `self.signals.done.emit`, `str`.

#### Clase `QtModelInstallCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L36).

- **`QtModelInstallCoordinator.__init__(self, manager, parent=None)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L41))
  Actualiza estado: `self._closed`, `self._generation`, `self._pool`, `self._task`, `self.manager`. Colabora mediante: `QThreadPool`, `__init__`, `self._pool.setMaxThreadCount`, `super`.

- **`QtModelInstallCoordinator.busy(self)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L51)) · decoradores: `property`
  Devuelve un resultado calculado o una decisión de salida.

- **`QtModelInstallCoordinator.pending(self)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L55)) · decoradores: `property`
  Devuelve un resultado calculado o una decisión de salida.

- **`QtModelInstallCoordinator.request(self, source, model_path=None, contract_path=None)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L58))
  Actualiza estado: `self._generation`, `self._task`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `_Task`, `self._pool.start`, `self.busy_changed.emit`, `task.signals.done.connect`.

- **`QtModelInstallCoordinator._done(self, generation, source, installed, error)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L70)) · decoradores: `Slot(int, str, object, str)`
  Actualiza estado: `self._task`. Colabora mediante: `Slot`, `self.busy_changed.emit`, `self.completed.emit`, `self.failed.emit`.

- **`QtModelInstallCoordinator.invalidate(self)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L80))
  Actualiza estado: `self._generation`.

- **`QtModelInstallCoordinator.wait_for_done(self, timeout_ms=-1)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L84))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `self._pool.waitForDone`.

- **`QtModelInstallCoordinator.close(self)`** ([código](../kernelft/ui/qt/controllers/model_install_coordinator.py#L87))
  Actualiza estado: `self._closed`. Colabora mediante: `self._pool.waitForDone`, `self.invalidate`.

<a id="archivo-kernelft-ui-qt-controllers-neural-edge-coordinator-py"></a>

## `kernelft/ui/qt/controllers/neural_edge_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/neural_edge_coordinator.py) · import: `kernelft.ui.qt.controllers.neural_edge_coordinator`.

Cancelable Qt coordination for full-resolution Neural Edge inference.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.neural_edge`, `kernelft.infrastructure.inference_stop`, `kernelft.infrastructure.neural_edge`, `kernelft.ui.qt.controllers.document_controller`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_NeuralSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L23).

#### Clase `_NeuralTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L29).

- **`_NeuralTask.__init__(self, mode: str, generation: int, document: ImageDocument, parameters: NeuralEdgeParameters, runtime: OnnxNeuralEdgeRuntime, cancel_event: Event) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L30))
  Actualiza estado: `self.cancel_event`, `self.digest`, `self.document`, `self.generation`, `self.image`, `self.metadata`, `self.mode`, `self.parameters`, `self.revision`, `self.runtime`, `self.signals`, `self.tile_size`. Colabora mediante: `_NeuralSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_NeuralTask.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L55)) · decoradores: `Slot()`
  Actualiza estado: `self.metadata`. Puede lanzar explícitamente: `NeuralEdgeCancelled`. Colabora mediante: `NeuralEdgeCancelled`, `Slot`, `asdict`, `getattr`, `hashlib.sha256`, `hexdigest`, `image.copy`, `list`, `memoryview`, `self.cancel_event.is_set`, `self.runtime.manager.resolve`, `self.runtime.process`, `self.signals.completed.emit`, `self.signals.failed.emit`, `type`.

#### Clase `_PreparationSignals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L122).

#### Clase `_PreparationTask`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L126).

- **`_PreparationTask.__init__(self, runtime, generation, configuration)`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L127))
  Actualiza estado: `self.configuration`, `self.generation`, `self.runtime`, `self.signals`. Colabora mediante: `_PreparationSignals`, `__init__`, `self.setAutoDelete`, `super`.

- **`_PreparationTask.run(self)`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L136)) · decoradores: `Slot()`
  Colabora mediante: `Slot`, `self.runtime.prepare`, `self.signals.completed.emit`, `type`.

#### Clase `QtNeuralEdgeCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L149).

- **`QtNeuralEdgeCoordinator.__init__(self, controller: QtDocumentController, runtime: OnnxNeuralEdgeRuntime, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L157))
  Actualiza estado: `self._cancel_event`, `self._closed`, `self._configuration`, `self._configuration_generation`, `self._generation`, `self._pending_preparation`, `self._pool`, `self._preparation_task`, `self._task`, `self._task_configuration_generation`, `self.controller`, `self.model_status`, `self.preview_metadata`, `self.runtime`. Colabora mediante: `QThreadPool`, `__init__`, `self._pool.setMaxThreadCount`, `super`.

- **`QtNeuralEdgeCoordinator.busy(self) -> bool`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L181)) · decoradores: `property`
  Devuelve `bool`.

- **`QtNeuralEdgeCoordinator.preparing(self) -> bool`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L185)) · decoradores: `property`
  Devuelve `bool`.

- **`QtNeuralEdgeCoordinator.configure(self, digest: str | None, *, threads: int, tile_size: int, enabled: bool=True, force: bool=False) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L188))
  Actualiza estado: `self._configuration`, `self._configuration_generation`, `self._pending_preparation`, `self.model_status`, `self.preview_metadata`. Colabora mediante: `self._start_preparation`, `self.cancel`, `self.model_status_changed.emit`.

- **`QtNeuralEdgeCoordinator._start_preparation(self) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L202))
  Actualiza estado: `self._pending_preparation`, `self._preparation_task`. Colabora mediante: `_PreparationTask`, `self._pool.start`, `task.signals.completed.connect`.

- **`QtNeuralEdgeCoordinator._prepared(self, generation: int, available: bool, message: str) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L215)) · decoradores: `Slot(int, bool, str)`
  Actualiza estado: `self._preparation_task`, `self.model_status`. Colabora mediante: `Slot`, `self._start_preparation`, `self.model_status_changed.emit`.

- **`QtNeuralEdgeCoordinator.request(self, mode: str, parameters: NeuralEdgeParameters) -> bool`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L222))
  Actualiza estado: `self._cancel_event`, `self._generation`, `self._task`, `self._task_configuration_generation`. Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `InferenceStop`, `ValueError`, `_NeuralTask`, `self._pool.start`, `self.busy_changed.emit`, `self.failed.emit`, `task.signals.completed.connect`, `task.signals.failed.connect`, `task.signals.progress.connect`.

- **`QtNeuralEdgeCoordinator.cancel(self) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L247))
  Colabora mediante: `self._cancel_event.set`.

- **`QtNeuralEdgeCoordinator._progress(self, generation: int, done: int, total: int) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L252)) · decoradores: `Slot(int, int, int)`
  Colabora mediante: `Slot`, `self.progress_changed.emit`.

- **`QtNeuralEdgeCoordinator._completed(self, mode: str, generation: int, document: ImageDocument, revision: int, parameters: NeuralEdgeParameters, digest: str, result: object) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L258)) · decoradores: `Slot(str, int, object, int, object, str, object)`
  Actualiza estado: `self._cancel_event`, `self._task`, `self.preview_metadata`. Colabora mediante: `NeuralEdgeOperation`, `Slot`, `getattr`, `self._cancel_event.is_set`, `self._start_preparation`, `self.busy_changed.emit`, `self.commit_succeeded.emit`, `self.controller.accept_edit_result`, `self.failed.emit`, `self.preview_ready.emit`, `type`.

- **`QtNeuralEdgeCoordinator._failed(self, mode: str, generation: int, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L307)) · decoradores: `Slot(str, int, str)`
  Actualiza estado: `self._cancel_event`, `self._task`. Colabora mediante: `Slot`, `self._start_preparation`, `self.busy_changed.emit`, `self.failed.emit`.

- **`QtNeuralEdgeCoordinator.wait_for_done(self, timeout_ms: int=-1) -> bool`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L319))
  Devuelve `bool`. Colabora mediante: `self._pool.waitForDone`.

- **`QtNeuralEdgeCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/neural_edge_coordinator.py#L322))
  Actualiza estado: `self._closed`, `self._pending_preparation`. Colabora mediante: `self._pool.clear`, `self._pool.waitForDone`, `self.cancel`.

<a id="archivo-kernelft-ui-qt-controllers-reconstruction-coordinator-py"></a>

## `kernelft/ui/qt/controllers/reconstruction_coordinator.py`

[Archivo](../kernelft/ui/qt/controllers/reconstruction_coordinator.py) · import: `kernelft.ui.qt.controllers.reconstruction_coordinator`.

Cancelable, revision-safe coordination for optional InstructIR reconstruction.

Dependencias internas: `kernelft.application.document`, `kernelft.application.reconstruction_pipeline`, `kernelft.application.reconstruction_request_policy`, `kernelft.domain.instructir`, `kernelft.infrastructure.inference_stop`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.ui.qt.controllers.document_controller`.

Consumido directamente por: `kernelft/ui/qt/controllers/__init__.py`.

#### Clase `_Signals`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L21).

#### Clase `_Task`

Base(s): `QRunnable`. [Código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L25).

- **`_Task.__init__(self, generation: int, mode: str, directory: Path | None, document: ImageDocument | None, prompt: str, runtime: InstructIRRuntime | None, planner: QwenPlanner | None, model_id: str | None, threads: int, token_limit: int, cancel: Event)`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L26))
  Actualiza estado: `self.cancel`, `self.directory`, `self.document`, `self.effective_prompt`, `self.generation`, `self.image`, `self.mode`, `self.model_id`, `self.planner`, `self.prompt`, `self.revision`, `self.runtime`, `self.signals`, `self.threads`, `self.token_limit`. Colabora mediante: `_Signals`, `__init__`, `normalize_restoration_prompt`, `self.setAutoDelete`, `super`.

- **`_Task.run(self) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L49)) · decoradores: `Slot()`
  Puede lanzar explícitamente: `ReconstructionCancelled`. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `InstructIRFiles.bundled`, `InstructIRFiles.from_directory`, `InstructIRRuntime`, `PlannerFiles.bundled`, `QwenPlanner`, `ReconstructionCancelled`, `Slot`, `created_planner.close`, `execute_plan`, `list`, `metadata.update`, `planner.start`, `self.cancel.is_set`, `self.image.copy`, `self.planner.plan`, `self.runtime.restore`, `self.signals.completed.emit`, `sum`, `type`.

#### Clase `QtReconstructionCoordinator`

Base(s): `QObject`. [Código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L104).

- **`QtReconstructionCoordinator.__init__(self, controller: QtDocumentController, *, threads: int=6, token_limit: int=200, parent: QObject | None=None) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L111))
  Actualiza estado: `self._cancel`, `self._closed`, `self._generation`, `self._pool`, `self._preview`, `self._stop_after_task`, `self._task`, `self.active_model_id`, `self.controller`, `self.planner`, `self.runtime`, `self.threads`, `self.token_limit`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `QThreadPool`, `ValueError`, `__init__`, `self._pool.setMaxThreadCount`, `super`.

- **`QtReconstructionCoordinator.busy(self) -> bool`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L132)) · decoradores: `property`
  Devuelve `bool`.

- **`QtReconstructionCoordinator.select_model(self, model_id: str | None) -> bool`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L135))
  Actualiza estado: `self._preview`, `self.active_model_id`, `self.planner`. Devuelve `bool`. Colabora mediante: `self._start`, `self._unload`, `self.failed.emit`, `self.model_status_changed.emit`, `self.planner.close`.

- **`QtReconstructionCoordinator._unload(self) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L158))
  Actualiza estado: `self._preview`, `self.active_model_id`, `self.planner`, `self.runtime`. Colabora mediante: `self.model_status_changed.emit`, `self.planner.close`.

- **`QtReconstructionCoordinator.configure_token_limit(self, value: int) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L167))
  Actualiza estado: `self._preview`, `self.token_limit`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`.

- **`QtReconstructionCoordinator.request(self, mode: str, prompt: str) -> bool`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L174))
  Puede lanzar explícitamente: `ValueError`. Devuelve `bool`. Colabora mediante: `ValueError`, `check_request`, `getattr`, `isinstance`, `len`, `normalize_restoration_prompt`, `prompt.strip`, `requests_resolution`, `self._commit`, `self._start`, `self.failed.emit`, `self.preview_ready.emit`, `str`, `validate_tokens`.

- **`QtReconstructionCoordinator._start(self, mode: str, directory: Path | None, document: ImageDocument | None, prompt: str) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L211))
  Actualiza estado: `self._cancel`, `self._generation`, `self._task`. Colabora mediante: `InferenceStop`, `_Task`, `self._pool.start`, `self.busy_changed.emit`, `task.signals.completed.connect`.

- **`QtReconstructionCoordinator.cancel(self) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L223))
  Actualiza estado: `self._stop_after_task`. Colabora mediante: `self._cancel.set`, `self._unload`, `self.planner.close`.

- **`QtReconstructionCoordinator._completed(self, generation: int, mode: str, payload: object, metadata: object, task: _Task, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L234)) · decoradores: `Slot(int, str, object, object, object, str)`
  Colabora mediante: `Slot`, `self._accept_completion`.

- **`QtReconstructionCoordinator._accept_completion(self, generation: int, mode: str, payload: object, metadata: object, task: _Task, error: str) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L246))
  Actualiza estado: `self._cancel`, `self._preview`, `self._stop_after_task`, `self._task`. Colabora mediante: `self._cancel.is_set`, `self._commit`, `self._unload`, `self.busy_changed.emit`, `self.failed.emit`, `self.model_status_changed.emit`, `self.preview_ready.emit`.

- **`QtReconstructionCoordinator._commit(self, document: ImageDocument, revision: int, prompt: str, token_limit: int, result: object) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L291))
  Actualiza estado: `self._preview`. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `InstructIROperation`, `document.current.copy`, `result.copy`, `self.commit_succeeded.emit`, `self.controller.accept_edit_result`, `self.failed.emit`, `type`.

- **`QtReconstructionCoordinator.close(self) -> None`** ([código](../kernelft/ui/qt/controllers/reconstruction_coordinator.py#L312))
  Actualiza estado: `self._closed`. Colabora mediante: `self._pool.clear`, `self._pool.waitForDone`, `self._unload`, `self.cancel`.

<a id="archivo-kernelft-ui-qt-main-window-py"></a>

## `kernelft/ui/qt/main_window.py`

[Archivo](../kernelft/ui/qt/main_window.py) · import: `kernelft.ui.qt.main_window`.

KernelFT main window: composition root of the Qt shell. MainWindow wires services, worker coordinators and pages together. Behaviour lives in ''kernelft.ui.qt.shell'', one module per responsibility: ======================== ================================================== ''shell.navigation'' page switching and navigation buttons ''shell.documents'' open/load an image and fan it out to every page ''shell.editor'' filter/tone/kernel drafts, previews, commits, history ''shell.zone'' zone selection gestures, overlay and grid policy ''shell.neural'' Neural Edge and Neural Reconstruction pages ''shell.export'' export to disk and save to gallery ''shell.settings'' applying preferences and themes at runtime ''shell.shortcuts'' window-wide keyboard commands and footer hints ''shell.layout'' widget construction and focus order ''shell.status'' footer text (pure functions) and its writer ======================== ================================================== The underscore methods kept below are stable entry points used by tests, tools and the shell parts themselves; each one delegates to the part that owns the behaviour.

Dependencias internas: `kernelft.application.document`, `kernelft.application.settings_service`, `kernelft.domain.protocols`, `kernelft.infrastructure.neural_edge`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.controllers.export_coordinator`, `kernelft.ui.qt.shell`, `kernelft.ui.qt.shell.documents`, `kernelft.ui.qt.shell.layout`, `kernelft.ui.qt.views`, `kernelft.ui.qt.visual_system`, `kernelft.ui.themes`.

Consumido directamente por: `kernelft/ui/qt/__init__.py`, `kernelft/ui/qt/app.py`, `kernelft/ui/qt/shell/base.py`, `kernelft/ui/qt/shell/layout.py`, `tests/test_filter_settings.py`, `tests/test_instructir_15.py`, `tests/test_neural_edge.py`, `tests/test_product_workflows.py`, `tests/test_qt_docs.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_gallery.py`, `tests/test_qt_kernel_editor.py`, `tests/test_qt_load_coordinator.py`, `tests/test_qt_phase3_regressions.py`, `tests/test_qt_raster_image_view.py`, `tests/test_qt_scharr_workflow.py`, `tests/test_qt_settings.py`, `tests/test_qt_shell.py`, `tests/test_qt_shortcuts.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_qt_undo_redo.py`, `tests/test_qt_updates.py`, `tests/test_qt_zone_selection.py`, `tests/test_reconstruction_qwen_pipeline.py`, `tools/reconstruction_qwen_qt_smoke.py`.

#### Clase `MainWindow`

Base(s): `QMainWindow`. [Código](../kernelft/ui/qt/main_window.py#L54).

Qt shell over the shared KernelFT core and workflows.

- **`MainWindow.__init__(self, document_controller: QtDocumentController | None=None, gallery_service: object | None=None, theme_manager: ThemeManager | None=None, settings_service: SettingsService | None=None, neural_edge_runtime: OnnxNeuralEdgeRuntime | None=None, neural_edge_model_manager: NeuralEdgeModelManager | None=None) -> None`** ([código](../kernelft/ui/qt/main_window.py#L59))
  Actualiza estado: `self._current_page`, `self._displayed_image`, `self.clock_label`, `self.document_controller`, `self.documents`, `self.edit_coordinator`, `self.editor`, `self.editor_inspector`, `self.export`, `self.export_coordinator`, `self.gallery_save_coordinator`, `self.gallery_service`, `self.header_bar`, `self.load_coordinator`, `self.navigator`, `self.neural_edge`, `self.neural_edge_coordinator`, `self.neural_edge_model_manager`, `self.neural_edge_runtime`, `self.reconstruction`, `self.reconstruction_coordinator`, `self.settings`, `self.settings_part`, `self.settings_service`, `self.shortcuts`, `self.status`, `self.status_bar`, `self.status_context_label`, `self.status_label`, `self.theme_manager`, `self.zone`. Puede lanzar explícitamente: `RuntimeError`. Colabora mediante: `AsciiHeaderBar`, `AsciiStatusBar`, `DocumentLifecycle`, `EditorWorkflow`, `ExportFlow`, `MemorySettingsRepository`, `NeuralEdgePresenter`, `PageNavigator`, `QVBoxLayout`, `QWidget`, `QtEditCoordinator`, `QtExportCoordinator`, `QtGallerySaveCoordinator`, `QtImageLoadCoordinator`, `QtNeuralEdgeCoordinator`, `QtReconstructionCoordinator`, `ReconstructionPresenter`, `RuntimeError`, `SettingsBridge`, `SettingsService`, `ShellShortcuts`, `StatusReporter`, `ThemeManager`, `ZoneInteraction`, `__init__`, `build_workbench`, `central.setObjectName`, `configure_focus_order`, `document_controller.configure_filter_visibility`, `document_controller.configure_zone_policy`, `self._apply_theme`, `self._show_page`, `self.documents.connect_coordinator`, `self.editor.connect_coordinator`, `self.export.connect_coordinators`, `self.neural_edge.connect_coordinator`, `self.neural_edge.sync_runtime`, `self.reconstruction.connect_coordinator`, `self.reconstruction.sync_settings`, `self.resize`, `self.setCentralWidget`, `self.setMinimumSize`, `self.setObjectName`, `self.setWindowTitle`, `self.shortcuts.install`, `self.shortcuts.install_commands`, `self.status_bar.findChild`, `self.status_bar.redo_requested.connect`, `self.status_bar.undo_requested.connect`, `shell.addWidget`, `shell.setContentsMargins`, `shell.setSpacing`, `super`.

- **`MainWindow._applied_theme_key(self) -> str`** ([código](../kernelft/ui/qt/main_window.py#L171)) · decoradores: `property`
  Devuelve `str`.

- **`MainWindow._zone_grid_visible(self) -> bool`** ([código](../kernelft/ui/qt/main_window.py#L175)) · decoradores: `property`
  Devuelve `bool`.

- **`MainWindow._zone_grid_visible(self, visible: bool) -> None`** ([código](../kernelft/ui/qt/main_window.py#L179)) · decoradores: `_zone_grid_visible.setter`
  Actualiza estado: `self.zone.grid_visible`. Colabora mediante: `bool`.

- **`MainWindow._empty_state(text: str, object_name: str) -> QLabel`** ([código](../kernelft/ui/qt/main_window.py#L183)) · decoradores: `staticmethod`
  Devuelve `QLabel`. Colabora mediante: `empty_state`.

- **`MainWindow._typing_focus() -> bool`** ([código](../kernelft/ui/qt/main_window.py#L187)) · decoradores: `staticmethod`
  Devuelve `bool`. Colabora mediante: `QApplication.focusWidget`, `isinstance`.

- **`MainWindow.request_load(self, path: Path) -> bool`** ([código](../kernelft/ui/qt/main_window.py#L193))
  Devuelve `bool`. Colabora mediante: `self.documents.request_load`.

- **`MainWindow.load_path(self, path: Path) -> bool`** ([código](../kernelft/ui/qt/main_window.py#L196))
  Devuelve `bool`. Colabora mediante: `self.documents.load_path`.

- **`MainWindow._present_document(self, path: Path, document: ImageDocument) -> None`** ([código](../kernelft/ui/qt/main_window.py#L199))
  Colabora mediante: `self.documents.present_document`.

- **`MainWindow._request_page(self, page: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L202))
  Colabora mediante: `self.navigator.request_page`.

- **`MainWindow._show_page(self, page: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L205))
  Colabora mediante: `self.navigator.show_page`.

- **`MainWindow._open_gallery_item(self, item: object) -> None`** ([código](../kernelft/ui/qt/main_window.py#L208))
  Colabora mediante: `self.navigator.open_gallery_destination`.

- **`MainWindow._open_gallery_item_neural(self, item: object) -> None`** ([código](../kernelft/ui/qt/main_window.py#L211))
  Colabora mediante: `self.navigator.open_gallery_destination`.

- **`MainWindow._open_gallery_item_reconstruction(self, item: object) -> None`** ([código](../kernelft/ui/qt/main_window.py#L214))
  Colabora mediante: `self.navigator.open_gallery_destination`.

- **`MainWindow._mode_changed(self, mode: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L217))
  Colabora mediante: `self.editor.mode_changed`.

- **`MainWindow._apply_kernel(self, save: bool=False) -> None`** ([código](../kernelft/ui/qt/main_window.py#L220))
  Colabora mediante: `self.editor.apply_kernel`.

- **`MainWindow._apply_zone(self, save: bool=False) -> None`** ([código](../kernelft/ui/qt/main_window.py#L223))
  Colabora mediante: `self.editor.apply_zone`.

- **`MainWindow._undo(self) -> None`** ([código](../kernelft/ui/qt/main_window.py#L226))
  Colabora mediante: `self.editor.request_history`.

- **`MainWindow._redo(self) -> None`** ([código](../kernelft/ui/qt/main_window.py#L229))
  Colabora mediante: `self.editor.request_history`.

- **`MainWindow._sync_history_actions(self) -> None`** ([código](../kernelft/ui/qt/main_window.py#L232))
  Colabora mediante: `self.editor.sync_history_actions`.

- **`MainWindow._update_zone_overlay(self) -> None`** ([código](../kernelft/ui/qt/main_window.py#L235))
  Colabora mediante: `self.zone.update_overlay`.

- **`MainWindow._zone_pointer_event(self, action: str, point: object) -> None`** ([código](../kernelft/ui/qt/main_window.py#L238))
  Colabora mediante: `self.zone.pointer_event`.

- **`MainWindow._open_save_dialog(self, image: ImageArray) -> None`** ([código](../kernelft/ui/qt/main_window.py#L241))
  Colabora mediante: `self.export.open_save_dialog`.

- **`MainWindow._neural_apply_requested(self, parameters: object) -> None`** ([código](../kernelft/ui/qt/main_window.py#L244))
  Colabora mediante: `self.neural_edge.apply_requested`.

- **`MainWindow._preview_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L247))
  Colabora mediante: `self.settings_part.preview_theme`.

- **`MainWindow._apply_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L250))
  Colabora mediante: `self.settings_part.apply_theme`.

- **`MainWindow._select_recent_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/main_window.py#L253))
  Colabora mediante: `self.settings_part.select_recent_theme`.

- **`MainWindow.closeEvent(self, event: QCloseEvent) -> None`** ([código](../kernelft/ui/qt/main_window.py#L258))
  Colabora mediante: `closeEvent`, `coordinator.close`, `hasattr`, `self.export_coordinator.close`, `self.gallery_view.close`, `self.settings_view.model_jobs.close`, `super`.

<a id="archivo-kernelft-ui-qt-shell---init---py"></a>

## `kernelft/ui/qt/shell/__init__.py`

[Archivo](../kernelft/ui/qt/shell/__init__.py) · import: `kernelft.ui.qt.shell`.

Responsibilities of the main window, split into one object per concern.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.shell.documents`, `kernelft.ui.qt.shell.editor`, `kernelft.ui.qt.shell.export`, `kernelft.ui.qt.shell.navigation`, `kernelft.ui.qt.shell.neural`, `kernelft.ui.qt.shell.settings`, `kernelft.ui.qt.shell.shortcuts`, `kernelft.ui.qt.shell.status`, `kernelft.ui.qt.shell.zone`.

Consumido directamente por: `kernelft/ui/qt/main_window.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-shell-base-py"></a>

## `kernelft/ui/qt/shell/base.py`

[Archivo](../kernelft/ui/qt/shell/base.py) · import: `kernelft.ui.qt.shell.base`.

Shared base for the objects that split MainWindow by responsibility.

Dependencias internas: `kernelft.ui.qt.main_window`, `kernelft.ui.qt.shell.status`.

Consumido directamente por: `kernelft/ui/qt/shell/documents.py`, `kernelft/ui/qt/shell/editor.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/shell/navigation.py`, `kernelft/ui/qt/shell/neural.py`, `kernelft/ui/qt/shell/settings.py`, `kernelft/ui/qt/shell/shortcuts.py`, `kernelft/ui/qt/shell/zone.py`.

#### Clase `ShellPart`

Base(s): `object`. [Código](../kernelft/ui/qt/shell/base.py#L13).

A slice of MainWindow behaviour. Each part owns the state and handlers of one responsibility (navigation, editor edits, zone selection...). Parts reach widgets and sibling parts through the window, which stays the composition root. MainWindow keeps thin delegating methods for the entry points used by tests, tools and other parts.

- **`ShellPart.__init__(self, window: MainWindow) -> None`** ([código](../kernelft/ui/qt/shell/base.py#L22))
  Actualiza estado: `self.window`.

- **`ShellPart.controller(self)`** ([código](../kernelft/ui/qt/shell/base.py#L26)) · decoradores: `property`
  Devuelve un resultado calculado o una decisión de salida.

- **`ShellPart.history_context(self, draft: str | None=None) -> str`** ([código](../kernelft/ui/qt/shell/base.py#L29))
  Devuelve `str`. Colabora mediante: `history_context`.

- **`ShellPart.page_context(self, detail: str | None=None) -> str`** ([código](../kernelft/ui/qt/shell/base.py#L35))
  Describe the visible page without discarding editor history context. Devuelve `str`. Colabora mediante: `page_context`, `self.history_context`.

<a id="archivo-kernelft-ui-qt-shell-documents-py"></a>

## `kernelft/ui/qt/shell/documents.py`

[Archivo](../kernelft/ui/qt/shell/documents.py) · import: `kernelft.ui.qt.shell.documents`.

Opening images: file dialog, asynchronous load, and fan-out to every page.

Datos/constantes del módulo: `IMAGE_FILTER`.

Dependencias internas: `kernelft.application.document`, `kernelft.ui.messages`, `kernelft.ui.qt.shell.base`.

Consumido directamente por: `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/__init__.py`.

#### Clase `DocumentLifecycle`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/documents.py#L18).

- **`DocumentLifecycle.connect_coordinator(self, coordinator) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L19))
  Colabora mediante: `coordinator.document_loaded.connect`, `coordinator.load_failed.connect`.

- **`DocumentLifecycle.choose_image(self) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L23))
  Colabora mediante: `Path`, `QFileDialog.getOpenFileName`, `self._initial_folder`, `self._remember_folder`, `self.request_load`, `str`.

- **`DocumentLifecycle._initial_folder(self) -> Path`** ([código](../kernelft/ui/qt/shell/documents.py#L32))
  Devuelve `Path`. Colabora mediante: `Path`, `Path.cwd`, `candidate.is_dir`, `settings.extra.get`, `str`.

- **`DocumentLifecycle._remember_folder(self, folder: Path) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L41))
  Colabora mediante: `dict`, `replace`, `str`, `w.settings_service.repository.save`.

- **`DocumentLifecycle.show_loading(self, path: Path) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L55))
  Colabora mediante: `hasattr`, `w._current_page.upper`, `w.edit_coordinator.cancel_all`, `w.editor_preview.set_loading`, `w.neural_edge_view.show_error`, `w.status.show`.

- **`DocumentLifecycle.request_load(self, path: Path) -> bool`** ([código](../kernelft/ui/qt/shell/documents.py#L66))
  Queue interactive decoding without blocking the Qt event loop. Devuelve `bool`. Colabora mediante: `self.show_loading`, `w.load_coordinator.load`.

- **`DocumentLifecycle.load_path(self, path: Path) -> bool`** ([código](../kernelft/ui/qt/shell/documents.py#L75))
  Synchronous load/display seam for tests and screenshot composition. Devuelve `bool`. Colabora mediante: `controller.load_path`, `self.present_load_error`, `self.show_loading`, `self.window._present_document`, `type`.

- **`DocumentLifecycle.present_document(self, path: Path, document: ImageDocument) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L89))
  Colabora mediante: `document.current.copy`, `hasattr`, `self.page_context`, `w._sync_history_actions`, `w.edit_coordinator.cancel_all`, `w.editor.reset_tone_retention`, `w.editor_inspector.set_document_available`, `w.editor_inspector.set_mode`, `w.editor_inspector.sync_from_controller`, `w.editor_preview.clear_overlay`, `w.editor_preview.set_selection_enabled`, `w.editor_preview.show_image`, `w.neural_edge_view.set_document`, `w.reconstruction_view.clear_history_pair`, `w.reconstruction_view.set_document`, `w.status.show`, `w.workspace_panel.set_title`.

- **`DocumentLifecycle.present_load_error(self, path: Path, error: str) -> None`** ([código](../kernelft/ui/qt/shell/documents.py#L112))
  Colabora mediante: `MessageCatalog.single_line`, `hasattr`, `self.page_context`, `w.editor_preview.show_error`, `w.neural_edge_view.show_error`, `w.reconstruction_view.show_error`, `w.status.show`.

<a id="archivo-kernelft-ui-qt-shell-editor-py"></a>

## `kernelft/ui/qt/shell/editor.py`

[Archivo](../kernelft/ui/qt/shell/editor.py) · import: `kernelft.ui.qt.shell.editor`.

Editor page workflow: filter, tone and kernel drafts, previews, commits and history.

Datos/constantes del módulo: `_WORKSPACE_TITLES`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.domain.protocols`, `kernelft.ui.messages`, `kernelft.ui.qt.shell.base`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

- **`operation_contains_tone(operation: EditOperation) -> bool`** ([código](../kernelft/ui/qt/shell/editor.py#L22))
  Devuelve `bool`. Colabora mediante: `any`, `isinstance`, `operation_contains_tone`.

#### Clase `EditorWorkflow`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/editor.py#L30).

- **`EditorWorkflow.__init__(self, window) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L31))
  Actualiza estado: `self.keep_tone_parameters`, `self.retained_tone_values`, `self.save_kernel_after_commit`, `self.save_zone_after_commit`, `self.tone_values_for_commit`. Colabora mediante: `__init__`, `super`.

- **`EditorWorkflow.connect_inspector(self, inspector) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L41))
  Colabora mediante: `inspector.apply_filter_requested.connect`, `inspector.apply_kernel_requested.connect`, `inspector.apply_tone_requested.connect`, `inspector.apply_zone_requested.connect`, `inspector.discard_tone_requested.connect`, `inspector.filter_changed.connect`, `inspector.filter_parameter_changed.connect`, `inspector.kernel_cell_changed.connect`, `inspector.kernel_cell_selected.connect`, `inspector.kernel_editor.zone_requested.connect`, `inspector.kernel_parameter_changed.connect`, `inspector.kernel_preset_changed.connect`, `inspector.kernel_size_changed.connect`, `inspector.mode_changed.connect`, `inspector.reset_filter_requested.connect`, `inspector.save_gallery_requested.connect`, `inspector.tone_parameter_changed.connect`, `inspector.tone_retention_changed.connect`, `inspector.zone_clear_requested.connect`, `inspector.zone_custom_size_requested.connect`, `inspector.zone_editor.kernel_requested.connect`, `inspector.zone_filter_changed.connect`, `inspector.zone_filter_parameter_changed.connect`, `inspector.zone_grid_visibility_changed.connect`, `inspector.zone_invert_requested.connect`, `inspector.zone_mode_changed.connect`, `inspector.zone_reset_filter_requested.connect`, `inspector.zone_select_all_requested.connect`.

- **`EditorWorkflow.connect_coordinator(self, coordinator) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L73))
  Colabora mediante: `coordinator.busy_changed.connect`, `coordinator.commit_failed.connect`, `coordinator.commit_started.connect`, `coordinator.commit_succeeded.connect`, `coordinator.history_failed.connect`, `coordinator.history_started.connect`, `coordinator.history_succeeded.connect`, `coordinator.preview_failed.connect`, `coordinator.preview_ready.connect`.

- **`EditorWorkflow.reset_tone_retention(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L84))
  Actualiza estado: `self.retained_tone_values`, `self.tone_values_for_commit`.

- **`EditorWorkflow.schedule_pending_preview(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L90))
  Colabora mediante: `controller.pending_preview_operation`, `self.history_context`, `self.present_error`, `type`, `w._update_zone_overlay`, `w.edit_coordinator.schedule_preview`, `w.editor_preview.show_committed`, `w.status.context`.

- **`EditorWorkflow.present_preview(self, operation: EditOperation, image: ImageArray) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L112))
  Colabora mediante: `image.copy`, `self.history_context`, `w._update_zone_overlay`, `w.editor_preview.show_preview`, `w.status.show`.

- **`EditorWorkflow._run(self, change, on_error=None) -> bool`** ([código](../kernelft/ui/qt/shell/editor.py#L121))
  Apply a controller change; report ValueError through the editor. Devuelve `bool`. Colabora mediante: `change`, `on_error`, `self.present_error`, `str`.

- **`EditorWorkflow.filter_changed(self, name: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L132))
  Colabora mediante: `controls.set_selected`, `controls.sync_current`, `inspector.clear_error`, `self._run`, `self.schedule_pending_preview`.

- **`EditorWorkflow._both_filter_controls(self)`** ([código](../kernelft/ui/qt/shell/editor.py#L148))
  Devuelve un resultado calculado o una decisión de salida.

- **`EditorWorkflow.filter_parameter_changed(self, key: str, value: object) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L154))
  Colabora mediante: `controls.set_error`, `controls.sync_current`, `self._both_filter_controls`, `self._run`, `self.schedule_pending_preview`.

- **`EditorWorkflow.filter_parameter_changed.<local>.show_inline(message: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L159))
  Colabora mediante: `controls.set_error`, `controls.sync_current`, `self._both_filter_controls`.

- **`EditorWorkflow.reset_filter_parameters(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L171))
  Colabora mediante: `controls.set_error`, `controls.sync_current`, `self._both_filter_controls`, `self._run`, `self.schedule_pending_preview`.

- **`EditorWorkflow.tone_parameter_changed(self, key: str, value: object) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L180))
  Colabora mediante: `inspector.clear_error`, `inspector.tone_controls.sync_values`, `self._run`, `self.schedule_pending_preview`.

- **`EditorWorkflow.tone_parameter_changed.<local>.change() -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L186))
  Colabora mediante: `controller.seed_tone_values`, `controller.set_tone_value`.

- **`EditorWorkflow.tone_parameter_changed.<local>.resync(_message: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L191))
  Colabora mediante: `inspector.tone_controls.sync_values`.

- **`EditorWorkflow.tone_retention_changed(self, enabled: bool) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L202))
  Actualiza estado: `self.keep_tone_parameters`, `self.retained_tone_values`. Colabora mediante: `bool`, `dict`, `inspector.tone_controls.sync_values`.

- **`EditorWorkflow.mode_changed(self, mode: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L213))
  Colabora mediante: `_WORKSPACE_TITLES.get`, `controller.selected_filter_for`, `inspector.clear_error`, `inspector.filter_controls.set_selected`, `inspector.filter_controls.sync_current`, `inspector.zone_editor.sync_from_controller`, `self._run`, `self.schedule_pending_preview`, `w.editor_preview.set_selection_enabled`, `w.workspace_panel.set_title`.

- **`EditorWorkflow._kernel_changed(self, change, *, inline_error: bool, resize_editor: bool) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L230))
  Colabora mediante: `controller.kernel_matrix`, `inspector.clear_error`, `inspector.kernel_editor.clear_error`, `inspector.kernel_editor.set_size`, `self._run`, `self.schedule_pending_preview`.

- **`EditorWorkflow._kernel_changed.<local>.show_inline(message: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L236))
  Colabora mediante: `inspector.kernel_editor.show_error`.

- **`EditorWorkflow.kernel_size_changed(self, size: int) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L252))
  Colabora mediante: `self._kernel_changed`.

- **`EditorWorkflow.kernel_preset_changed(self, name: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L255))
  Colabora mediante: `self._kernel_changed`.

- **`EditorWorkflow.kernel_cell_changed(self, row: int, column: int, value: object) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L258))
  Colabora mediante: `self._kernel_changed`.

- **`EditorWorkflow.kernel_parameter_changed(self, key: str, value: object) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L263))
  Colabora mediante: `self._kernel_changed`.

- **`EditorWorkflow.kernel_cell_selected(self, row: int, column: int) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L268))
  Actualiza estado: `self.controller.selected_kernel_cell`.

- **`EditorWorkflow._commit_operation(self, build, *, save: bool=False) -> EditOperation | None`** ([código](../kernelft/ui/qt/shell/editor.py#L274))
  Build the operation to commit, or report why it cannot be committed. Devuelve `EditOperation | None`. Colabora mediante: `build`, `self.present_warning`, `str`.

- **`EditorWorkflow.apply_kernel(self, save: bool=False) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L289))
  Actualiza estado: `self.save_kernel_after_commit`. Colabora mediante: `bool`, `self._commit_operation`, `self.window.edit_coordinator.request_commit`.

- **`EditorWorkflow.apply_zone(self, save: bool=False) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L297))
  Actualiza estado: `self.save_zone_after_commit`. Colabora mediante: `bool`, `self._commit_operation`, `self.window.edit_coordinator.request_commit`.

- **`EditorWorkflow.apply_filter(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L305))
  Colabora mediante: `self._commit_operation`, `self.window.edit_coordinator.request_commit`.

- **`EditorWorkflow.apply_tone(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L310))
  Actualiza estado: `self.tone_values_for_commit`. Colabora mediante: `dict`, `self._commit_operation`, `self.window.edit_coordinator.request_commit`.

- **`EditorWorkflow.discard_tone(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L320))
  Colabora mediante: `controller.reset_tone`, `document.current.copy`, `self.history_context`, `self.schedule_pending_preview`, `w.edit_coordinator.cancel_previews`, `w.editor_inspector.clear_error`, `w.editor_inspector.tone_controls.sync_values`, `w.editor_preview.show_committed`, `w.status.show`.

- **`EditorWorkflow.commit_started(self, label: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L338))
  Colabora mediante: `self.history_context`, `self.window.status.show`.

- **`EditorWorkflow.commit_succeeded(self, document: ImageDocument, operation: EditOperation) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L341))
  Actualiza estado: `self.retained_tone_values`, `self.save_kernel_after_commit`, `self.save_zone_after_commit`, `self.tone_values_for_commit`. Colabora mediante: `dict`, `document.current.copy`, `isinstance`, `operation_contains_tone`, `self.history_context`, `self.schedule_pending_preview`, `w._open_save_dialog`, `w._sync_history_actions`, `w._update_zone_overlay`, `w.editor_inspector.sync_from_controller`, `w.editor_inspector.tone_controls.set_values`, `w.editor_preview.show_committed`, `w.status.show`.

- **`EditorWorkflow.request_history(self, direction: str, *, from_button: bool=False) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L375))
  Colabora mediante: `w._typing_focus`, `w.edit_coordinator.request_history`.

- **`EditorWorkflow.history_started(self, label: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L386))
  Colabora mediante: `self.history_context`, `self.page_context`, `w.status.show`.

- **`EditorWorkflow.history_succeeded(self, document: ImageDocument, label: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L395))
  Colabora mediante: `document.current.copy`, `self.history_context`, `self.page_context`, `w._sync_history_actions`, `w._update_zone_overlay`, `w.editor_inspector.sync_from_controller`, `w.editor_preview.show_committed`, `w.reconstruction_view.set_document`, `w.status.show`.

- **`EditorWorkflow.sync_history_actions(self) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L409))
  Colabora mediante: `bool`, `hasattr`, `w.export.sync_actions`, `w.reconstruction_view.set_history_actions`, `w.redo_action.setEnabled`, `w.status_bar.redo_button.setEnabled`, `w.status_bar.undo_button.setEnabled`, `w.undo_action.setEnabled`.

- **`EditorWorkflow.busy_changed(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L434))
  Colabora mediante: `w._sync_history_actions`, `w.editor_inspector.set_busy`, `w.editor_preview.open_button.setEnabled`.

- **`EditorWorkflow.present_warning(self, warning: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L441))
  Colabora mediante: `self.history_context`, `w.editor_inspector.show_error`, `w.status.show`.

- **`EditorWorkflow.present_error(self, error: str) -> None`** ([código](../kernelft/ui/qt/shell/editor.py#L447))
  Colabora mediante: `controller.document.current.copy`, `self.history_context`, `w.editor_inspector.show_error`, `w.editor_preview.show_committed`, `w.status.show`.

<a id="archivo-kernelft-ui-qt-shell-export-py"></a>

## `kernelft/ui/qt/shell/export.py`

[Archivo](../kernelft/ui/qt/shell/export.py) · import: `kernelft.ui.qt.shell.export`.

Getting images out: export to disk and save to the managed gallery.

Datos/constantes del módulo: `EXPORT_FILTERS`.

Dependencias internas: `kernelft.application.image_export`, `kernelft.domain.models`, `kernelft.domain.protocols`, `kernelft.ui.messages`, `kernelft.ui.qt.shell.base`, `kernelft.ui.qt.views`, `kernelft.ui.qt.views.settings_view`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`, `tests/test_shell_status.py`.

- **`export_path(value: str, selected_filter: str) -> Path`** ([código](../kernelft/ui/qt/shell/export.py#L20))
  Add the extension implied by the chosen dialog filter when the user typed none. Devuelve `Path`. Colabora mediante: `Path`, `path.with_suffix`, `selected_filter.startswith`.

#### Clase `ExportFlow`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/export.py#L33).

- **`ExportFlow.connect_coordinators(self) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L34))
  Colabora mediante: `w.export_coordinator.busy_changed.connect`, `w.export_coordinator.completed.connect`, `w.gallery_save_coordinator.busy_changed.connect`, `w.gallery_save_coordinator.failed.connect`, `w.gallery_save_coordinator.saved.connect`.

- **`ExportFlow.displayed_or_current(self) -> ImageArray | None`** ([código](../kernelft/ui/qt/shell/export.py#L43))
  Devuelve `ImageArray | None`.

- **`ExportFlow.sync_actions(self) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L53))
  Colabora mediante: `hasattr`, `w.editor_preview.export_button.setEnabled`, `w.export_action.setEnabled`.

- **`ExportFlow.export_current(self) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L64))
  Colabora mediante: `self.choose_export`, `self.displayed_or_current`, `w.gallery_view.export_selected`.

- **`ExportFlow.export_gallery_item(self, item) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L75))
  Colabora mediante: `self.choose_export`.

- **`ExportFlow.choose_export(self, source, filename: str) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L79))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ExportRequest`, `ImageFormat.from_path`, `Path`, `QFileDialog.getSaveFileName`, `ValueError`, `export_path`, `getattr`, `is_relative_to`, `path.exists`, `path.resolve`, `resolve`, `self._confirm_replace`, `self.completed`, `self.page_context`, `str`, `w.export_coordinator.save`, `w.status.show`.

- **`ExportFlow._confirm_replace(self, path: Path) -> bool`** ([código](../kernelft/ui/qt/shell/export.py#L102))
  Devuelve `bool`. Colabora mediante: `SettingsDecisionDialog`, `dialog.exec`.

- **`ExportFlow.completed(self, path, error) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L111))
  Colabora mediante: `self.page_context`, `self.window.status.show`.

- **`ExportFlow.save_editor_to_gallery(self) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L119))
  Colabora mediante: `self.displayed_or_current`, `w._open_save_dialog`, `w.editor.present_warning`.

- **`ExportFlow.open_save_dialog(self, image: ImageArray) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L129))
  Colabora mediante: `ImageFormat`, `SaveGalleryDialog`, `dialog.exec`, `self.history_context`, `w.editor.present_warning`, `w.gallery_save_coordinator.save`, `w.status.context`, `w.status.show`.

- **`ExportFlow.gallery_saved(self, item: object) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L147))
  Colabora mediante: `getattr`, `self.history_context`, `self.window.status.show`.

- **`ExportFlow.gallery_save_failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L151))
  Colabora mediante: `self.window.editor.present_error`.

- **`ExportFlow.gallery_save_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/shell/export.py#L154))
  Colabora mediante: `w.editor_inspector.set_save_available`.

<a id="archivo-kernelft-ui-qt-shell-layout-py"></a>

## `kernelft/ui/qt/shell/layout.py`

[Archivo](../kernelft/ui/qt/shell/layout.py) · import: `kernelft.ui.qt.shell.layout`.

Widget construction for the main window: navigation column, page stack, focus order. These builders only create widgets, store them on the window and connect view signals to the shell parts. They hold no behaviour of their own.

Dependencias internas: `kernelft`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/ui/qt/main_window.py`.

- **`empty_state(text: str, object_name: str) -> QLabel`** ([código](../kernelft/ui/qt/shell/layout.py#L26))
  Devuelve `QLabel`. Colabora mediante: `QLabel`, `label.setAlignment`, `label.setObjectName`, `label.setProperty`.

- **`build_workbench(w: MainWindow) -> QWidget`** ([código](../kernelft/ui/qt/shell/layout.py#L34))
  Devuelve `QWidget`. Colabora mediante: `QHBoxLayout`, `QStackedWidget`, `QWidget`, `_build_editor_area`, `_build_pages`, `build_navigation`, `button.clicked.connect`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `w.navigation_buttons.items`, `w.page_stack.addWidget`, `w.page_stack.setObjectName`, `w.page_stack.setProperty`, `workbench.setObjectName`.

- **`_build_editor_area(w: MainWindow) -> QWidget`** ([código](../kernelft/ui/qt/shell/layout.py#L55))
  Devuelve `QWidget`. Colabora mediante: `AsciiPanel`, `EditorInspectorPane`, `EditorPreviewPane`, `QHBoxLayout`, `QSplitter`, `QWidget`, `addWidget`, `editor_area.setObjectName`, `editor_layout.addWidget`, `editor_layout.setContentsMargins`, `editor_layout.setSpacing`, `empty_state`, `setContentsMargins`, `w.editor.connect_inspector`, `w.editor_container.layout`, `w.editor_inspector.set_save_available`, `w.editor_inspector.zone_editor.set_custom_grid_policy`, `w.editor_inspector.zone_editor.set_grid_visible`, `w.editor_preview.export_requested.connect`, `w.editor_preview.open_button.setEnabled`, `w.editor_preview.open_requested.connect`, `w.editor_preview.pointer_event.connect`, `w.editor_splitter.addWidget`, `w.editor_splitter.setChildrenCollapsible`, `w.editor_splitter.setHandleWidth`, `w.editor_splitter.setObjectName`, `w.editor_splitter.setSizes`, `w.editor_splitter.setStretchFactor`, `w.inspector_container.layout`, `w.inspector_panel.setMaximumWidth`, `w.inspector_panel.setMinimumWidth`.

- **`_build_pages(w: MainWindow) -> None`** ([código](../kernelft/ui/qt/shell/layout.py#L115))
  Colabora mediante: `DocsView`, `GalleryView`, `NeuralEdgeView`, `ReconstructionView`, `SettingsView`, `getattr`, `w.docs_view.back_requested.connect`, `w.docs_view.topic_changed.connect`, `w.gallery_view.export_requested.connect`, `w.gallery_view.open_neural_requested.connect`, `w.gallery_view.open_reconstruction_requested.connect`, `w.gallery_view.open_requested.connect`, `w.gallery_view.status_message.connect`, `w.neural_edge.connect`, `w.page_stack.addWidget`, `w.reconstruction.connect`, `w.settings_part.connect`.

- **`_fixed_panel(title: str, object_name: str, body_name: str) -> AsciiPanel`** ([código](../kernelft/ui/qt/shell/layout.py#L145))
  Devuelve `AsciiPanel`. Colabora mediante: `AsciiPanel`, `panel.setSizePolicy`.

- **`build_navigation(w: MainWindow) -> QWidget`** ([código](../kernelft/ui/qt/shell/layout.py#L151))
  Devuelve `QWidget`. Colabora mediante: `AsciiActionButton`, `AsciiNavList`, `QLabel`, `QVBoxLayout`, `QWidget`, `_fixed_panel`, `brand.setAlignment`, `brand.setObjectName`, `brand_panel.body_layout.addWidget`, `brand_panel.body_layout.setContentsMargins`, `button.clicked.connect`, `layout.addStretch`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `navigation.setMaximumWidth`, `navigation.setMinimumWidth`, `navigation.setObjectName`, `navigation.setSizePolicy`, `neural_panel.body_layout.addWidget`, `range`, `recent_panel.body_layout.addWidget`, `reconstruction_panel.body_layout.addWidget`, `release_panel.body_layout.addWidget`, `w.changelog_button.clicked.connect`, `w.neural_edge_navigation_button.clicked.connect`, `w.recent_theme_buttons.append`, `w.reconstruction_navigation_button.clicked.connect`, `w.settings_part.refresh_recent_themes`.

- **`configure_focus_order(w: MainWindow) -> None`** ([código](../kernelft/ui/qt/shell/layout.py#L213))
  Keep Tab/Shift+Tab traversal deliberate across each native page. Colabora mediante: `QWidget.setTabOrder`, `chain.extend`, `w.docs_view._topic_buttons.values`, `w.navigation_buttons.values`, `w.settings_view._category_buttons.values`, `zip`.

<a id="archivo-kernelft-ui-qt-shell-navigation-py"></a>

## `kernelft/ui/qt/shell/navigation.py`

[Archivo](../kernelft/ui/qt/shell/navigation.py) · import: `kernelft.ui.qt.shell.navigation`.

Page switching between Editor, Gallery, Docs, Settings and the neural workspaces.

Datos/constantes del módulo: `PAGES`, `_NAV_LABELS`.

Dependencias internas: `kernelft.ui.messages`, `kernelft.ui.qt.shell.base`, `kernelft.ui.qt.shell.status`, `kernelft.ui.qt.views.updates_dialog`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

#### Clase `PageNavigator`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/navigation.py#L17).

- **`PageNavigator.request_page(self, page: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L18))
  User-initiated navigation: respects unsaved Settings drafts. Colabora mediante: `self.show_page`, `w.settings_view.confirm_leave`.

- **`PageNavigator.show_page(self, page: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L27))
  Colabora mediante: `PAGES.index`, `getattr`, `self._sync_navigation_buttons`, `w._sync_history_actions`, `w.apply_action.setEnabled`, `w.page_stack.setCurrentIndex`, `w.shortcuts.refresh_help`, `w.zone.leave_interaction`.

- **`PageNavigator._sync_navigation_buttons(self, page: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L45))
  Colabora mediante: `_set_active`, `w.navigation_buttons.items`.

- **`PageNavigator._enter_editor(self, _previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L54))
  Colabora mediante: `self.history_context`, `w._update_zone_overlay`, `w.editor_inspector.set_mode`, `w.status.context`.

- **`PageNavigator._enter_gallery(self, _previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L62))
  Colabora mediante: `self.window.gallery_view.reload`, `self.window.status.show`.

- **`PageNavigator._enter_docs(self, _previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L66))
  Colabora mediante: `w.docs_view.active_topic.upper`, `w.docs_view.focus_first_topic`, `w.status.show`.

- **`PageNavigator._enter_settings(self, previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L73))
  Colabora mediante: `w.settings_part.pending_changed`, `w.settings_view.begin_session`, `w.status.level_label.setText`.

- **`PageNavigator._enter_neural_edge(self, _previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L80))
  Colabora mediante: `neural_edge_context`, `w.neural_edge.refresh`, `w.status.show`.

- **`PageNavigator._enter_reconstruction(self, _previous: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L87))
  Colabora mediante: `self.page_context`, `w.reconstruction.refresh`, `w.status.show`.

- **`PageNavigator.open_gallery_destination(self, item: object, destination: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L94))
  Colabora mediante: `getattr`, `isinstance`, `self.show_page`, `self.window.request_load`.

- **`PageNavigator.docs_topic_changed(self, key: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L101))
  Colabora mediante: `key.upper`, `self.window.status.show`.

- **`PageNavigator.gallery_status_message(self, message: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L106))
  Colabora mediante: `MessageCatalog.single_line`, `self.window.status.show`.

- **`PageNavigator.open_updates(self) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L111))
  Colabora mediante: `UpdatesDialog`, `dialog.deleteLater`, `dialog.exec`.

- **`_set_active(button, active: bool, label: str) -> None`** ([código](../kernelft/ui/qt/shell/navigation.py#L119))
  Colabora mediante: `button.setProperty`, `button.setText`, `button.style`, `polish`, `unpolish`.

<a id="archivo-kernelft-ui-qt-shell-neural-py"></a>

## `kernelft/ui/qt/shell/neural.py`

[Archivo](../kernelft/ui/qt/shell/neural.py) · import: `kernelft.ui.qt.shell.neural`.

Neural Edge and Neural Reconstruction pages: requests, results and exclusivity.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.neural_edge`, `kernelft.domain.operations`, `kernelft.domain.protocols`, `kernelft.ui.messages`, `kernelft.ui.qt.shell.base`, `kernelft.ui.qt.shell.status`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

- **`_failure_level(error: str) -> str`** ([código](../kernelft/ui/qt/shell/neural.py#L15))
  Devuelve `str`.

#### Clase `NeuralEdgePresenter`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/neural.py#L19).

- **`NeuralEdgePresenter.__init__(self, window) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L20))
  Actualiza estado: `self._defaults_sha256`. Colabora mediante: `__init__`, `super`.

- **`NeuralEdgePresenter.coordinator(self)`** ([código](../kernelft/ui/qt/shell/neural.py#L25)) · decoradores: `property`
  Devuelve un resultado calculado o una decisión de salida.

- **`NeuralEdgePresenter.connect(self, view) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L28))
  Colabora mediante: `view.apply_requested.connect`, `view.cancel_requested.connect`, `view.open_requested.connect`, `view.preview_requested.connect`, `view.return_requested.connect`.

- **`NeuralEdgePresenter.connect_coordinator(self, coordinator) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L36))
  Colabora mediante: `coordinator.busy_changed.connect`, `coordinator.commit_succeeded.connect`, `coordinator.failed.connect`, `coordinator.model_status_changed.connect`, `coordinator.preview_ready.connect`, `coordinator.progress_changed.connect`.

- **`NeuralEdgePresenter.context(self, detail: str | None=None) -> str`** ([código](../kernelft/ui/qt/shell/neural.py#L44))
  Devuelve `str`. Colabora mediante: `neural_edge_context`.

- **`NeuralEdgePresenter.sync_runtime(self, settings: object) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L49))
  Colabora mediante: `getattr`, `hasattr`, `self.coordinator.configure`, `self.refresh`, `w.neural_edge_view.cpu_warning.setVisible`, `w.neural_edge_view.fidelity_warning.setVisible`, `w.neural_edge_view.set_model_status`.

- **`NeuralEdgePresenter.refresh(self) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L68))
  Colabora mediante: `coordinator.configure`, `hasattr`, `self.model_status_changed`, `w.neural_edge_view.set_document`, `w.neural_edge_view.set_model_status`.

- **`NeuralEdgePresenter.model_status_changed(self, available: bool, message: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L96))
  Actualiza estado: `self._defaults_sha256`. Colabora mediante: `NeuralEdgeParameters.preset`, `getattr`, `w.neural_edge_view.set_defaults`, `w.neural_edge_view.set_model_status`, `w.neural_edge_view.set_preset_table`.

- **`NeuralEdgePresenter._request(self, kind: str, parameters: object, status: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L108))
  Colabora mediante: `coordinator.request`, `isinstance`, `self.context`, `self.failed`, `w.status.show`.

- **`NeuralEdgePresenter.preview_requested(self, parameters: object) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L124))
  Colabora mediante: `self._request`.

- **`NeuralEdgePresenter.apply_requested(self, parameters: object) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L127))
  Colabora mediante: `self._request`.

- **`NeuralEdgePresenter.cancel_requested(self) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L130))
  Colabora mediante: `self.coordinator.cancel`.

- **`NeuralEdgePresenter.preview_ready(self, image: ImageArray) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L134))
  Colabora mediante: `self.context`, `w.neural_edge_view.show_preview`, `w.status.show`.

- **`NeuralEdgePresenter.commit_succeeded(self, document: ImageDocument, operation: EditOperation) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L140))
  Colabora mediante: `w._show_page`, `w.editor.commit_succeeded`, `w.neural_edge_view.set_document`.

- **`NeuralEdgePresenter.failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L146))
  Colabora mediante: `_failure_level`, `self.context`, `w.neural_edge_view.show_error`, `w.status.show`.

- **`NeuralEdgePresenter.busy_changed(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L151))
  Colabora mediante: `self.window._sync_history_actions`, `self.window.neural_edge_view.set_busy`.

#### Clase `ReconstructionPresenter`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/neural.py#L156).

- **`ReconstructionPresenter.coordinator(self)`** ([código](../kernelft/ui/qt/shell/neural.py#L158)) · decoradores: `property`
  Devuelve un resultado calculado o una decisión de salida.

- **`ReconstructionPresenter.connect(self, view) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L161))
  Colabora mediante: `view.apply_requested.connect`, `view.cancel_requested.connect`, `view.model_requested.connect`, `view.open_requested.connect`, `view.preview_requested.connect`, `view.redo_requested.connect`, `view.return_requested.connect`, `view.undo_requested.connect`.

- **`ReconstructionPresenter.connect_coordinator(self, coordinator) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L172))
  Colabora mediante: `coordinator.busy_changed.connect`, `coordinator.commit_succeeded.connect`, `coordinator.failed.connect`, `coordinator.model_status_changed.connect`, `coordinator.preview_ready.connect`.

- **`ReconstructionPresenter.sync_settings(self, settings: object) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L179))
  Colabora mediante: `coordinator.configure_token_limit`, `self.window.reconstruction_view.set_token_limit`.

- **`ReconstructionPresenter.refresh(self) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L188))
  Colabora mediante: `self.window.reconstruction_view.set_document`.

- **`ReconstructionPresenter.model_requested(self, model_id: object) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L196))
  Colabora mediante: `isinstance`, `self.coordinator.select_model`, `self.failed`.

- **`ReconstructionPresenter._blocked(self) -> bool`** ([código](../kernelft/ui/qt/shell/neural.py#L202))
  Devuelve `bool`. Colabora mediante: `self.failed`.

- **`ReconstructionPresenter.preview_requested(self, prompt: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L211))
  Colabora mediante: `coordinator.request`, `self._blocked`, `self.page_context`, `self.window.status.show`.

- **`ReconstructionPresenter.apply_requested(self, prompt: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L219))
  Colabora mediante: `coordinator.request`, `self._blocked`, `self.page_context`, `self.window.status.show`.

- **`ReconstructionPresenter.cancel_requested(self) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L227))
  Colabora mediante: `self.coordinator.cancel`.

- **`ReconstructionPresenter.preview_ready(self, image: ImageArray, metadata: dict) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L231))
  Colabora mediante: `self.page_context`, `self.window.reconstruction_view.show_preview`, `self.window.status.show`.

- **`ReconstructionPresenter.commit_succeeded(self, document: ImageDocument, operation: EditOperation, before: ImageArray) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L235))
  Colabora mediante: `self.page_context`, `w.editor.commit_succeeded`, `w.reconstruction_view.set_document`, `w.reconstruction_view.set_history_pair`, `w.status.context`.

- **`ReconstructionPresenter.failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L242))
  Colabora mediante: `_failure_level`, `self.page_context`, `self.window.reconstruction_view.show_error`, `self.window.status.show`.

- **`ReconstructionPresenter.busy_changed(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/shell/neural.py#L246))
  Colabora mediante: `self.window._sync_history_actions`, `self.window.reconstruction_view.set_busy`.

<a id="archivo-kernelft-ui-qt-shell-settings-py"></a>

## `kernelft/ui/qt/shell/settings.py`

[Archivo](../kernelft/ui/qt/shell/settings.py) · import: `kernelft.ui.qt.shell.settings`.

Settings page bridge: applying saved preferences to the running window, and themes.

Dependencias internas: `kernelft.domain.models`, `kernelft.ui.messages`, `kernelft.ui.qt.app`, `kernelft.ui.qt.shell.base`, `kernelft.ui.themes`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

#### Clase `SettingsBridge`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/settings.py#L17).

- **`SettingsBridge.__init__(self, window) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L18))
  Actualiza estado: `self._pending_theme_key`, `self._theme_preview_timer`, `self.applied_theme_key`. Colabora mediante: `QTimer`, `__init__`, `self._theme_preview_timer.setSingleShot`, `self._theme_preview_timer.timeout.connect`, `super`.

- **`SettingsBridge.connect(self, view) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L26))
  Colabora mediante: `view.all_reset.connect`, `view.back_requested.connect`, `view.category_applied.connect`, `view.feedback_requested.connect`, `view.pending_changed.connect`, `view.theme_cancelled.connect`, `view.theme_preview_requested.connect`.

- **`SettingsBridge.preview_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L38))
  Actualiza estado: `self._pending_theme_key`. Colabora mediante: `QApplication.instance`, `apply_popup_palette`, `isinstance`, `self._theme_preview_timer.start`.

- **`SettingsBridge._apply_pending_theme(self) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L51))
  Colabora mediante: `self.window._apply_theme`.

- **`SettingsBridge.apply_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L56))
  Colabora mediante: `apply_stylesheet`.

- **`SettingsBridge.refresh_recent_themes(self) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L61))
  Colabora mediante: `button.setProperty`, `button.setText`, `button.setToolTip`, `button.setVisible`, `button.style`, `enumerate`, `len`, `polish`, `reversed`, `unpolish`, `w.settings.appearance.select`.

- **`SettingsBridge.select_recent_theme(self, key: str) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L76))
  Colabora mediante: `replace`, `self.feedback`, `self.settings_applied`, `str`, `w.settings_service.apply_category`, `w.settings_view.confirm_leave`, `w.settings_view.reload`.

- **`SettingsBridge._adopt(self, updated: AppSettings) -> bool`** ([código](../kernelft/ui/qt/shell/settings.py#L94))
  Push a new settings snapshot into every part that depends on it. Actualiza estado: `self.applied_theme_key`. Devuelve `bool`. Colabora mediante: `w._preview_theme`, `w.theme_manager.update_settings`.

- **`SettingsBridge._propagate(self, updated: AppSettings, filters_changed: bool) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L104))
  Colabora mediante: `self.apply_filter_settings`, `w.neural_edge.sync_runtime`, `w.reconstruction.sync_settings`, `w.zone.apply_settings`.

- **`SettingsBridge.settings_applied(self, category: str, updated: object) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L112))
  Colabora mediante: `isinstance`, `self._adopt`, `self._propagate`, `self.page_context`, `self.refresh_recent_themes`, `self.window.status.show`.

- **`SettingsBridge.settings_reset(self, updated: object) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L120))
  Colabora mediante: `isinstance`, `self._adopt`, `self._propagate`, `self.page_context`, `self.refresh_recent_themes`, `self.window.status.show`.

- **`SettingsBridge.apply_filter_settings(self, settings: object) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L128))
  Colabora mediante: `controller.configure_filter_visibility`, `getattr`, `w.edit_coordinator.cancel_previews`, `w.editor.schedule_pending_preview`, `w.editor_inspector.apply_filter_settings`.

- **`SettingsBridge.pending_changed(self, count: int, valid: bool) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L142))
  Colabora mediante: `w.apply_action.setEnabled`, `w.status.context`.

- **`SettingsBridge.feedback(self, kind: str, message: str) -> None`** ([código](../kernelft/ui/qt/shell/settings.py#L152))
  Colabora mediante: `labels.get`, `self.page_context`, `self.window.status.show`.

<a id="archivo-kernelft-ui-qt-shell-shortcuts-py"></a>

## `kernelft/ui/qt/shell/shortcuts.py`

[Archivo](../kernelft/ui/qt/shell/shortcuts.py) · import: `kernelft.ui.qt.shell.shortcuts`.

Window-wide keyboard commands and the shortcut hint line in the footer.

Dependencias internas: `kernelft.ui.qt.shell.base`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

#### Clase `ShellShortcuts`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/shortcuts.py#L11).

- **`ShellShortcuts._action(self, name: str, sequence: str, callback) -> QAction`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L12))
  Devuelve `QAction`. Colabora mediante: `QAction`, `QKeySequence`, `command.setObjectName`, `command.setShortcut`, `command.setShortcutContext`, `command.triggered.connect`, `name.lower`, `replace`, `w.addAction`.

- **`ShellShortcuts.install(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L22))
  Undo/redo exist before the pages; they stay window attributes (views and tests use them). Colabora mediante: `QKeySequence`, `action`, `w._sync_history_actions`, `w.redo_action.setShortcuts`.

- **`ShellShortcuts.install_commands(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L31))
  Commands that need the pages to exist (installed after the theme is applied). Colabora mediante: `QKeySequence`, `action`, `self.refresh_help`, `w.apply_action.setShortcuts`.

- **`ShellShortcuts.refresh_help(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L46))
  Colabora mediante: `command.shortcut`, `command.text`, `commands.append`, `commands.extend`, `hasattr`, `join`, `key.replace`, `labels.append`, `replace`, `toString`, `w.status_bar.redo_button.setVisible`, `w.status_bar.shortcuts_label.setText`, `w.status_bar.undo_button.setVisible`.

- **`ShellShortcuts.go_to(self, page: str) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L75))
  Colabora mediante: `self.window._request_page`, `self.window._typing_focus`.

- **`ShellShortcuts.save(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L79))
  Colabora mediante: `w._open_save_dialog`, `w._typing_focus`, `w.export.displayed_or_current`.

- **`ShellShortcuts.apply(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L87))
  Colabora mediante: `view.apply_button.click`, `view.apply_button.isEnabled`, `w._apply_kernel`, `w._apply_zone`, `w._typing_focus`, `w.editor.apply_filter`, `w.editor.apply_tone`, `w.settings_view.apply_draft`.

- **`ShellShortcuts.back(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L112))
  Colabora mediante: `w._mode_changed`, `w._request_page`, `w._typing_focus`.

- **`ShellShortcuts.quit(self) -> None`** ([código](../kernelft/ui/qt/shell/shortcuts.py#L123))
  Colabora mediante: `w._typing_focus`, `w.close`, `w.settings_view.confirm_leave`.

<a id="archivo-kernelft-ui-qt-shell-status-py"></a>

## `kernelft/ui/qt/shell/status.py`

[Archivo](../kernelft/ui/qt/shell/status.py) · import: `kernelft.ui.qt.shell.status`.

Status-bar text: pure formatting functions plus one small writer object. The formatting functions take plain values (no widgets), so the footer wording is unit-testable without creating a window.

Datos/constantes del módulo: `_PAGE_MODES`.

Dependencias internas: `kernelft.application.document`, `kernelft.ui.messages`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`, `kernelft/ui/qt/shell/base.py`, `kernelft/ui/qt/shell/navigation.py`, `kernelft/ui/qt/shell/neural.py`, `tests/test_shell_status.py`.

- **`_image_and_history(document: ImageDocument | None) -> tuple[str, str]`** ([código](../kernelft/ui/qt/shell/status.py#L19))
  Devuelve `tuple[str, str]`.

- **`history_context(document: ImageDocument | None, mode: str | None, draft: str | None=None) -> str`** ([código](../kernelft/ui/qt/shell/status.py#L27))
  Editor footer: mode, image size, optional draft label and history cursor. Devuelve `str`. Colabora mediante: `MessageCatalog.single_line`, `_image_and_history`, `mode.upper`.

- **`neural_edge_context(document: ImageDocument | None, detail: str | None=None) -> str`** ([código](../kernelft/ui/qt/shell/status.py#L39))
  Devuelve `str`. Colabora mediante: `MessageCatalog.single_line`, `_image_and_history`.

- **`page_context(page: str, detail: str | None=None, *, docs_topic: str='') -> str`** ([código](../kernelft/ui/qt/shell/status.py#L54))
  Footer for non-editor pages. The editor page uses :func:'history_context'. Devuelve `str`. Colabora mediante: `MessageCatalog.single_line`, `_PAGE_MODES.get`, `docs_topic.upper`.

#### Clase `StatusReporter`

Base(s): `object`. [Código](../kernelft/ui/qt/shell/status.py#L65).

Single place that writes the two footer labels.

- **`StatusReporter.__init__(self, level_label: QLabel, context_label: QLabel) -> None`** ([código](../kernelft/ui/qt/shell/status.py#L68))
  Actualiza estado: `self.context_label`, `self.level_label`.

- **`StatusReporter.show(self, level: str, context: str) -> None`** ([código](../kernelft/ui/qt/shell/status.py#L72))
  Colabora mediante: `self.context_label.setText`, `self.level_label.setText`.

- **`StatusReporter.context(self, context: str) -> None`** ([código](../kernelft/ui/qt/shell/status.py#L76))
  Colabora mediante: `self.context_label.setText`.

<a id="archivo-kernelft-ui-qt-shell-zone-py"></a>

## `kernelft/ui/qt/shell/zone.py`

[Archivo](../kernelft/ui/qt/shell/zone.py) · import: `kernelft.ui.qt.shell.zone`.

Zone selection: pointer gestures, selection actions, overlay and grid policy.

Dependencias internas: `kernelft.ui.qt.shell.base`.

Consumido directamente por: `kernelft/ui/qt/shell/__init__.py`.

- **`_is_point(value: object) -> bool`** ([código](../kernelft/ui/qt/shell/zone.py#L8))
  Devuelve `bool`. Colabora mediante: `isinstance`, `len`.

#### Clase `ZoneInteraction`

Base(s): `ShellPart`. [Código](../kernelft/ui/qt/shell/zone.py#L12).

- **`ZoneInteraction.__init__(self, window) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L13))
  Actualiza estado: `self.grid_visible`, `self.rectangle_start`. Colabora mediante: `__init__`, `super`.

- **`ZoneInteraction.leave_interaction(self) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L18))
  Called when another page takes over the preview. Actualiza estado: `self.rectangle_start`. Colabora mediante: `preview.set_selection_enabled`, `preview.set_selection_rect`.

- **`ZoneInteraction.update_overlay(self) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L25))
  Colabora mediante: `controller.zone_cells`, `controller.zone_mask`, `preview.clear_overlay`, `preview.set_overlay`.

- **`ZoneInteraction.pointer_event(self, action: str, point: object) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L41))
  Actualiza estado: `self.rectangle_start`. Colabora mediante: `_is_point`, `int`, `isinstance`, `preview.set_selection_rect`, `self._after_selection_change`.

- **`ZoneInteraction._after_selection_change(self, change) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L69))
  Colabora mediante: `change`, `str`, `w.editor.present_error`, `w.editor.schedule_pending_preview`, `w.editor_inspector.zone_editor.sync_selection`.

- **`ZoneInteraction.set_grid_visible(self, visible: bool) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L81))
  Actualiza estado: `self.grid_visible`. Colabora mediante: `bool`, `self.window._update_zone_overlay`.

- **`ZoneInteraction.set_mode(self, mode: str) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L85))
  Colabora mediante: `self._update_policy`.

- **`ZoneInteraction.set_custom_size(self, value: int) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L88))
  Colabora mediante: `self._update_policy`.

- **`ZoneInteraction._update_policy(self, change, *, show_inline: bool=False) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L91))
  Colabora mediante: `change`, `editor.settle_custom_grid_policy`, `editor.sync_from_controller`, `str`, `w.editor.present_error`, `w.editor.schedule_pending_preview`, `w.editor_inspector.clear_error`, `w.editor_inspector.zone_editor.show_error`.

- **`ZoneInteraction.selection_action(self, action: str) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L110))
  Colabora mediante: `str`, `w._update_zone_overlay`, `w.editor.present_warning`, `w.editor.schedule_pending_preview`, `w.editor_inspector.zone_editor.clear_error`, `w.editor_inspector.zone_editor.sync_selection`.

- **`ZoneInteraction.apply_settings(self, settings: object) -> None`** ([código](../kernelft/ui/qt/shell/zone.py#L132))
  Actualiza estado: `self.grid_visible`. Colabora mediante: `bool`, `controller.configure_zone_policy`, `editor.set_custom_grid_policy`, `editor.set_grid_visible`, `getattr`, `w._update_zone_overlay`.

<a id="archivo-kernelft-ui-qt-views---init---py"></a>

## `kernelft/ui/qt/views/__init__.py`

[Archivo](../kernelft/ui/qt/views/__init__.py) · import: `kernelft.ui.qt.views`.

Qt view compositions for incremental KernelFT migration.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.views.docs_view`, `kernelft.ui.qt.views.editor_inspector`, `kernelft.ui.qt.views.editor_preview`, `kernelft.ui.qt.views.gallery_view`, `kernelft.ui.qt.views.kernel_editor`, `kernelft.ui.qt.views.neural_edge_view`, `kernelft.ui.qt.views.reconstruction_view`, `kernelft.ui.qt.views.save_dialog`, `kernelft.ui.qt.views.settings_view`, `kernelft.ui.qt.views.zone_editor`.

Consumido directamente por: `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/shell/layout.py`, `tests/test_neural_edge.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_gallery.py`, `tests/test_qt_kernel_editor.py`, `tests/test_qt_shell.py`, `tests/test_qt_themes_shortcuts.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-views-docs-view-py"></a>

## `kernelft/ui/qt/views/docs_view.py`

[Archivo](../kernelft/ui/qt/views/docs_view.py) · import: `kernelft.ui.qt.views.docs_view`.

Native Qt documentation: one topic per page, built on demand, detachable into windows.

Datos/constantes del módulo: `_ORDER`, `__all__`.

Dependencias internas: `kernelft.ui.documentation`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_qt_docs.py`.

- **`_text_label(name: str, text: str, role: str) -> QLabel`** ([código](../kernelft/ui/qt/views/docs_view.py#L30))
  Devuelve `QLabel`. Colabora mediante: `QLabel`, `label.setMinimumWidth`, `label.setObjectName`, `label.setProperty`, `label.setSizePolicy`, `label.setTextInteractionFlags`, `label.setWordWrap`.

- **`build_topic_page(topic: DocTopic) -> QWidget`** ([código](../kernelft/ui/qt/views/docs_view.py#L41))
  Render one topic. Reading blocks first; control-by-control reference collapsed. Devuelve `QWidget`. Colabora mediante: `QLabel`, `QToolButton`, `QVBoxLayout`, `QWidget`, `_ORDER.index`, `_block_widget`, `_text_label`, `body.setObjectName`, `body.setVisible`, `body_layout.addWidget`, `body_layout.setContentsMargins`, `body_layout.setSpacing`, `crumb.setObjectName`, `crumb.setProperty`, `enumerate`, `heading.setObjectName`, `heading.setProperty`, `layout.addStretch`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSizeConstraint`, `layout.setSpacing`, `len`, `page.setMinimumWidth`, `page.setObjectName`, `page.setProperty`, `toggle.setCheckable`, `toggle.setObjectName`, `toggle.setProperty`, `toggle.setText`, `toggle.setToolButtonStyle`, `toggle.toggled.connect`, `topic.chapter.upper`, `topic.title.upper`.

- **`build_topic_page.<local>.flip(open_: bool, toggle=toggle, body=body, count=len(reference)) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L80))
  Colabora mediante: `body.setVisible`, `len`, `toggle.setText`.

- **`_block_widget(topic: str, index: int, block: DocBlock) -> QWidget`** ([código](../kernelft/ui/qt/views/docs_view.py#L90))
  Devuelve `QWidget`. Colabora mediante: `_comparison_widget`, `_text_label`, `enumerate`, `join`.

- **`_comparison_widget(topic: str, index: int, block: DocBlock) -> QWidget`** ([código](../kernelft/ui/qt/views/docs_view.py#L103))
  Devuelve `QWidget`. Colabora mediante: `QLabel`, `QPixmap`, `QVBoxLayout`, `QWidget`, `caption.setAlignment`, `caption.setProperty`, `caption.setWordWrap`, `host.setMinimumWidth`, `host.setObjectName`, `host.setProperty`, `host.setSizePolicy`, `joinpath`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `pixmap.isNull`, `pixmap.loadFromData`, `pixmap.scaled`, `preview.setAlignment`, `preview.setMinimumWidth`, `preview.setPixmap`, `preview.setProperty`, `preview.setSizePolicy`, `preview.setText`, `read_bytes`, `resources.files`.

#### Clase `_FittedScroll`

Base(s): `QScrollArea`. [Código](../kernelft/ui/qt/views/docs_view.py#L137).

Vertical-only scroll whose page always matches the viewport width.

- **`_FittedScroll.__init__(self, name: str) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L140))
  Colabora mediante: `__init__`, `self.setFrameStyle`, `self.setHorizontalScrollBarPolicy`, `self.setObjectName`, `self.setWidgetResizable`, `super`.

- **`_FittedScroll.fit(self) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L147))
  Colabora mediante: `max`, `self.viewport`, `self.widget`, `widget.setMaximumWidth`, `widget.setMinimumWidth`, `width`.

- **`_FittedScroll.resizeEvent(self, event: QResizeEvent) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L154))
  Colabora mediante: `resizeEvent`, `self.fit`, `super`.

#### Clase `TopicWindow`

Base(s): `QDialog`. [Código](../kernelft/ui/qt/views/docs_view.py#L159).

A topic kept open beside the work area. Non-modal; any number can be open.

- **`TopicWindow.__init__(self, topic: DocTopic, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L162))
  Actualiza estado: `self.scroll`. Colabora mediante: `QVBoxLayout`, `_FittedScroll`, `__init__`, `build_topic_page`, `layout.addWidget`, `layout.setContentsMargins`, `self.resize`, `self.scroll.setWidget`, `self.setAttribute`, `self.setModal`, `self.setObjectName`, `self.setWindowTitle`, `super`.

#### Clase `DocsView`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/docs_view.py#L176).

Indexed guide: one topic page at a time, built the first time it is opened.

- **`DocsView.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L182))
  Actualiza estado: `self._pages`, `self._topic_buttons`, `self._windows`, `self.active_topic`. Colabora mediante: `__init__`, `self._build_ui`, `self._connect_ui`, `self.setObjectName`, `self.setProperty`, `self.set_topic`, `super`.

- **`DocsView._sections(self) -> dict[str, DocTopic]`** ([código](../kernelft/ui/qt/views/docs_view.py#L196)) · decoradores: `property`
  Devuelve `dict[str, DocTopic]`.

- **`DocsView._build_ui(self) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L199))
  Actualiza estado: `self.back_button`, `self.content_scroll`, `self.next_button`, `self.previous_button`, `self.window_button`. Colabora mediante: `AsciiActionButton`, `AsciiPanel`, `QHBoxLayout`, `QLabel`, `QScrollArea`, `QVBoxLayout`, `QWidget`, `_FittedScroll`, `button.setProperty`, `button.setSizePolicy`, `chapter.upper`, `content_panel.body_layout.addLayout`, `content_panel.body_layout.addWidget`, `content_panel.body_layout.setContentsMargins`, `header.setContentsMargins`, `header.setObjectName`, `header.setProperty`, `pager.addWidget`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self.back_button.setProperty`, `self.content_scroll.setFocusPolicy`, `self.window_button.setToolTip`, `toc_layout.addStretch`, `toc_layout.addWidget`, `toc_layout.count`, `toc_layout.setContentsMargins`, `toc_layout.setSpacing`, `toc_panel.body_layout.addWidget`, `toc_panel.body_layout.setContentsMargins`, `toc_panel.setMaximumWidth`, `toc_panel.setMinimumWidth`, `toc_scroll.setFrameStyle`, `toc_scroll.setHorizontalScrollBarPolicy`, `toc_scroll.setObjectName`, `toc_scroll.setWidget`, `toc_scroll.setWidgetResizable`, `topic.title.upper`.

- **`DocsView._connect_ui(self) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L256))
  Colabora mediante: `button.clicked.connect`, `self._topic_buttons.items`, `self.back_button.clicked.connect`, `self.next_button.clicked.connect`, `self.previous_button.clicked.connect`, `self.window_button.clicked.connect`.

- **`DocsView._step(self, offset: int) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L264))
  Colabora mediante: `_ORDER.index`, `len`, `self.set_topic`.

- **`DocsView._page(self, key: str) -> QWidget`** ([código](../kernelft/ui/qt/views/docs_view.py#L269))
  Devuelve `QWidget`. Colabora mediante: `build_topic_page`, `self._pages.get`.

- **`DocsView.set_topic(self, key: str, *, emit: bool=True) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L276))
  Actualiza estado: `self.active_topic`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `QTimer.singleShot`, `ValueError`, `_ORDER.index`, `button.setProperty`, `button.style`, `current.hide`, `current.setParent`, `len`, `page.show`, `polish`, `self._page`, `self._topic_buttons.items`, `self.content_scroll.fit`, `self.content_scroll.setWidget`, `self.content_scroll.takeWidget`, `self.content_scroll.verticalScrollBar`, `self.content_scroll.widget`, `self.next_button.setEnabled`, `self.previous_button.setEnabled`, `self.topic_changed.emit`, `setValue`, `unpolish`.

- **`DocsView.open_window(self, key: str) -> TopicWindow`** ([código](../kernelft/ui/qt/views/docs_view.py#L302))
  Devuelve `TopicWindow`. Colabora mediante: `TopicWindow`, `self._windows.append`, `window.destroyed.connect`, `window.show`.

- **`DocsView.focus_first_topic(self) -> None`** ([código](../kernelft/ui/qt/views/docs_view.py#L309))
  Colabora mediante: `setFocus`.

<a id="archivo-kernelft-ui-qt-views-editor-inspector-py"></a>

## `kernelft/ui/qt/views/editor_inspector.py`

[Archivo](../kernelft/ui/qt/views/editor_inspector.py) · import: `kernelft.ui.qt.views.editor_inspector`.

Native Qt inspector pages for editor, zone, and kernel drafts.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.controllers`, `kernelft.ui.qt.views.kernel_editor`, `kernelft.ui.qt.views.zone_editor`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.wrapping_layout`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_qt_wrapping_layout.py`.

#### Clase `EditorInspectorPane`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/editor_inspector.py#L29).

Compose native controls without owning processing or document state.

- **`EditorInspectorPane.__init__(self, controller: QtDocumentController, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L59))
  Actualiza estado: `self._busy`, `self._document_available`, `self._save_available`, `self.editor_page`, `self.kernel_editor`, `self.kernel_scroll`, `self.mode_selector`, `self.pages`, `self.zone_editor`, `self.zone_scroll`. Colabora mediante: `AsciiComboBox`, `KernelEditorPane`, `QScrollArea`, `QStackedWidget`, `QVBoxLayout`, `ZoneEditorPane`, `ZoneEditorScroll`, `__init__`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `self._build_editor_page`, `self._sync_enabled`, `self.kernel_editor.apply_requested.connect`, `self.kernel_editor.cell_changed.connect`, `self.kernel_editor.cell_selected.connect`, `self.kernel_editor.matrix_size_changed.connect`, `self.kernel_editor.parameter_changed.connect`, `self.kernel_editor.preset_changed.connect`, `self.kernel_scroll.horizontalScrollBarPolicy`, `self.kernel_scroll.setFrameStyle`, `self.kernel_scroll.setHorizontalScrollBarPolicy`, `self.kernel_scroll.setObjectName`, `self.kernel_scroll.setProperty`, `self.kernel_scroll.setVerticalScrollBarPolicy`, `self.kernel_scroll.setWidget`, `self.kernel_scroll.setWidgetResizable`, `self.mode_selector.addItem`, `self.mode_selector.currentIndexChanged.connect`, `self.mode_selector.setAccessibleName`, `self.mode_selector.setMinimumHeight`, `self.pages.addWidget`, `self.pages.setObjectName`, `self.pages.setProperty`, `self.setObjectName`, `self.setProperty`, `self.zone_editor.apply_requested.connect`, `self.zone_editor.clear_requested.connect`, `self.zone_editor.custom_size_requested.connect`, `self.zone_editor.filter_changed.connect`, `self.zone_editor.filter_parameter_changed.connect`, `self.zone_editor.grid_visibility_changed.connect`, `self.zone_editor.invert_requested.connect`, `self.zone_editor.mode_changed.connect`, `self.zone_editor.reset_filter_requested.connect`, `self.zone_editor.select_all_requested.connect`, `super`.

- **`EditorInspectorPane._build_editor_page(self, controller: QtDocumentController) -> QWidget`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L126))
  Actualiza estado: `self.apply_filter_button`, `self.apply_tone_button`, `self.discard_tone_button`, `self.error_label`, `self.filter_controls`, `self.filter_panel`, `self.keep_tone_button`, `self.save_gallery_button`, `self.scroll`, `self.tone_controls`, `self.tone_panel`. Devuelve `QWidget`. Colabora mediante: `AsciiActionButton`, `AsciiFilterControls`, `AsciiPanel`, `AsciiToneControls`, `QHBoxLayout`, `QLabel`, `QScrollArea`, `QVBoxLayout`, `QWidget`, `WrappingLayout`, `action_layout.addWidget`, `action_layout.setContentsMargins`, `action_layout.setSpacing`, `action_row.setProperty`, `content.setObjectName`, `content.setProperty`, `content.setSizePolicy`, `content_layout.addStretch`, `content_layout.addWidget`, `content_layout.setContentsMargins`, `content_layout.setSizeConstraint`, `content_layout.setSpacing`, `controller.enabled_filter_specs`, `controller.parameters_visible`, `controller.selected_filter_for`, `preference_layout.addWidget`, `preference_layout.setContentsMargins`, `preference_layout.setSpacing`, `preference_row.setObjectName`, `preference_row.setProperty`, `scroll.horizontalScrollBarPolicy`, `scroll.setFrameStyle`, `scroll.setHorizontalScrollBarPolicy`, `scroll.setObjectName`, `scroll.setProperty`, `scroll.setWidget`, `scroll.setWidgetResizable`, `self.apply_filter_button.clicked.connect`, `self.apply_filter_button.setProperty`, `self.apply_tone_button.clicked.connect`, `self.apply_tone_button.setProperty`, `self.discard_tone_button.clicked.connect`, `self.error_label.hide`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.filter_controls.filter_changed.connect`, `self.filter_controls.parameter_changed.connect`, `self.filter_controls.reset_requested.connect`, `self.filter_panel.body_layout.addWidget`, `self.filter_panel.body_layout.setContentsMargins`, `self.filter_panel.body_layout.setSpacing`, `self.keep_tone_button.setCheckable`, `self.keep_tone_button.setProperty`, `self.keep_tone_button.toggled.connect`, `self.save_gallery_button.clicked.connect`, `self.save_gallery_button.setProperty`, `self.tone_controls.parameter_changed.connect`, `self.tone_panel.body_layout.addWidget`, `self.tone_panel.body_layout.setContentsMargins`, `self.tone_panel.body_layout.setSpacing`.

- **`EditorInspectorPane._keep_tone_toggled(self, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L221))
  Colabora mediante: `bool`, `polish`, `self.keep_tone_button.setProperty`, `self.keep_tone_button.setText`, `self.keep_tone_button.style`, `self.tone_retention_changed.emit`, `unpolish`.

- **`EditorInspectorPane.keep_tone_parameters(self) -> bool`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L230)) · decoradores: `property`
  Devuelve `bool`. Colabora mediante: `self.keep_tone_button.isChecked`.

- **`EditorInspectorPane.set_mode(self, mode: str) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L233))
  Colabora mediante: `QSignalBlocker`, `self.mode_changed.emit`, `self.mode_selector.setCurrentIndex`, `self.pages.setCurrentIndex`.

- **`EditorInspectorPane.mode(self) -> str`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L244)) · decoradores: `property`
  Devuelve `str`. Colabora mediante: `self.pages.currentIndex`.

- **`EditorInspectorPane.set_document_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L247))
  Actualiza estado: `self._document_available`. Colabora mediante: `self._sync_enabled`, `self.kernel_editor.set_document_available`, `self.zone_editor.set_document_available`.

- **`EditorInspectorPane.set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L253))
  Actualiza estado: `self._busy`. Colabora mediante: `self._sync_enabled`, `self.kernel_editor.set_busy`, `self.zone_editor.set_busy`.

- **`EditorInspectorPane.set_save_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L259))
  Actualiza estado: `self._save_available`. Colabora mediante: `bool`, `self._sync_enabled`, `self.kernel_editor.set_save_available`, `self.zone_editor.set_save_available`.

- **`EditorInspectorPane._sync_enabled(self) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L265))
  Colabora mediante: `item`, `self.apply_filter_button.setEnabled`, `self.apply_tone_button.setEnabled`, `self.discard_tone_button.setEnabled`, `self.filter_controls.selector.count`, `self.filter_controls.setEnabled`, `self.keep_tone_button.setEnabled`, `self.mode_selector.model`, `self.mode_selector.setEnabled`, `self.save_gallery_button.setEnabled`, `setEnabled`.

- **`EditorInspectorPane.sync_from_controller(self, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L277))
  Colabora mediante: `controller.selected_filter_for`, `self.clear_error`, `self.filter_controls.set_selected`, `self.filter_controls.sync_current`, `self.kernel_editor.sync_from_controller`, `self.tone_controls.sync_values`, `self.zone_editor.sync_from_controller`.

- **`EditorInspectorPane.apply_filter_settings(self, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L285))
  Colabora mediante: `controller.enabled_filter_specs`, `controller.parameters_visible`, `controller.selected_filter_for`, `self._sync_enabled`, `self.filter_controls.set_available`, `self.kernel_editor.set_available_presets`, `self.kernel_editor.set_parameters_visible`, `self.zone_editor._sync_enabled`, `self.zone_editor.filter_controls.set_available`.

- **`EditorInspectorPane.show_error(self, text: str) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L301))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`, `self.kernel_editor.show_error`, `self.zone_editor.show_error`.

- **`EditorInspectorPane.clear_error(self) -> None`** ([código](../kernelft/ui/qt/views/editor_inspector.py#L307))
  Colabora mediante: `self.filter_controls.set_error`, `self.show_error`.

<a id="archivo-kernelft-ui-qt-views-editor-preview-py"></a>

## `kernelft/ui/qt/views/editor_preview.py`

[Archivo](../kernelft/ui/qt/views/editor_preview.py) · import: `kernelft.ui.qt.views.editor_preview`.

Native editor preview composition shared by Qt editing iterations.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.wrapping_layout`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_qt_wrapping_layout.py`.

#### Clase `EditorPreviewPane`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/editor_preview.py#L15).

Compose a native raster view and visual-only source metadata.

- **`EditorPreviewPane.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L22))
  Actualiza estado: `self.export_button`, `self.fit_label`, `self.image_view`, `self.open_button`, `self.source_label`. Colabora mediante: `AsciiActionButton`, `AsciiElidedLabel`, `QLabel`, `QVBoxLayout`, `QWidget`, `RasterImageView`, `WrappingLayout`, `__init__`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `self.export_button.clicked.connect`, `self.export_button.setToolTip`, `self.fit_label.setObjectName`, `self.image_view.pointer_event.connect`, `self.open_button.clicked.connect`, `self.setObjectName`, `self.setProperty`, `super`, `toolbar.setObjectName`, `toolbar.setProperty`, `toolbar_layout.addWidget`, `toolbar_layout.setContentsMargins`, `toolbar_layout.setSpacing`.

- **`EditorPreviewPane._set_preview_state(self, preview: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L60))
  Colabora mediante: `polish`, `self.fit_label.setProperty`, `self.fit_label.setText`, `self.fit_label.style`, `unpolish`.

- **`EditorPreviewPane.set_loading(self, path: Path) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L66))
  Colabora mediante: `self._set_preview_state`, `self.source_label.setToolTip`, `self.source_label.set_full_text`, `str`.

- **`EditorPreviewPane.show_image(self, path: Path, image_bgr: np.ndarray) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L71))
  Colabora mediante: `self._set_preview_state`, `self.image_view.set_image`, `self.source_label.setToolTip`, `self.source_label.set_full_text`, `str`.

- **`EditorPreviewPane.show_committed(self, image_bgr: np.ndarray) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L80))
  Colabora mediante: `self._set_preview_state`, `self.image_view.set_image`.

- **`EditorPreviewPane.show_preview(self, image_bgr: np.ndarray) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L84))
  Colabora mediante: `self._set_preview_state`, `self.image_view.set_image`.

- **`EditorPreviewPane.set_selection_enabled(self, enabled: bool) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L88))
  Colabora mediante: `self.image_view.set_selection_enabled`.

- **`EditorPreviewPane.set_overlay(self, *, mode: str | None=None, cells=(), grid_size: int=0, mask=None) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L91))
  Colabora mediante: `self.image_view.set_overlay`.

- **`EditorPreviewPane.set_selection_rect(self, rectangle: tuple[int, int, int, int] | None) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L98))
  Colabora mediante: `self.image_view.set_selection_rect`.

- **`EditorPreviewPane.clear_overlay(self) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L104))
  Colabora mediante: `self.image_view.clear_overlay`.

- **`EditorPreviewPane.show_error(self, path: Path) -> None`** ([código](../kernelft/ui/qt/views/editor_preview.py#L107))
  Colabora mediante: `self._set_preview_state`, `self.source_label.setToolTip`, `self.source_label.set_full_text`, `str`.

<a id="archivo-kernelft-ui-qt-views-gallery-view-py"></a>

## `kernelft/ui/qt/views/gallery_view.py`

[Archivo](../kernelft/ui/qt/views/gallery_view.py) · import: `kernelft.ui.qt.views.gallery_view`.

Native Qt Gallery view backed by the existing GalleryService contracts.

Datos/constantes del módulo: `GALLERY_NAME_WIDTH`, `__all__`.

Dependencias internas: `kernelft.domain.models`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.views.settings_view`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.wrapping_layout`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_qt_wrapping_layout.py`.

- **`truncate_gallery_name(value: str, width: int=GALLERY_NAME_WIDTH) -> str`** ([código](../kernelft/ui/qt/views/gallery_view.py#L35))
  Return a single-line display label without changing the stored name. Devuelve `str`. Colabora mediante: `join`, `len`, `max`, `rstrip`, `splitlines`, `str`.

#### Clase `GalleryView`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/gallery_view.py#L43).

Dense keyboard-friendly Gallery index, preview, metadata, and pager.

- **`GalleryView.__init__(self, service: object | None, processor, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L53))
  Actualiza estado: `self._batch_errors`, `self._batch_ids`, `self._dirty`, `self._items`, `self._last_query`, `self._metadata_field`, `self._metadata_timer`, `self._populating`, `self._query_timer`, `self._selected`, `self.checked_items`, `self.coordinator`, `self.page_number`, `self.processor`, `self.selected_id`, `self.service`. Colabora mediante: `QTimer`, `QtGalleryCoordinator`, `__init__`, `self._build_ui`, `self._connect_ui`, `self._metadata_timer.setSingleShot`, `self._query_timer.setInterval`, `self._query_timer.setSingleShot`, `self._show_error`, `self.coordinator.item_deleted.connect`, `self.coordinator.metadata_failed.connect`, `self.coordinator.metadata_saved.connect`, `self.coordinator.mutation_failed.connect`, `self.coordinator.page_failed.connect`, `self.coordinator.page_loaded.connect`, `self.coordinator.preview_failed.connect`, `self.coordinator.preview_loaded.connect`, `self.setObjectName`, `self.setProperty`, `set`, `super`.

- **`GalleryView._build_ui(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L99))
  Actualiza estado: `self._trash_pending`, `self.batch_delete_button`, `self.batch_trash_button`, `self.checked_label`, `self.clear_checks_button`, `self.count_label`, `self.created_label`, `self.date_edit`, `self.date_from`, `self.date_to`, `self.delete_button`, `self.detail_content`, `self.detail_scroll`, `self.details`, `self.empty_label`, `self.error_label`, `self.export_button`, `self.file_info`, `self.format_selector`, `self.format_value_label`, `self.item_format`, `self.metadata_status`, `self.name_edit`, `self.next_button`, `self.open_button`, `self.open_neural_button`, `self.open_reconstruction_button`, `self.page_label`, `self.prev_button`, `self.preview`, `self.refresh_button`, `self.search_edit`, `self.select_page_button`, `self.selected_name`, `self.size_label`, `self.sort_selector`, `self.splitter`, `self.table`, `self.trash_button`, `self.trash_toggle`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `AsciiPanel`, `QFormLayout`, `QHBoxLayout`, `QLabel`, `QLineEdit`, `QScrollArea`, `QSplitter`, `QTableWidget`, `QVBoxLayout`, `QWidget`, `RasterImageView`, `WrappingLayout`, `batch_layout.addWidget`, `date_layout.addWidget`, `date_layout.setContentsMargins`, `date_layout.setSpacing`, `detail_layout.addWidget`, `detail_layout.setContentsMargins`, `detail_layout.setSpacing`, `detail_panel.body_layout.addWidget`, `detail_panel.body_layout.setContentsMargins`, `details_layout.addLayout`, `details_layout.addWidget`, `details_layout.setContentsMargins`, `details_layout.setSpacing`, `filter_label.setProperty`, `filter_layout.addWidget`, `filter_layout.setContentsMargins`, `filter_layout.setSpacing`, `filters.setObjectName`, `filters.setProperty`, `form.addRow`, `form.setContentsMargins`, `form.setSpacing`, `horizontalAdvance`, `index_panel.body_layout.addWidget`, `index_panel.body_layout.setContentsMargins`, `meta_layout.setContentsMargins`, `meta_layout.setSpacing`, `pager_layout.addStretch`, `pager_layout.addWidget`, `pager_layout.setContentsMargins`, `pager_layout.setSpacing`, `reconstruction_row.addStretch`, `reconstruction_row.addWidget`, `reconstruction_row.setContentsMargins`, `reconstruction_row.setSpacing`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self._form_label`, `self._meta_cell`, `self._set_details_visible`, `self.batch_delete_button.clicked.connect`, `self.batch_delete_button.hide`, `self.batch_trash_button.clicked.connect`, `self.batch_trash_button.setEnabled`, `self.checked_label.setToolTip`, `self.clear_checks_button.clicked.connect`, `self.count_label.setObjectName`, `self.date_edit.setObjectName`, `self.date_edit.setProperty`, `self.date_from.setObjectName`, `self.date_from.setPlaceholderText`, `self.date_from.setProperty`, `self.date_to.setObjectName`, `self.date_to.setPlaceholderText`, `self.date_to.setProperty`, `self.delete_button.clicked.connect`, `self.delete_button.hide`, `self.detail_content.setMinimumWidth`, `self.detail_content.setObjectName`, `self.detail_content.setProperty`, `self.detail_content.setSizePolicy`, `self.detail_scroll.setFrameStyle`, `self.detail_scroll.setHorizontalScrollBarPolicy`, `self.detail_scroll.setMinimumHeight`, `self.detail_scroll.setObjectName`, `self.detail_scroll.setProperty`, `self.detail_scroll.setWidget`, `self.detail_scroll.setWidgetResizable`, `self.detail_scroll.viewport`, `self.details.setMinimumWidth`, `self.details.setObjectName`, `self.details.setSizePolicy`, `self.empty_label.setAlignment`, `self.empty_label.setObjectName`, `self.empty_label.setProperty`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.export_button.clicked.connect`, `self.export_button.setToolTip`, `self.file_info.setObjectName`, `self.file_info.setProperty`, `self.file_info.setWordWrap`, `self.format_selector.addItem`, `self.item_format.addItem`, `self.metadata_status.setObjectName`, `self.metadata_status.setProperty`, `self.metadata_status.setWordWrap`, `self.name_edit.setObjectName`, `self.name_edit.setProperty`, `self.open_button.setProperty`, `self.open_neural_button.setToolTip`, `self.open_reconstruction_button.setToolTip`, `self.preview.setMinimumHeight`, `self.preview.setObjectName`, `self.search_edit.setMinimumWidth`, `self.search_edit.setObjectName`, `self.search_edit.setPlaceholderText`, `self.search_edit.setProperty`, `self.select_page_button.clicked.connect`, `self.selected_name.setMinimumWidth`, `self.selected_name.setObjectName`, `self.selected_name.setProperty`, `self.selected_name.setSizePolicy`, `self.selected_name.setWordWrap`, `self.sort_selector.addItem`, `self.splitter.addWidget`, `self.splitter.setChildrenCollapsible`, `self.splitter.setHandleWidth`, `self.splitter.setObjectName`, `self.splitter.setSizes`, `self.splitter.setStretchFactor`, `self.table.fontMetrics`, `self.table.horizontalHeader`, `self.table.setEditTriggers`, `self.table.setFrameStyle`, `self.table.setHorizontalHeaderLabels`, `self.table.setObjectName`, `self.table.setProperty`, `self.table.setSelectionBehavior`, `self.table.setSelectionMode`, `self.table.setShowGrid`, `self.table.verticalHeader`, `self.trash_button.setAccessibleName`, `self.trash_button.setToolTip`, `self.trash_toggle.setCheckable`, `set`, `setMinimumSectionSize`, `setProperty`, `setSectionResizeMode`, `setStretchLastSection`, `setVisible`, `title_row.addWidget`, `title_row.setContentsMargins`, `title_row.setSpacing`, `toolbar.setObjectName`, `toolbar.setProperty`, `toolbar_layout.addWidget`, `toolbar_layout.setContentsMargins`, `toolbar_layout.setSpacing`.

- **`GalleryView._meta_cell(self, layout: QHBoxLayout, title: str) -> QLabel`** ([código](../kernelft/ui/qt/views/gallery_view.py#L357))
  Devuelve `QLabel`. Colabora mediante: `QLabel`, `QVBoxLayout`, `QWidget`, `cell_layout.addWidget`, `cell_layout.setContentsMargins`, `cell_layout.setSpacing`, `heading.setProperty`, `layout.addWidget`, `value.setProperty`.

- **`GalleryView._form_label(text: str) -> QLabel`** ([código](../kernelft/ui/qt/views/gallery_view.py#L372)) · decoradores: `staticmethod`
  Devuelve `QLabel`. Colabora mediante: `QLabel`, `label.setProperty`.

- **`GalleryView._connect_ui(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L377))
  Colabora mediante: `self._metadata_timer.timeout.connect`, `self._query_timer.timeout.connect`, `self.coordinator.trash_changed.connect`, `self.date_edit.editingFinished.connect`, `self.date_from.returnPressed.connect`, `self.date_to.returnPressed.connect`, `self.format_selector.currentIndexChanged.connect`, `self.item_format.currentIndexChanged.connect`, `self.name_edit.editingFinished.connect`, `self.next_button.clicked.connect`, `self.open_button.clicked.connect`, `self.open_neural_button.clicked.connect`, `self.open_reconstruction_button.clicked.connect`, `self.prev_button.clicked.connect`, `self.refresh_button.clicked.connect`, `self.search_edit.textChanged.connect`, `self.sort_selector.currentIndexChanged.connect`, `self.table.itemSelectionChanged.connect`, `self.trash_button.clicked.connect`, `self.trash_toggle.toggled.connect`.

- **`GalleryView.showEvent(self, event) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L400))
  Colabora mediante: `self.reload`, `showEvent`, `super`.

- **`GalleryView._schedule_query(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L405))
  Actualiza estado: `self._dirty`, `self.page_number`. Colabora mediante: `self._clear_checks`, `self._query_timer.start`.

- **`GalleryView._query_now(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L411))
  Actualiza estado: `self._dirty`, `self.page_number`. Colabora mediante: `self._clear_checks`, `self.reload`.

- **`GalleryView._parse_query(self) -> GalleryQuery`** ([código](../kernelft/ui/qt/views/gallery_view.py#L417))
  Devuelve `GalleryQuery`. Colabora mediante: `GalleryQuery`, `ImageFormat`, `astimezone`, `bool`, `date`, `datetime.combine`, `datetime.strptime`, `self.date_from.text`, `self.date_to.text`, `self.format_selector.currentData`, `self.search_edit.text`, `self.sort_selector.currentData`, `self.trash_toggle.isChecked`, `str`, `strip`.

- **`GalleryView.reload(self, *, force: bool=False) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L437))
  Actualiza estado: `self._last_query`. Colabora mediante: `self._parse_query`, `self._show_error`, `self.coordinator.load_page`.

- **`GalleryView._page_loaded(self, page: GalleryPage, _generation: int) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L452))
  Actualiza estado: `self._dirty`, `self._items`, `self.page_number`. Colabora mediante: `AsciiCheckBox`, `QTableWidgetItem`, `check.setAccessibleName`, `check.setChecked`, `check.setEnabled`, `check.toggled.connect`, `enumerate`, `len`, `name.setData`, `name.setToolTip`, `self._clear_selection`, `self._items.get`, `self._select_item`, `self._sync_batch_controls`, `self.count_label.setText`, `self.next_button.setEnabled`, `self.page_label.setText`, `self.prev_button.setEnabled`, `self.status_message.emit`, `self.table.insertRow`, `self.table.setCellWidget`, `self.table.setItem`, `self.table.setRowCount`, `truncate_gallery_name`.

- **`GalleryView._page_failed(self, error: str, _generation: int) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L485))
  Colabora mediante: `self._show_error`.

- **`GalleryView._table_selection_changed(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L488))
  Colabora mediante: `data`, `row`, `selectedRows`, `self._items.get`, `self._select_item`, `self.table.item`, `self.table.selectionModel`, `str`.

- **`GalleryView._select_item(self, item: GalleryItem) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L497))
  Actualiza estado: `self._populating`, `self._selected`, `self.selected_id`. Colabora mediante: `QSignalBlocker`, `item.created_at.astimezone`, `item.display_date.astimezone`, `self._select_table_id`, `self._set_details_visible`, `self.coordinator.load_preview`, `self.created_label.setText`, `self.date_edit.setText`, `self.file_info.setText`, `self.file_info.setToolTip`, `self.format_value_label.setText`, `self.item_format.findData`, `self.item_format.setCurrentIndex`, `self.metadata_status.clear`, `self.name_edit.setText`, `self.selected_name.setText`, `self.selected_name.setToolTip`, `self.size_label.setText`, `str`, `strftime`.

- **`GalleryView._select_table_id(self, item_id: str) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L520))
  Colabora mediante: `QSignalBlocker`, `data`, `range`, `self.table.clearSelection`, `self.table.item`, `self.table.rowCount`, `self.table.selectRow`.

- **`GalleryView._preview_loaded(self, item_id: str, _generation: int, image) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L529))
  Colabora mediante: `self.preview.set_image`.

- **`GalleryView._preview_failed(self, item_id: str, _generation: int, error: str) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L533))
  Colabora mediante: `self.metadata_status.setText`, `self.preview.clear_image`.

- **`GalleryView._set_details_visible(self, visible: bool) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L538))
  Colabora mediante: `control.setEnabled`, `self.delete_button.setEnabled`, `self.detail_scroll.setVisible`, `self.details.setVisible`, `self.empty_label.setVisible`, `self.export_button.setEnabled`, `self.open_button.setEnabled`, `self.open_neural_button.setEnabled`, `self.open_reconstruction_button.setEnabled`, `self.preview.clear_image`, `self.trash_button.setEnabled`, `self.trash_toggle.isChecked`.

- **`GalleryView._clear_selection(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L554))
  Actualiza estado: `self._selected`, `self.selected_id`. Colabora mediante: `self._set_details_visible`, `self.created_label.setText`, `self.file_info.clear`, `self.format_value_label.setText`, `self.metadata_status.clear`, `self.selected_name.clear`, `self.size_label.setText`.

- **`GalleryView._previous_page(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L565))
  Actualiza estado: `self._dirty`, `self.page_number`. Colabora mediante: `self.reload`.

- **`GalleryView._next_page(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L571))
  Actualiza estado: `self._dirty`, `self.page_number`. Colabora mediante: `self.reload`.

- **`GalleryView._open_selected(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L576))
  Colabora mediante: `self.open_requested.emit`.

- **`GalleryView._trash_view_changed(self, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L580))
  Colabora mediante: `self._clear_selection`, `self._metadata_save`, `self._metadata_timer.stop`, `self._query_now`, `self.delete_button.setVisible`, `self.trash_button.setAccessibleName`, `self.trash_button.setText`, `self.trash_button.setToolTip`, `self.trash_button.toolTip`.

- **`GalleryView._confirm_trash(self, item: GalleryItem) -> bool`** ([código](../kernelft/ui/qt/views/gallery_view.py#L590))
  Devuelve `bool`. Colabora mediante: `SettingsDecisionDialog`, `dialog.exec`.

- **`GalleryView._trash_selected(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L596))
  Actualiza estado: `self._batch_errors`. Colabora mediante: `self._confirm_trash`, `self._metadata_save`, `self._metadata_timer.stop`, `self._set_details_visible`, `self._sync_batch_controls`, `self._trash_pending.add`, `self.coordinator.set_trashed`, `self.trash_toggle.isChecked`.

- **`GalleryView._trash_changed(self, item: GalleryItem) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L611))
  Colabora mediante: `self._clear_selection`, `self._finish_mutation`, `self.checked_items.pop`.

- **`GalleryView.export_selected(self)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L617))
  Colabora mediante: `self.export_requested.emit`.

- **`GalleryView._check_item(self, item, checked)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L621))
  Colabora mediante: `self._sync_batch_controls`, `self.checked_items.pop`.

- **`GalleryView._select_page_checks(self)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L628))
  Colabora mediante: `check.isEnabled`, `check.setChecked`, `range`, `self.table.cellWidget`, `self.table.rowCount`.

- **`GalleryView._clear_checks(self)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L634))
  Colabora mediante: `check.setChecked`, `range`, `self._sync_batch_controls`, `self.checked_items.clear`, `self.table.cellWidget`, `self.table.rowCount`.

- **`GalleryView._sync_batch_controls(self)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L642))
  Colabora mediante: `bool`, `check.setEnabled`, `len`, `range`, `self.batch_delete_button.setEnabled`, `self.batch_delete_button.setVisible`, `self.batch_trash_button.setEnabled`, `self.batch_trash_button.setText`, `self.checked_label.setText`, `self.select_page_button.setEnabled`, `self.table.cellWidget`, `self.table.rowCount`, `self.trash_toggle.isChecked`.

- **`GalleryView._confirm_batch(self, items, permanent)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L656))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `SettingsDecisionDialog`, `dialog.exec`, `join`, `len`.

- **`GalleryView._delete_selected(self)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L667))
  Colabora mediante: `self._change_items`.

- **`GalleryView._change_checked(self, permanent)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L671))
  Colabora mediante: `list`, `self._change_items`, `self.checked_items.values`.

- **`GalleryView._change_items(self, items, permanent)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L674))
  Actualiza estado: `self._batch_errors`, `self._batch_ids`. Colabora mediante: `self._confirm_batch`, `self._metadata_save`, `self._metadata_timer.stop`, `self._set_details_visible`, `self._sync_batch_controls`, `self._trash_pending.update`, `self.coordinator.delete_permanently`, `self.coordinator.set_trashed`, `self.trash_toggle.isChecked`.

- **`GalleryView._item_deleted(self, item_id)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L695))
  Colabora mediante: `self._clear_selection`, `self._finish_mutation`, `self.checked_items.pop`.

- **`GalleryView._mutation_failed(self, item_id, error)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L701))
  Colabora mediante: `self._batch_errors.append`, `self._finish_mutation`, `self._metadata_failed`.

- **`GalleryView._finish_mutation(self, item_id)`** ([código](../kernelft/ui/qt/views/gallery_view.py#L706))
  Colabora mediante: `join`, `len`, `self._batch_ids.discard`, `self._set_details_visible`, `self._show_error`, `self._sync_batch_controls`, `self._trash_pending.discard`, `self.reload`, `self.status_message.emit`.

- **`GalleryView._open_selected_neural(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L718))
  Colabora mediante: `self.open_neural_requested.emit`.

- **`GalleryView._open_selected_reconstruction(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L722))
  Colabora mediante: `self.open_reconstruction_requested.emit`.

- **`GalleryView._schedule_metadata(self, field: str) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L726))
  Actualiza estado: `self._metadata_field`. Colabora mediante: `self._metadata_timer.start`.

- **`GalleryView._metadata_save(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L732))
  Actualiza estado: `self._metadata_field`. Colabora mediante: `astimezone`, `datetime.strptime`, `self.coordinator.update_date`, `self.coordinator.update_name`, `self.date_edit.text`, `self.metadata_status.setText`, `self.name_edit.text`, `strip`.

- **`GalleryView._format_changed(self, _index: int) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L750))
  Colabora mediante: `ImageFormat`, `self.coordinator.convert_format`, `self.item_format.currentData`, `self.metadata_status.setText`, `str`.

- **`GalleryView._metadata_saved(self, item: GalleryItem) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L759))
  Actualiza estado: `self._dirty`, `self._selected`, `self.selected_id`. Colabora mediante: `self.metadata_status.setText`, `self.reload`, `self.status_message.emit`.

- **`GalleryView._metadata_failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L769))
  Actualiza estado: `self._populating`. Colabora mediante: `QSignalBlocker`, `item.display_date.astimezone`, `self._set_details_visible`, `self.date_edit.setText`, `self.item_format.findData`, `self.item_format.setCurrentIndex`, `self.metadata_status.setText`, `self.name_edit.setText`, `strftime`.

- **`GalleryView._show_error(self, text: str) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L787))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`.

- **`GalleryView.close(self) -> None`** ([código](../kernelft/ui/qt/views/gallery_view.py#L791))
  Colabora mediante: `self._metadata_save`, `self._metadata_timer.stop`, `self._query_timer.stop`, `self.coordinator.close`.

<a id="archivo-kernelft-ui-qt-views-kernel-editor-py"></a>

## `kernelft/ui/qt/views/kernel_editor.py`

[Archivo](../kernelft/ui/qt/views/kernel_editor.py) · import: `kernelft.ui.qt.views.kernel_editor`.

Native Qt kernel editor using KernelFT's shared drafts and operations.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.domain.adjustments`, `kernelft.domain.filter_catalog`, `kernelft.ui.editor_logic`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `kernelft/ui/qt/views/editor_inspector.py`.

#### Clase `KernelCell`

Base(s): `QLineEdit`. [Código](../kernelft/ui/qt/views/kernel_editor.py#L29).

Compact editable cell with wrapped arrow-key navigation.

- **`KernelCell.__init__(self, row: int, column: int, value: float, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L36))
  Actualiza estado: `self.column`, `self.row`. Colabora mediante: `__init__`, `self._format`, `self.editingFinished.connect`, `self.setAlignment`, `self.setFixedSize`, `self.setObjectName`, `self.setProperty`, `self.setText`, `super`.

- **`KernelCell._format(value: float) -> str`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L48)) · decoradores: `staticmethod`
  Devuelve `str`. Colabora mediante: `float`.

- **`KernelCell.focusInEvent(self, event: QFocusEvent) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L51))
  Colabora mediante: `focusInEvent`, `self.selectAll`, `self.selected.emit`, `super`.

- **`KernelCell.keyPressEvent(self, event: QKeyEvent) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L56))
  Colabora mediante: `event.accept`, `event.key`, `keyPressEvent`, `self.navigate.emit`, `super`.

- **`KernelCell._finish_edit(self) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L70))
  Colabora mediante: `float`, `isfinite`, `polish`, `self.setProperty`, `self.style`, `self.text`, `self.value_changed.emit`, `strip`, `unpolish`.

#### Clase `AsciiKernelMatrix`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/kernel_editor.py#L89).

A small, rebuild-on-size-change matrix with a persistent selected cell.

- **`AsciiKernelMatrix.__init__(self, matrix: tuple[tuple[float, ...], ...], parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L96))
  Actualiza estado: `self._cells`, `self._grid`, `self._selected`, `self._size`. Colabora mediante: `QGridLayout`, `__init__`, `len`, `self._build`, `self._grid.setContentsMargins`, `self._grid.setHorizontalSpacing`, `self._grid.setVerticalSpacing`, `self.setObjectName`, `self.setProperty`, `super`.

- **`AsciiKernelMatrix.size(self) -> int`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L110)) · decoradores: `property`
  Devuelve `int`.

- **`AsciiKernelMatrix.selected_cell(self) -> tuple[int, int]`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L114)) · decoradores: `property`
  Devuelve `tuple[int, int]`.

- **`AsciiKernelMatrix._clear(self) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L117))
  Colabora mediante: `item.widget`, `self._cells.clear`, `self._grid.count`, `self._grid.takeAt`, `widget.deleteLater`.

- **`AsciiKernelMatrix._build(self, matrix: tuple[tuple[float, ...], ...]) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L125))
  Actualiza estado: `self._size`. Colabora mediante: `KernelCell`, `cell.navigate.connect`, `cell.selected.connect`, `cell.setFixedWidth`, `cell.value_changed.connect`, `len`, `range`, `self._clear`, `self._grid.addWidget`, `self._select`.

- **`AsciiKernelMatrix.set_matrix(self, matrix: tuple[tuple[float, ...], ...]) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L142))
  Actualiza estado: `self._selected`. Colabora mediante: `KernelCell._format`, `QSignalBlocker`, `cell.setText`, `len`, `self._build`, `self._cells.items`.

- **`AsciiKernelMatrix.set_selected(self, row: int, column: int, *, focus: bool=False) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L153))
  Colabora mediante: `self._select`.

- **`AsciiKernelMatrix._select(self, position: tuple[int, int], *, focus: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L157))
  Actualiza estado: `self._selected`. Colabora mediante: `current.selectAll`, `current.setFocus`, `current.setProperty`, `current.style`, `polish`, `previous.setProperty`, `previous.style`, `self._cells.get`, `self.cell_selected.emit`, `unpolish`.

- **`AsciiKernelMatrix.focus_cell(self, row: int, column: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L174))
  Colabora mediante: `self._select`.

- **`AsciiKernelMatrix._cell_selected(self, row: int, column: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L177))
  Colabora mediante: `self._select`.

- **`AsciiKernelMatrix._navigate(self, row: int, column: int, row_delta: int, column_delta: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L180))
  Colabora mediante: `self._select`, `toroidal_target`.

- **`AsciiKernelMatrix._cell_changed(self, row: int, column: int, value: object) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L184))
  Colabora mediante: `self._select`, `self.cell_changed.emit`.

- **`AsciiKernelMatrix.setEnabled(self, enabled: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L188))
  Colabora mediante: `cell.setEnabled`, `self._cells.values`, `setEnabled`, `super`.

#### Clase `KernelEditorPane`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/kernel_editor.py#L194).

Kernel draft controls; all processing remains in QtDocumentController.

- **`KernelEditorPane.__init__(self, controller: QtDocumentController, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L205))
  Actualiza estado: `self._busy`, `self._controller`, `self._document_available`, `self._save_available`, `self.apply_button`, `self.apply_save_button`, `self.error_label`, `self.matrix`, `self.matrix_status`, `self.parameter_controls`, `self.parameter_section`, `self.parameters_hidden_label`, `self.parameters_widget`, `self.preset_empty`, `self.preset_row`, `self.preset_selector`, `self.size_buttons`, `self.zone_button`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `AsciiKernelMatrix`, `AsciiNumericControl`, `AsciiPanel`, `AsciiSectionLabel`, `QGridLayout`, `QHBoxLayout`, `QLabel`, `QVBoxLayout`, `QWidget`, `__init__`, `action_layout.addWidget`, `action_layout.setContentsMargins`, `action_layout.setSpacing`, `actions.setObjectName`, `actions.setProperty`, `button.clicked.connect`, `button.setMinimumWidth`, `button.setProperty`, `button.setSizePolicy`, `button.setText`, `control.changed.connect`, `controller.kernel_matrix`, `controller.parameters_visible`, `matrix_panel.body_layout.addWidget`, `matrix_panel.body_layout.setContentsMargins`, `navigation.setObjectName`, `navigation_layout.addWidget`, `navigation_layout.setContentsMargins`, `navigation_layout.setSpacing`, `parameter_layout.addWidget`, `parameter_layout.setContentsMargins`, `parameter_layout.setSpacing`, `parameter_section.setSizePolicy`, `parameters.setObjectName`, `parameters.setProperty`, `preset_label.setMaximumWidth`, `preset_label.setMinimumWidth`, `preset_label.setProperty`, `preset_layout.addWidget`, `preset_layout.setContentsMargins`, `preset_layout.setSpacing`, `range`, `root.addStretch`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self._sync_enabled`, `self.apply_button.clicked.connect`, `self.apply_button.setProperty`, `self.apply_save_button.clicked.connect`, `self.apply_save_button.setProperty`, `self.error_label.hide`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.matrix.cell_changed.connect`, `self.matrix.cell_selected.connect`, `self.matrix_status.setObjectName`, `self.matrix_status.setProperty`, `self.parameters_hidden_label.setAlignment`, `self.parameters_hidden_label.setMinimumHeight`, `self.parameters_hidden_label.setMinimumWidth`, `self.parameters_hidden_label.setObjectName`, `self.parameters_hidden_label.setProperty`, `self.parameters_hidden_label.setSizePolicy`, `self.parameters_hidden_label.setToolTip`, `self.parameters_hidden_label.setWordWrap`, `self.preset_empty.setAlignment`, `self.preset_empty.setMinimumHeight`, `self.preset_empty.setMinimumWidth`, `self.preset_empty.setObjectName`, `self.preset_empty.setProperty`, `self.preset_empty.setSizePolicy`, `self.preset_empty.setWordWrap`, `self.preset_selector.currentIndexChanged.connect`, `self.preset_selector.setMinimumContentsLength`, `self.preset_selector.setMinimumWidth`, `self.preset_selector.setSizeAdjustPolicy`, `self.preset_selector.setSizePolicy`, `self.setObjectName`, `self.setProperty`, `self.set_available_presets`, `self.set_parameters_visible`, `self.sync_from_controller`, `self.zone_button.clicked.connect`, `self.zone_button.setMinimumHeight`, `self.zone_button.setProperty`, `self.zone_button.setSizePolicy`, `size_label.setProperty`, `size_layout.addWidget`, `size_layout.setColumnStretch`, `size_layout.setContentsMargins`, `size_layout.setSpacing`, `super`.

- **`KernelEditorPane._preset_index_changed(self, _index: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L358))
  Colabora mediante: `self.preset_changed.emit`, `self.preset_selector.currentData`, `str`.

- **`KernelEditorPane.set_available_presets(self, names: tuple[str, ...], selected: str) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L363))
  Colabora mediante: `QSignalBlocker`, `bool`, `groups.get`, `self.preset_empty.setVisible`, `self.preset_row.setVisible`, `self.preset_selector.addItem`, `self.preset_selector.clear`, `self.preset_selector.count`, `self.preset_selector.findData`, `self.preset_selector.setCurrentIndex`, `self.preset_selector.setEnabled`, `self.preset_selector.setItemData`.

- **`KernelEditorPane.set_parameters_visible(self, visible: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L379))
  Colabora mediante: `self.parameter_section.setVisible`, `self.parameters_hidden_label.setVisible`, `self.parameters_widget.setVisible`.

- **`KernelEditorPane._selected_cell_changed(self, row: int, column: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L384))
  Colabora mediante: `self._cell_status`, `self.cell_selected.emit`, `self.matrix_status.setText`.

- **`KernelEditorPane._cell_status(self, row: int, column: int) -> str`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L388))
  Devuelve `str`. Colabora mediante: `cell.text`, `self.matrix._cells.get`.

- **`KernelEditorPane.sync_from_controller(self, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L393))
  Colabora mediante: `QSignalBlocker`, `control.set_value`, `controller.kernel_matrix`, `self._selected_cell_changed`, `self._update_size_buttons`, `self.clear_error`, `self.matrix.set_matrix`, `self.matrix.set_selected`, `self.parameter_controls.items`, `self.preset_selector.findData`, `self.preset_selector.setCurrentIndex`.

- **`KernelEditorPane._update_size_buttons(self, selected: int) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L405))
  Colabora mediante: `button.setProperty`, `button.style`, `polish`, `self.size_buttons.items`, `unpolish`.

- **`KernelEditorPane.set_size(self, size: int, matrix: tuple[tuple[float, ...], ...], selected: tuple[int, int]) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L411))
  Colabora mediante: `self._selected_cell_changed`, `self._update_size_buttons`, `self.matrix.set_matrix`, `self.matrix.set_selected`.

- **`KernelEditorPane.set_document_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L417))
  Actualiza estado: `self._document_available`. Colabora mediante: `self._sync_enabled`.

- **`KernelEditorPane.set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L421))
  Actualiza estado: `self._busy`. Colabora mediante: `self._sync_enabled`.

- **`KernelEditorPane._sync_enabled(self) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L425))
  Colabora mediante: `control.setEnabled`, `self.apply_button.setEnabled`, `self.apply_save_button.setEnabled`, `self.matrix.setEnabled`, `self.parameter_controls.values`, `self.preset_selector.count`, `self.preset_selector.setEnabled`, `self.zone_button.setEnabled`.

- **`KernelEditorPane.set_save_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L435))
  Actualiza estado: `self._save_available`. Colabora mediante: `bool`, `self._sync_enabled`.

- **`KernelEditorPane.show_error(self, text: str) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L439))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`.

- **`KernelEditorPane.clear_error(self) -> None`** ([código](../kernelft/ui/qt/views/kernel_editor.py#L443))
  Colabora mediante: `self.show_error`.

<a id="archivo-kernelft-ui-qt-views-neural-edge-view-py"></a>

## `kernelft/ui/qt/views/neural_edge_view.py`

[Archivo](../kernelft/ui/qt/views/neural_edge_view.py) · import: `kernelft.ui.qt.views.neural_edge_view`.

Independent Neural Edge workspace sharing the active editor document.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.image_export`, `kernelft.domain.neural_edge`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.raster_image_view`, `kernelft.ui.qt.widgets.wrapping_layout`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_neural_edge.py`, `tests/test_qt_neural_layout.py`, `tests/test_qt_wrapping_layout.py`, `tests/test_release_15.py`.

#### Clase `_NeuralRasterView`

Base(s): `RasterImageView`. [Código](../kernelft/ui/qt/views/neural_edge_view.py#L34).

- **`_NeuralRasterView.fit_image(self) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L37))
  Colabora mediante: `fit_image`, `super`.

#### Clase `NeuralEdgeView`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/neural_edge_view.py#L42).

- **`NeuralEdgeView.__init__(self, parent: QWidget | None=None, *, interpretations_enabled: bool=NEURAL_EDGE_INTERPRETATIONS_ENABLED, managed_gallery_dir: Path | None=None) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L49))
  Actualiza estado: `self._busy`, `self._document_available`, `self._interpretations_enabled`, `self._managed_gallery_dir`, `self._metadata`, `self._model_available`, `self._original`, `self._preset_table`, `self._result`, `self._source_path`, `self._zoom_actual`, `self.apply_button`, `self.cancel_button`, `self.compare`, `self.controls_scroll`, `self.cpu_warning`, `self.detail`, `self.export_button`, `self.fidelity_warning`, `self.image_view`, `self.interpretation`, `self.message`, `self.model_status`, `self.open_button`, `self.preset_button`, `self.preset_description`, `self.preview_button`, `self.progress`, `self.return_button`, `self.source_label`, `self.threshold`, `self.width`, `self.zoom_button`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `AsciiElidedLabel`, `AsciiPanel`, `QFormLayout`, `QHBoxLayout`, `QLabel`, `QProgressBar`, `QScrollArea`, `QSpinBox`, `WrappingLayout`, `_NeuralRasterView`, `__init__`, `controls.body_layout.addLayout`, `controls.body_layout.addStretch`, `controls.body_layout.addWidget`, `form.addRow`, `form.setContentsMargins`, `form.setFieldGrowthPolicy`, `form.setRowWrapPolicy`, `form.setVerticalSpacing`, `preview_panel.body_layout.addLayout`, `preview_panel.body_layout.addWidget`, `preview_panel.body_layout.setContentsMargins`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self._show_preset_description`, `self._sync_enabled`, `self.apply_button.clicked.connect`, `self.apply_button.setProperty`, `self.cancel_button.clicked.connect`, `self.cancel_button.hide`, `self.cancel_button.setEnabled`, `self.compare.addItems`, `self.compare.currentIndexChanged.connect`, `self.controls_scroll.setFrameStyle`, `self.controls_scroll.setMaximumWidth`, `self.controls_scroll.setMinimumWidth`, `self.controls_scroll.setObjectName`, `self.controls_scroll.setWidget`, `self.controls_scroll.setWidgetResizable`, `self.cpu_warning.setObjectName`, `self.detail.hide`, `self.detail.setObjectName`, `self.detail.setRange`, `self.detail.setSuffix`, `self.detail.setValue`, `self.export_button.clicked.connect`, `self.export_button.setEnabled`, `self.fidelity_warning.setObjectName`, `self.image_view.setDragMode`, `self.image_view.setObjectName`, `self.interpretation.addItem`, `self.interpretation.currentIndexChanged.connect`, `self.interpretation.findData`, `self.interpretation.setCurrentIndex`, `self.message.setObjectName`, `self.message.setWordWrap`, `self.model_status.setObjectName`, `self.model_status.setWordWrap`, `self.open_button.clicked.connect`, `self.preset_button.clicked.connect`, `self.preset_description.setObjectName`, `self.preset_description.setWordWrap`, `self.preview_button.clicked.connect`, `self.progress.hide`, `self.progress.setObjectName`, `self.progress.setRange`, `self.progress.setTextVisible`, `self.progress.setValue`, `self.return_button.clicked.connect`, `self.setObjectName`, `self.threshold.setObjectName`, `self.threshold.setRange`, `self.threshold.setSuffix`, `self.threshold.setToolTip`, `self.threshold.setValue`, `self.threshold.valueChanged.connect`, `self.width.addItem`, `self.width.currentIndexChanged.connect`, `self.zoom_button.clicked.connect`, `super`, `toolbar.addWidget`, `toolbar.setObjectName`, `warning.setWordWrap`.

- **`NeuralEdgeView.parameters(self) -> NeuralEdgeParameters`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L223))
  Devuelve `NeuralEdgeParameters`. Colabora mediante: `NeuralEdgeParameters.preset`, `NeuralEdgeParameters.refined`, `round`, `self.interpretation.currentData`, `self.threshold.value`, `self.width.currentData`.

- **`NeuralEdgeView.set_defaults(self, parameters: NeuralEdgeParameters) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L237))
  Colabora mediante: `control.blockSignals`, `max`, `round`, `self._show_preset_description`, `self.interpretation.findData`, `self.interpretation.setCurrentIndex`, `self.threshold.setValue`, `self.width.findData`, `self.width.setCurrentIndex`, `tuple`, `zip`.

- **`NeuralEdgeView._preset_defaults(self) -> NeuralEdgeParameters`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L252))
  Devuelve `NeuralEdgeParameters`. Colabora mediante: `NeuralEdgeParameters.preset`, `self.interpretation.currentData`.

- **`NeuralEdgeView.set_preset_table(self, table: dict[str, tuple[float, float]] | None) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L259))
  Use the active model's calibrated interpretations (None = 1.x calibration). Actualiza estado: `self._preset_table`.

- **`NeuralEdgeView._reset_current_preset(self) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L263))
  Colabora mediante: `self._invalidate_result`, `self._preset_defaults`, `self.set_defaults`.

- **`NeuralEdgeView._select_preset(self, *_args) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L267))
  Colabora mediante: `bool`, `self._invalidate_result`, `self._preset_defaults`, `self.parameters`, `self.preview_requested.emit`, `self.set_defaults`.

- **`NeuralEdgeView._show_preset_description(self, preset_id: str) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L274))
  Colabora mediante: `descriptions.get`, `self.preset_description.setText`.

- **`NeuralEdgeView._manual_controls_changed(self, *_args) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L282))
  Colabora mediante: `self._invalidate_result`, `self.interpretation.currentText`, `self.preset_description.setText`.

- **`NeuralEdgeView.set_document(self, path: Path | None, image_bgr: np.ndarray | None) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L289))
  Actualiza estado: `self._document_available`, `self._metadata`, `self._original`, `self._result`, `self._source_path`. Colabora mediante: `image_bgr.copy`, `self._sync_enabled`, `self.compare.setCurrentIndex`, `self.export_button.setEnabled`, `self.image_view.clear_image`, `self.image_view.set_image`, `self.source_label.setToolTip`, `self.source_label.set_full_text`, `str`.

- **`NeuralEdgeView.show_preview(self, image_bgr: np.ndarray, metadata: dict | None=None) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L308))
  Actualiza estado: `self._metadata`, `self._result`. Colabora mediante: `bool`, `image_bgr.copy`, `self._display_comparison`, `self.compare.setCurrentIndex`, `self.export_button.setEnabled`, `self.message.setText`.

- **`NeuralEdgeView._display_comparison(self, *_args) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L316))
  Colabora mediante: `center`, `rect`, `self.compare.currentIndex`, `self.image_view.centerOn`, `self.image_view.mapToScene`, `self.image_view.setTransform`, `self.image_view.set_image`, `self.image_view.transform`, `self.image_view.viewport`.

- **`NeuralEdgeView._toggle_zoom(self) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L326))
  Actualiza estado: `self._zoom_actual`, `self.image_view.actual_size`. Colabora mediante: `self.image_view.fit_image`, `self.image_view.resetTransform`, `self.zoom_button.setText`.

- **`NeuralEdgeView._invalidate_result(self, *_args) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L335))
  Actualiza estado: `self._metadata`. Colabora mediante: `self.export_button.setEnabled`, `self.message.setText`.

- **`NeuralEdgeView._export_png(self) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L340))
  Colabora mediante: `Path`, `QFileDialog.getSaveFileName`, `QSaveFile`, `bgr_to_qimage`, `endswith`, `image.save`, `image.setText`, `json.dumps`, `output.cancelWriting`, `output.commit`, `output.errorString`, `output.open`, `path.lower`, `self.message.setText`, `self.show_error`, `str`, `validate_export_destination`.

- **`NeuralEdgeView.set_model_status(self, available: bool, message: str) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L369))
  Actualiza estado: `self._metadata`, `self._model_available`. Colabora mediante: `self._sync_enabled`, `self.export_button.setEnabled`, `self.message.setText`, `self.model_status.setText`.

- **`NeuralEdgeView.set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L378))
  Actualiza estado: `self._busy`. Colabora mediante: `bool`, `self._sync_enabled`, `self.apply_button.setEnabled`, `self.cancel_button.setEnabled`, `self.cancel_button.setVisible`, `self.detail.setEnabled`, `self.export_button.setEnabled`, `self.interpretation.setEnabled`, `self.open_button.setEnabled`, `self.preset_button.setEnabled`, `self.preview_button.setEnabled`, `self.progress.setVisible`, `self.threshold.setEnabled`, `self.width.setEnabled`.

- **`NeuralEdgeView.set_progress(self, done: int, total: int) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L396))
  Colabora mediante: `max`, `min`, `self.message.setText`, `self.progress.setRange`, `self.progress.setValue`.

- **`NeuralEdgeView.show_error(self, message: str) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L401))
  Colabora mediante: `self.message.setText`.

- **`NeuralEdgeView._sync_enabled(self) -> None`** ([código](../kernelft/ui/qt/views/neural_edge_view.py#L404))
  Colabora mediante: `self.apply_button.setEnabled`, `self.preview_button.setEnabled`.

<a id="archivo-kernelft-ui-qt-views-reconstruction-view-py"></a>

## `kernelft/ui/qt/views/reconstruction_view.py`

[Archivo](../kernelft/ui/qt/views/reconstruction_view.py) · import: `kernelft.ui.qt.views.reconstruction_view`.

Free-text, full-frame Neural Reconstruction workspace.

Dependencias internas: `kernelft.application.image_export`, `kernelft.application.reconstruction_request_policy`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.instructir_wordpiece`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.raster_image_view`, `kernelft.ui.qt.widgets.wrapping_layout`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `tests/test_installer_components.py`, `tests/test_instructir_15.py`, `tests/test_release_15.py`.

#### Clase `ReconstructionView`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/reconstruction_view.py#L22).

- **`ReconstructionView.__init__(self, parent: QWidget | None=None, *, managed_gallery_dir: Path | None=None) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L32))
  Actualiza estado: `self._actual_size`, `self._busy`, `self._difference`, `self._history_after`, `self._history_before`, `self._history_dialog`, `self._managed_gallery_dir`, `self._metadata`, `self._model_ready`, `self._original`, `self._result`, `self._source_path`, `self._token_count`, `self._token_limit`, `self._tokenizer`, `self.apply_button`, `self.cancel_button`, `self.compare`, `self.comparison_stats`, `self.export_button`, `self.history_button`, `self.image_view`, `self.message`, `self.model_selector`, `self.model_status`, `self.open_button`, `self.preview_button`, `self.prompt`, `self.redo_button`, `self.return_button`, `self.source_label`, `self.token_limit_label`, `self.undo_button`, `self.zoom_button`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `AsciiElidedLabel`, `AsciiPanel`, `BertWordPiece`, `InstructIRFiles.bundled`, `QHBoxLayout`, `QLabel`, `QPlainTextEdit`, `QScrollArea`, `RasterImageView`, `WrappingLayout`, `__init__`, `controls.body_layout.addLayout`, `controls.body_layout.addStretch`, `controls.body_layout.addWidget`, `history_actions.addWidget`, `limit.setWordWrap`, `note.setWordWrap`, `preview.body_layout.addLayout`, `preview.body_layout.addWidget`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `scroll.setFrameStyle`, `scroll.setMaximumWidth`, `scroll.setMinimumWidth`, `scroll.setObjectName`, `scroll.setWidget`, `scroll.setWidgetResizable`, `self._sync`, `self.apply_button.clicked.connect`, `self.apply_button.setProperty`, `self.cancel_button.clicked.connect`, `self.compare.addItems`, `self.compare.currentIndexChanged.connect`, `self.comparison_stats.setObjectName`, `self.comparison_stats.setWordWrap`, `self.export_button.clicked.connect`, `self.history_button.clicked.connect`, `self.history_button.setEnabled`, `self.history_button.setToolTip`, `self.image_view.setDragMode`, `self.image_view.setObjectName`, `self.message.setObjectName`, `self.message.setWordWrap`, `self.model_selector.addItem`, `self.model_selector.currentIndexChanged.connect`, `self.model_status.setObjectName`, `self.model_status.setWordWrap`, `self.open_button.clicked.connect`, `self.preview_button.clicked.connect`, `self.prompt.setMaximumHeight`, `self.prompt.setObjectName`, `self.prompt.setPlaceholderText`, `self.prompt.textChanged.connect`, `self.redo_button.clicked.connect`, `self.redo_button.setEnabled`, `self.return_button.clicked.connect`, `self.setObjectName`, `self.token_limit_label.setObjectName`, `self.token_limit_label.setToolTip`, `self.token_limit_label.setWordWrap`, `self.undo_button.clicked.connect`, `self.undo_button.setEnabled`, `self.zoom_button.clicked.connect`, `super`, `toolbar.addWidget`.

- **`ReconstructionView.set_document(self, path: Path | None, image_bgr: np.ndarray | None) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L159))
  Actualiza estado: `self._difference`, `self._metadata`, `self._original`, `self._result`, `self._source_path`. Colabora mediante: `image_bgr.copy`, `self._sync`, `self.compare.setCurrentIndex`, `self.comparison_stats.setText`, `self.image_view.clear_image`, `self.image_view.set_image`, `self.source_label.set_full_text`.

- **`ReconstructionView.clear_history_pair(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L176))
  Actualiza estado: `self._history_after`, `self._history_before`. Colabora mediante: `self._history_dialog.close`, `self.history_button.setEnabled`.

- **`ReconstructionView.set_history_pair(self, before: np.ndarray, after: np.ndarray) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L183))
  Actualiza estado: `self._history_after`, `self._history_before`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `after.copy`, `before.copy`, `self._history_after_view.set_image`, `self._history_before_view.set_image`, `self._history_dialog.isVisible`, `self._update_history_stats`, `self.history_button.setEnabled`.

- **`ReconstructionView.set_history_actions(self, can_undo: bool, can_redo: bool) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L194))
  Colabora mediante: `self.redo_button.setEnabled`, `self.undo_button.setEnabled`.

- **`ReconstructionView._open_history_dialog(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L198))
  Actualiza estado: `self._history_after_view`, `self._history_before_view`, `self._history_dialog`, `self._history_stats`. Colabora mediante: `AsciiActionButton`, `AsciiPanel`, `QDialog`, `QHBoxLayout`, `QLabel`, `QVBoxLayout`, `RasterImageView`, `after_panel.body_layout.addWidget`, `before_panel.body_layout.addWidget`, `close_button.clicked.connect`, `dialog.resize`, `dialog.setObjectName`, `dialog.setWindowTitle`, `layout.addLayout`, `layout.addWidget`, `panes.addWidget`, `self._history_after_view.set_image`, `self._history_before_view.set_image`, `self._history_dialog.raise_`, `self._history_dialog.show`, `self._history_stats.setObjectName`, `self._update_history_stats`.

- **`ReconstructionView._update_history_stats(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L232))
  Colabora mediante: `delta.mean`, `float`, `np.abs`, `np.any`, `np.mean`, `np.subtract`, `self._history_stats.setText`.

- **`ReconstructionView.show_preview(self, image_bgr: np.ndarray, metadata: dict) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L241))
  Actualiza estado: `self._difference`, `self._metadata`, `self._result`. Colabora mediante: `astype`, `delta.mean`, `float`, `image_bgr.copy`, `isinstance`, `join`, `metadata.get`, `np.abs`, `np.any`, `np.mean`, `np.minimum`, `np.subtract`, `self._display`, `self._sync`, `self.compare.setCurrentIndex`, `self.comparison_stats.setText`, `self.message.setText`, `step.get`.

- **`ReconstructionView._display(self, *_args) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L282))
  Colabora mediante: `self.compare.currentIndex`, `self.compare.setCurrentIndex`, `self.image_view.set_image`.

- **`ReconstructionView._toggle_zoom(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L291))
  Actualiza estado: `self._actual_size`. Colabora mediante: `self.image_view.fit_image`, `self.image_view.resetTransform`, `self.zoom_button.setText`.

- **`ReconstructionView._prompt_changed(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L299))
  Colabora mediante: `self._clear_preview`, `self._sync`, `self._update_token_count`.

- **`ReconstructionView._model_changed(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L304))
  Actualiza estado: `self._model_ready`. Colabora mediante: `self._clear_preview`, `self._sync`, `self.model_requested.emit`, `self.model_selector.currentData`.

- **`ReconstructionView.set_model_status(self, ready: bool, message: str) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L310))
  Actualiza estado: `self._model_ready`. Colabora mediante: `QSignalBlocker`, `self._clear_preview`, `self._sync`, `self.model_selector.currentIndex`, `self.model_selector.setCurrentIndex`, `self.model_status.setText`.

- **`ReconstructionView.set_token_limit(self, value: int) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L320))
  Actualiza estado: `self._token_limit`. Colabora mediante: `self._clear_preview`, `self._sync`, `self._update_token_count`.

- **`ReconstructionView._clear_preview(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L327))
  Actualiza estado: `self._difference`, `self._metadata`, `self._result`. Colabora mediante: `self.compare.currentIndex`, `self.compare.setCurrentIndex`, `self.comparison_stats.setText`.

- **`ReconstructionView._update_token_count(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L335))
  Actualiza estado: `self._token_count`. Colabora mediante: `len`, `normalize_restoration_prompt`, `prompt.strip`, `self._tokenizer.encode`, `self.prompt.toPlainText`, `self.token_limit_label.setText`.

- **`ReconstructionView.set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L358))
  Actualiza estado: `self._busy`. Colabora mediante: `self._sync`, `self.cancel_button.setEnabled`, `self.message.setText`, `self.model_selector.currentData`, `self.model_selector.setEnabled`, `self.open_button.setEnabled`, `self.prompt.setEnabled`.

- **`ReconstructionView.show_error(self, message: str) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L368))
  Colabora mediante: `self.message.setText`.

- **`ReconstructionView._sync(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L371))
  Colabora mediante: `bool`, `len`, `self.apply_button.setEnabled`, `self.cancel_button.setEnabled`, `self.export_button.setEnabled`, `self.model_selector.currentData`, `self.preview_button.setEnabled`, `self.prompt.toPlainText`, `strip`.

- **`ReconstructionView._export(self) -> None`** ([código](../kernelft/ui/qt/views/reconstruction_view.py#L382))
  Colabora mediante: `Path`, `QFileDialog.getSaveFileName`, `QSaveFile`, `bgr_to_qimage`, `endswith`, `image.save`, `image.setText`, `json.dumps`, `output.cancelWriting`, `output.commit`, `output.errorString`, `output.open`, `path.lower`, `self.message.setText`, `self.show_error`, `str`, `validate_export_destination`.

<a id="archivo-kernelft-ui-qt-views-save-dialog-py"></a>

## `kernelft/ui/qt/views/save_dialog.py`

[Archivo](../kernelft/ui/qt/views/save_dialog.py) · import: `kernelft.ui.qt.views.save_dialog`.

Compact native dialog for the existing GalleryService save contract.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.domain.models`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`.

#### Clase `SaveGalleryDialog`

Base(s): `QDialog`. [Código](../kernelft/ui/qt/views/save_dialog.py#L15).

Collect only SaveGalleryRequest fields; storage remains in GalleryService.

- **`SaveGalleryDialog.__init__(self, parent=None, *, default_format: ImageFormat=ImageFormat.PNG) -> None`** ([código](../kernelft/ui/qt/views/save_dialog.py#L18))
  Actualiza estado: `self._request`, `self.date_edit`, `self.error_label`, `self.format_selector`, `self.name_edit`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `AsciiSectionLabel`, `QHBoxLayout`, `QLabel`, `QVBoxLayout`, `QWidgetRow`, `__init__`, `actions.addStretch`, `actions.addWidget`, `actions.setContentsMargins`, `actions.setSpacing`, `astimezone`, `cancel.clicked.connect`, `datetime.now`, `format_label.setMinimumWidth`, `format_label.setProperty`, `format_row.addWidget`, `format_row.setContentsMargins`, `format_row.setSpacing`, `root.addLayout`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `save.clicked.connect`, `save.setProperty`, `self.date_edit.setObjectName`, `self.date_edit.setText`, `self.error_label.hide`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.format_selector.addItem`, `self.format_selector.findData`, `self.format_selector.setCurrentIndex`, `self.name_edit.setObjectName`, `self.name_edit.setPlaceholderText`, `self.setModal`, `self.setObjectName`, `self.setWindowTitle`, `strftime`, `super`.

- **`SaveGalleryDialog.save_request(self) -> SaveGalleryRequest | None`** ([código](../kernelft/ui/qt/views/save_dialog.py#L77)) · decoradores: `property`
  Devuelve `SaveGalleryRequest | None`.

- **`SaveGalleryDialog._accept_request(self) -> None`** ([código](../kernelft/ui/qt/views/save_dialog.py#L80))
  Actualiza estado: `self._request`. Colabora mediante: `ImageFormat`, `SaveGalleryRequest`, `astimezone`, `datetime.strptime`, `isinstance`, `join`, `len`, `self._show_error`, `self.accept`, `self.date_edit.text`, `self.format_selector.currentData`, `self.name_edit.text`, `split`, `str`, `strip`.

- **`SaveGalleryDialog._show_error(self, text: str) -> None`** ([código](../kernelft/ui/qt/views/save_dialog.py#L101))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`.

#### Clase `QWidgetRow`

Base(s): `QHBoxLayout`. [Código](../kernelft/ui/qt/views/save_dialog.py#L106).

Small label + line edit row used by the dialog.

- **`QWidgetRow.__init__(self, label: str, parent=None) -> None`** ([código](../kernelft/ui/qt/views/save_dialog.py#L109))
  Actualiza estado: `self.edit`. Colabora mediante: `QLabel`, `QLineEdit`, `__init__`, `self.addWidget`, `self.edit.setProperty`, `self.setContentsMargins`, `self.setSpacing`, `super`, `title.setMinimumWidth`, `title.setProperty`.

<a id="archivo-kernelft-ui-qt-views-settings-view-py"></a>

## `kernelft/ui/qt/views/settings_view.py`

[Archivo](../kernelft/ui/qt/views/settings_view.py) · import: `kernelft.ui.qt.views.settings_view`.

Kernel Studio Settings with committed, draft, and preview state.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.settings_service`, `kernelft.domain.filter_catalog`, `kernelft.domain.models`, `kernelft.infrastructure.neural_edge`, `kernelft.ui.qt.controllers.model_install_coordinator`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.themes`.

Consumido directamente por: `kernelft/ui/qt/shell/export.py`, `kernelft/ui/qt/views/__init__.py`, `kernelft/ui/qt/views/gallery_view.py`, `tests/test_qt_neural_background.py`, `tests/test_qt_settings.py`.

#### Clase `SquareDimensionSpinBox`

Base(s): `QSpinBox`. [Código](../kernelft/ui/qt/views/settings_view.py#L56).

Keep integer storage while presenting a square dimension unambiguously.

- **`SquareDimensionSpinBox.textFromValue(self, value: int) -> str`** ([código](../kernelft/ui/qt/views/settings_view.py#L59))
  Devuelve `str`.

- **`SquareDimensionSpinBox.valueFromText(self, text: str) -> int`** ([código](../kernelft/ui/qt/views/settings_view.py#L62))
  Devuelve `int`. Colabora mediante: `int`, `match.group`, `re.search`, `self.minimum`.

#### Clase `SettingsDecisionDialog`

Base(s): `QDialog`. [Código](../kernelft/ui/qt/views/settings_view.py#L67).

Small non-native confirmation dialog using Kernel Studio controls.

- **`SettingsDecisionDialog.__init__(self, title: str, message: str, actions: tuple[tuple[str, str], ...], parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L70))
  Actualiza estado: `self.choice`. Colabora mediante: `AsciiActionButton`, `AsciiSectionLabel`, `QHBoxLayout`, `QLabel`, `QVBoxLayout`, `__init__`, `body.setMinimumWidth`, `body.setObjectName`, `body.setProperty`, `body.setWordWrap`, `button.clicked.connect`, `button.setProperty`, `choice.replace`, `enumerate`, `root.addLayout`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `row.addStretch`, `row.addWidget`, `self.setModal`, `self.setObjectName`, `self.setWindowTitle`, `super`.

- **`SettingsDecisionDialog._choose(self, choice: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L104))
  Actualiza estado: `self.choice`. Colabora mediante: `self.accept`.

#### Clase `SettingsView`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/settings_view.py#L109).

Edit one shared draft without persisting previews until Apply.

- **`SettingsView.__init__(self, service: SettingsService, parent: QWidget | None=None, *, model_manager: NeuralEdgeModelManager | None=None) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L131))
  Actualiza estado: `self._action_buttons`, `self._category_buttons`, `self._committed`, `self._current_category`, `self._draft_model_sha256`, `self._draft_model_source`, `self._draft_valid`, `self._filter_updating`, `self._loading`, `self._pages`, `self._pending_count`, `self.model_jobs`, `self.model_manager`, `self.service`. Colabora mediante: `QtModelInstallCoordinator`, `__init__`, `self._build_ui`, `self._configure_focus_order`, `self._connect_draft_controls`, `self._load_all`, `self.model_jobs.busy_changed.connect`, `self.model_jobs.completed.connect`, `self.model_jobs.failed.connect`, `self.setObjectName`, `self.setProperty`, `self.set_category`, `super`.

- **`SettingsView.has_pending_changes(self) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L165)) · decoradores: `property`
  Devuelve `bool`.

- **`SettingsView.pending_count(self) -> int`** ([código](../kernelft/ui/qt/views/settings_view.py#L169)) · decoradores: `property`
  Devuelve `int`.

- **`SettingsView.draft_is_valid(self) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L173)) · decoradores: `property`
  Devuelve `bool`.

- **`SettingsView._build_ui(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L176))
  Actualiza estado: `self.back_button`, `self.stack`. Colabora mediante: `AsciiActionButton`, `AsciiPanel`, `QHBoxLayout`, `QStackedWidget`, `button.clicked.connect`, `button.setProperty`, `content.body_layout.addWidget`, `content.body_layout.setContentsMargins`, `getattr`, `index.body_layout.addStretch`, `index.body_layout.addWidget`, `index.body_layout.setContentsMargins`, `index.body_layout.setSpacing`, `index.setMaximumWidth`, `index.setMinimumWidth`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self.back_button.clicked.connect`, `self.stack.addWidget`, `self.stack.setObjectName`, `self.stack.setProperty`.

- **`SettingsView._page(self, title: str, description: str) -> tuple[QWidget, QVBoxLayout, QFormLayout]`** ([código](../kernelft/ui/qt/views/settings_view.py#L213))
  Devuelve `tuple[QWidget, QVBoxLayout, QFormLayout]`. Colabora mediante: `QFormLayout`, `QLabel`, `QScrollArea`, `QVBoxLayout`, `QWidget`, `body.setProperty`, `explanation.setMaximumWidth`, `explanation.setProperty`, `explanation.setWordWrap`, `form.setContentsMargins`, `form.setFieldGrowthPolicy`, `form.setHorizontalSpacing`, `form.setRowWrapPolicy`, `form.setVerticalSpacing`, `form_host.setMinimumWidth`, `form_host.setObjectName`, `form_host.setProperty`, `form_host.setSizePolicy`, `heading.setProperty`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `replace`, `scroll.setFrameStyle`, `scroll.setHorizontalScrollBarPolicy`, `scroll.setObjectName`, `scroll.setWidget`, `scroll.setWidgetResizable`, `title.lower`.

- **`SettingsView._combo(name: str, items: tuple[tuple[str, object], ...]) -> QComboBox`** ([código](../kernelft/ui/qt/views/settings_view.py#L249)) · decoradores: `staticmethod`
  Devuelve `QComboBox`. Colabora mediante: `AsciiComboBox`, `combo.addItem`, `combo.setMaximumWidth`, `combo.setMinimumWidth`.

- **`SettingsView._section(form: QFormLayout, title: str, key: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L258)) · decoradores: `staticmethod`
  Colabora mediante: `AsciiSectionLabel`, `form.addRow`.

- **`SettingsView._help(text: str, name: str) -> QLabel`** ([código](../kernelft/ui/qt/views/settings_view.py#L262)) · decoradores: `staticmethod`
  Devuelve `QLabel`. Colabora mediante: `QLabel`, `label.setMaximumWidth`, `label.setObjectName`, `label.setProperty`, `label.setSizePolicy`, `label.setWordWrap`.

- **`SettingsView._dimension_field(spin: SquareDimensionSpinBox, key: str) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L272)) · decoradores: `staticmethod`
  Devuelve `QWidget`. Colabora mediante: `QHBoxLayout`, `QPushButton`, `QWidget`, `decrement.clicked.connect`, `decrement.setObjectName`, `decrement.setProperty`, `increment.clicked.connect`, `increment.setObjectName`, `increment.setProperty`, `layout.addStretch`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `row.setObjectName`, `row.setProperty`, `spin.setButtonSymbols`.

- **`SettingsView._actions(self, category: str, layout: QVBoxLayout) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L294))
  Colabora mediante: `AsciiActionButton`, `QGridLayout`, `QLabel`, `QWidget`, `apply.clicked.connect`, `apply.setProperty`, `cancel.clicked.connect`, `dict`, `error.hide`, `error.setObjectName`, `error.setProperty`, `error.setWordWrap`, `get`, `grid.addWidget`, `grid.setColumnStretch`, `grid.setContentsMargins`, `label.lower`, `layout.addStretch`, `layout.addWidget`, `restore.clicked.connect`, `restore.setToolTip`, `row.setProperty`, `setattr`.

- **`SettingsView._build_general_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L330))
  Actualiza estado: `self.gallery_format`, `self.remember_folders`, `self.startup_page`. Devuelve `QWidget`. Colabora mediante: `AsciiCheckBox`, `form.addRow`, `self._actions`, `self._combo`, `self._help`, `self._page`, `self._section`.

- **`SettingsView._build_appearance_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L357))
  Actualiza estado: `self.appearance_theme`. Devuelve `QWidget`. Colabora mediante: `THEMES.items`, `form.addRow`, `self._actions`, `self._combo`, `self._page`, `self._section`, `tuple`.

- **`SettingsView._build_zones_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L370))
  Actualiza estado: `self.zone_default`, `self.zone_grid_visible`, `self.zone_maximum`. Devuelve `QWidget`. Colabora mediante: `AsciiCheckBox`, `SquareDimensionSpinBox`, `form.addRow`, `self._actions`, `self._dimension_field`, `self._help`, `self._page`, `self._section`, `self.zone_default.setFixedWidth`, `self.zone_default.setObjectName`, `self.zone_default.setProperty`, `self.zone_default.setRange`, `self.zone_maximum.setFixedWidth`, `self.zone_maximum.setObjectName`, `self.zone_maximum.setProperty`, `self.zone_maximum.setRange`.

- **`SettingsView._build_filters_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L412))
  Actualiza estado: `self._filter_all_checks`, `self._filter_checks`, `self._filter_group_checks`, `self._filter_group_expanders`, `self._filter_group_hosts`, `self._filter_parameter_checks`, `self._filter_parameter_notices`, `self.filter_apply_all`, `self.filter_mode`, `self.filter_mode_stack`. Devuelve `QWidget`. Colabora mediante: `AsciiActionButton`, `AsciiCheckBox`, `QHBoxLayout`, `QLabel`, `QStackedWidget`, `QVBoxLayout`, `QWidget`, `all_check.toggled.connect`, `body_layout.addLayout`, `body_layout.addStretch`, `body_layout.addWidget`, `body_layout.setContentsMargins`, `body_layout.setSpacing`, `check.toggled.connect`, `expand.clicked.connect`, `expand.setFixedWidth`, `expand.setToolTip`, `group.lower`, `group_check.toggled.connect`, `group_row.addWidget`, `items_host.hide`, `items_layout.addWidget`, `items_layout.setContentsMargins`, `items_layout.setSpacing`, `layout.addWidget`, `layout.insertLayout`, `layout.insertWidget`, `mode_row.addStretch`, `mode_row.addWidget`, `name.lower`, `notice.setMinimumWidth`, `notice.setObjectName`, `notice.setProperty`, `notice.setWordWrap`, `parameters_check.setToolTip`, `parameters_check.toggled.connect`, `re.sub`, `self._actions`, `self._combo`, `self._help`, `self._page`, `self.filter_apply_all.setToolTip`, `self.filter_mode.currentIndexChanged.connect`, `self.filter_mode_stack.addWidget`, `self.filter_mode_stack.setObjectName`, `strip`.

- **`SettingsView._toggle_filter_group_expansion(host: QWidget, button: QPushButton) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L534)) · decoradores: `staticmethod`
  Colabora mediante: `button.setText`, `host.isVisible`, `host.setVisible`.

- **`SettingsView._set_filter_checks(self, mode: str, names: tuple[str, ...], checked: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L539))
  Actualiza estado: `self._filter_updating`. Colabora mediante: `check.setChecked`, `get`, `self._refresh_pending`, `self._sync_filter_groups`.

- **`SettingsView._toggle_filter_parameters(self, mode: str, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L552))
  Actualiza estado: `self._filter_updating`. Colabora mediante: `self._refresh_pending`, `self._sync_filter_parameter_notices`, `self.filter_apply_all.isChecked`, `setChecked`.

- **`SettingsView._sync_filter_parameter_notices(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L565))
  Colabora mediante: `isChecked`, `setToolTip`, `setVisible`.

- **`SettingsView._toggle_filter_item(self, mode: str, name: str, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L576))
  Colabora mediante: `self._set_filter_checks`, `self.filter_apply_all.isChecked`.

- **`SettingsView._toggle_filter_group(self, mode: str, group: str, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L585))
  Colabora mediante: `next`, `self._set_filter_checks`, `self.filter_apply_all.isChecked`.

- **`SettingsView._toggle_filter_all(self, mode: str, checked: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L594))
  Colabora mediante: `grouped_names`, `self._set_filter_checks`, `self.filter_apply_all.isChecked`.

- **`SettingsView._sync_filter_groups(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L601))
  Actualiza estado: `self._filter_updating`. Colabora mediante: `all_check.setChecked`, `all_check.set_label`, `check.isChecked`, `check.setChecked`, `check.set_label`, `isChecked`, `len`, `sum`, `values`.

- **`SettingsView._load_filters(self, settings: FilterSettings) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L619))
  Actualiza estado: `self._filter_updating`. Colabora mediante: `check.setChecked`, `items`, `self._sync_filter_groups`, `self._sync_filter_parameter_notices`, `set`, `setChecked`, `settings.disabled`, `settings.parameters_visible`.

- **`SettingsView._build_performance_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L632))
  Actualiza estado: `self.ai_threads`, `self.ai_tile_size`. Devuelve `QWidget`. Colabora mediante: `form.addRow`, `max`, `min`, `os.cpu_count`, `range`, `self._actions`, `self._combo`, `self._page`, `str`, `tuple`.

- **`SettingsView._build_ai_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L649))
  Actualiza estado: `self.ai_enabled`, `self.ai_provider`, `self.install_neural_edge`, `self.model_source_status`, `self.preferred_model`, `self.text_token_limit`, `self.use_managed_neural_edge`. Devuelve `QWidget`. Colabora mediante: `AsciiActionButton`, `AsciiCheckBox`, `QLabel`, `QLineEdit`, `QVBoxLayout`, `form.addRow`, `model_actions.addWidget`, `self._actions`, `self._combo`, `self._page`, `self.ai_enabled.setObjectName`, `self.ai_provider.setEnabled`, `self.ai_provider.setToolTip`, `self.install_neural_edge.clicked.connect`, `self.install_neural_edge.setEnabled`, `self.install_neural_edge.setMinimumWidth`, `self.install_neural_edge.setSizePolicy`, `self.model_source_status.setObjectName`, `self.model_source_status.setWordWrap`, `self.preferred_model.setObjectName`, `self.preferred_model.setPlaceholderText`, `self.preferred_model.setReadOnly`, `self.preferred_model.setToolTip`, `self.text_token_limit.setToolTip`, `self.use_managed_neural_edge.clicked.connect`, `self.use_managed_neural_edge.setEnabled`, `self.use_managed_neural_edge.setMinimumWidth`, `self.use_managed_neural_edge.setSizePolicy`.

- **`SettingsView._build_warnings_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L705))
  Actualiza estado: `self.hide_cpu_warning`, `self.hide_fidelity_warning`. Devuelve `QWidget`. Colabora mediante: `AsciiCheckBox`, `form.addRow`, `self._actions`, `self._page`, `self.hide_cpu_warning.setObjectName`, `self.hide_fidelity_warning.setObjectName`.

- **`SettingsView._refresh_model_source_status(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L719))
  Colabora mediante: `hasattr`, `self._draft_model_source.upper`, `self.model_source_status.setText`.

- **`SettingsView._choose_neural_edge_model(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L728))
  Colabora mediante: `Path`, `Path.cwd`, `QFileDialog.getOpenFileName`, `self.install_neural_edge_model`, `str`.

- **`SettingsView.install_neural_edge_model(self, model_path: Path, contract_path: Path | None=None) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L738))
  Queue validation/installation; True means accepted, not yet installed. Devuelve `bool`. Colabora mediante: `self._show_error`, `self.model_jobs.request`.

- **`SettingsView._use_managed_default(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L752))
  Colabora mediante: `self._show_error`, `self.model_jobs.request`.

- **`SettingsView._model_installed(self, source: str, installed: object) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L759))
  Actualiza estado: `self._draft_model_sha256`, `self._draft_model_source`. Colabora mediante: `self._refresh_model_source_status`, `self._refresh_pending`, `self._show_error`, `self.ai_enabled.setChecked`, `self.feedback_requested.emit`, `self.preferred_model.setText`.

- **`SettingsView._model_install_failed(self, error: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L769))
  Colabora mediante: `error.upper`, `self._show_error`, `self.feedback_requested.emit`.

- **`SettingsView._model_install_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L773))
  Colabora mediante: `self._refresh_pending`, `self.ai_enabled.setEnabled`, `self.install_neural_edge.setEnabled`, `self.preferred_model.setEnabled`, `self.use_managed_neural_edge.setEnabled`.

- **`SettingsView.closeEvent(self, event) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L780))
  Colabora mediante: `closeEvent`, `self.model_jobs.close`, `super`.

- **`SettingsView._build_reset_page(self) -> QWidget`** ([código](../kernelft/ui/qt/views/settings_view.py#L784))
  Actualiza estado: `self.reset_error`. Devuelve `QWidget`. Colabora mediante: `AsciiActionButton`, `QLabel`, `layout.addStretch`, `layout.addWidget`, `reset.clicked.connect`, `reset.setProperty`, `self._page`, `self.reset_error.hide`, `self.reset_error.setObjectName`, `self.reset_error.setProperty`, `warning.setMaximumWidth`, `warning.setObjectName`, `warning.setProperty`, `warning.setWordWrap`.

- **`SettingsView._connect_draft_controls(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L809))
  Colabora mediante: `control.currentIndexChanged.connect`, `control.textChanged.connect`, `control.toggled.connect`, `control.valueChanged.connect`, `isinstance`, `self.appearance_theme.currentIndexChanged.connect`.

- **`SettingsView._configure_focus_order(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L829))
  Colabora mediante: `QWidget.setTabOrder`, `chains.items`, `filter_controls.append`, `filter_controls.extend`, `tuple`, `zip`.

- **`SettingsView.set_category(self, category: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L856))
  Actualiza estado: `self._current_category`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `button.setProperty`, `button.style`, `polish`, `self._category_buttons.items`, `self.stack.setCurrentWidget`, `unpolish`.

- **`SettingsView._set_combo(combo: QComboBox, value: object) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L867)) · decoradores: `staticmethod`
  Colabora mediante: `combo.addItem`, `combo.findData`, `combo.objectName`, `combo.setCurrentIndex`, `isinstance`, `max`.

- **`SettingsView._load_all(self, settings: AppSettings) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L874))
  Actualiza estado: `self._draft_model_sha256`, `self._draft_model_source`, `self._loading`. Colabora mediante: `self._load_filters`, `self._refresh_model_source_status`, `self._refresh_pending`, `self._set_combo`, `self.ai_enabled.setChecked`, `self.hide_cpu_warning.setChecked`, `self.hide_fidelity_warning.setChecked`, `self.model_jobs.invalidate`, `self.preferred_model.setText`, `self.remember_folders.setChecked`, `self.zone_default.setValue`, `self.zone_grid_visible.setChecked`, `self.zone_maximum.setValue`.

- **`SettingsView._load_category(self, category: str, value: object) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L901))
  Actualiza estado: `self._draft_model_sha256`, `self._draft_model_source`, `self._loading`. Colabora mediante: `isinstance`, `self._load_filters`, `self._refresh_model_source_status`, `self._refresh_pending`, `self._set_combo`, `self.ai_enabled.setChecked`, `self.hide_cpu_warning.setChecked`, `self.hide_fidelity_warning.setChecked`, `self.model_jobs.invalidate`, `self.preferred_model.setText`, `self.remember_folders.setChecked`, `self.zone_default.setValue`, `self.zone_grid_visible.setChecked`, `self.zone_maximum.setValue`.

- **`SettingsView.begin_session(self, settings: AppSettings) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L936))
  Actualiza estado: `self._committed`. Colabora mediante: `self._load_all`.

- **`SettingsView.reload(self, settings: AppSettings) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L940))
  Colabora mediante: `self.begin_session`.

- **`SettingsView._value_for(self, category: str) -> object`** ([código](../kernelft/ui/qt/views/settings_view.py#L943))
  Puede lanzar explícitamente: `ValueError`. Devuelve `object`. Colabora mediante: `AiSettings`, `FilterSettings`, `GeneralSettings`, `PerformanceSettings`, `ValueError`, `WarningSettings`, `check.isChecked`, `int`, `isChecked`, `items`, `replace`, `self._committed.filters.disabled`, `self._value_for_unvalidated_zones`, `self.ai_enabled.isChecked`, `self.ai_provider.currentData`, `self.ai_threads.currentData`, `self.ai_tile_size.currentData`, `self.appearance_theme.currentData`, `self.gallery_format.currentData`, `self.hide_cpu_warning.isChecked`, `self.hide_fidelity_warning.isChecked`, `self.preferred_model.text`, `self.remember_folders.isChecked`, `self.startup_page.currentData`, `self.text_token_limit.currentData`, `self.zone_default.value`, `self.zone_maximum.value`, `str`, `strip`, `tuple`.

- **`SettingsView._draft_settings(self) -> AppSettings`** ([código](../kernelft/ui/qt/views/settings_view.py#L994))
  Devuelve `AppSettings`. Colabora mediante: `AppSettings`, `dict`, `self._value_for`.

- **`SettingsView._difference_count(first: object, second: object) -> int`** ([código](../kernelft/ui/qt/views/settings_view.py#L1009)) · decoradores: `staticmethod`
  Devuelve `int`. Colabora mediante: `fields`, `getattr`, `sum`.

- **`SettingsView._pending_snapshot(self) -> tuple[int, bool]`** ([código](../kernelft/ui/qt/views/settings_view.py#L1015))
  Devuelve `tuple[int, bool]`. Colabora mediante: `getattr`, `self._difference_count`, `self._value_for`, `self._value_for_unvalidated_zones`.

- **`SettingsView._value_for_unvalidated_zones(self) -> ZoneSettings`** ([código](../kernelft/ui/qt/views/settings_view.py#L1028))
  Devuelve `ZoneSettings`. Colabora mediante: `ZoneSettings`, `self.zone_default.value`, `self.zone_grid_visible.isChecked`, `self.zone_maximum.value`.

- **`SettingsView._draft_changed(self, *_args: object) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1035))
  Colabora mediante: `self._refresh_pending`.

- **`SettingsView._refresh_pending(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1039))
  Actualiza estado: `self._draft_valid`, `self._pending_count`. Colabora mediante: `apply.setEnabled`, `cancel.setEnabled`, `self._action_buttons.values`, `self._pending_snapshot`, `self._show_error`, `self.pending_changed.emit`.

- **`SettingsView._show_error(self, category: str, error: str | None=None) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1051))
  Colabora mediante: `bool`, `getattr`, `label.setText`, `label.setVisible`.

- **`SettingsView.apply_draft(self) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L1056))
  Devuelve `bool`. Colabora mediante: `self._apply`.

- **`SettingsView._apply(self, category: str) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L1059))
  Actualiza estado: `self._committed`. Devuelve `bool`. Colabora mediante: `self._draft_settings`, `self._refresh_pending`, `self._show_error`, `self.category_applied.emit`, `self.feedback_requested.emit`, `self.service.apply`, `str`.

- **`SettingsView._cancel(self, _category: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1081))
  Colabora mediante: `self._load_all`, `self.feedback_requested.emit`, `self.theme_cancelled.emit`.

- **`SettingsView.discard_draft(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1088))
  Colabora mediante: `self._cancel`.

- **`SettingsView._restore_draft(self, category: str) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1091))
  Colabora mediante: `AppSettings`, `dict`, `getattr`, `self._load_category`, `self.feedback_requested.emit`, `self.theme_preview_requested.emit`.

- **`SettingsView._preview_theme(self, _index: int) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1099))
  Colabora mediante: `isinstance`, `self.appearance_theme.currentData`, `self.theme_preview_requested.emit`.

- **`SettingsView.ask_pending_exit(self) -> str | None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1106))
  Devuelve `str | None`. Colabora mediante: `SettingsDecisionDialog`, `dialog.exec`.

- **`SettingsView.confirm_leave(self) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L1116))
  Devuelve `bool`. Colabora mediante: `self.apply_draft`, `self.ask_pending_exit`, `self.discard_draft`.

- **`SettingsView.ask_reset_all(self) -> bool`** ([código](../kernelft/ui/qt/views/settings_view.py#L1127))
  Devuelve `bool`. Colabora mediante: `SettingsDecisionDialog`, `dialog.exec`.

- **`SettingsView._reset_all(self) -> None`** ([código](../kernelft/ui/qt/views/settings_view.py#L1137))
  Colabora mediante: `self.all_reset.emit`, `self.ask_reset_all`, `self.feedback_requested.emit`, `self.reload`, `self.reset_error.hide`, `self.reset_error.setText`, `self.reset_error.show`, `self.service.reset_all`, `str`.

<a id="archivo-kernelft-ui-qt-views-updates-dialog-py"></a>

## `kernelft/ui/qt/views/updates_dialog.py`

[Archivo](../kernelft/ui/qt/views/updates_dialog.py) · import: `kernelft.ui.qt.views.updates_dialog`.

Offline, versioned changelog for owner-distributed releases.

Datos/constantes del módulo: `_RELEASE_HEADER`.

Dependencias internas: `kernelft`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/infrastructure/release_diagnostics.py`, `kernelft/ui/qt/shell/navigation.py`, `tests/fuzz/test_fuzz_inputs.py`, `tests/test_qt_updates.py`.

- **`_release_sections(changelog: str) -> list[tuple[str, str, str]]`** ([código](../kernelft/ui/qt/views/updates_dialog.py#L22))
  Return newest-first (version, summary, markdown) release sections. Devuelve `list[tuple[str, str, str]]`. Colabora mediante: `_RELEASE_HEADER.finditer`, `enumerate`, `len`, `list`, `match.end`, `match.groups`, `sections.append`, `start`, `strip`.

#### Clase `UpdatesDialog`

Base(s): `QDialog`. [Código](../kernelft/ui/qt/views/updates_dialog.py#L34).

- **`UpdatesDialog.__init__(self, parent=None)`** ([código](../kernelft/ui/qt/views/updates_dialog.py#L35))
  Actualiza estado: `self.cancel`, `self.check_updates`, `self.notes`, `self.releases`, `self.status`, `self.version_buttons`. Colabora mediante: `AsciiActionButton`, `AsciiPanel`, `Path`, `QHBoxLayout`, `QLabel`, `QPushButton`, `QTextBrowser`, `QVBoxLayout`, `__init__`, `_release_sections`, `button.clicked.connect`, `button.setObjectName`, `button.setProperty`, `button.setToolTip`, `changes.body_layout.addWidget`, `content.addWidget`, `content.setSpacing`, `read_text`, `root.addLayout`, `root.addWidget`, `self.cancel.clicked.connect`, `self.check_updates.clicked.connect`, `self.notes.setObjectName`, `self.notes.setOpenExternalLinks`, `self.resize`, `self.select_version`, `self.setMinimumSize`, `self.setWindowTitle`, `self.status.setWordWrap`, `super`, `version.replace`, `versions.body_layout.addStretch`, `versions.body_layout.addWidget`, `versions.body_layout.setContentsMargins`, `versions.body_layout.setSpacing`, `versions.setFixedWidth`, `versions.setSizePolicy`.

- **`UpdatesDialog._open_latest_release(self) -> None`** ([código](../kernelft/ui/qt/views/updates_dialog.py#L96))
  Colabora mediante: `Path`, `QDesktopServices.openUrl`, `QUrl`, `config_path.read_text`, `json.loads`, `self.status.setText`.

- **`UpdatesDialog.select_version(self, version: str) -> None`** ([código](../kernelft/ui/qt/views/updates_dialog.py#L113))
  Colabora mediante: `button.setProperty`, `button.setText`, `button.style`, `polish`, `self.notes.setMarkdown`, `self.notes.verticalScrollBar`, `self.version_buttons.items`, `setValue`, `unpolish`.

<a id="archivo-kernelft-ui-qt-views-zone-editor-py"></a>

## `kernelft/ui/qt/views/zone_editor.py`

[Archivo](../kernelft/ui/qt/views/zone_editor.py) · import: `kernelft.ui.qt.views.zone_editor`.

Native Qt Zone Select controls for the shared selection drafts.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.controllers`, `kernelft.ui.qt.widgets`.

Consumido directamente por: `kernelft/ui/qt/views/__init__.py`, `kernelft/ui/qt/views/editor_inspector.py`.

#### Clase `ZoneEditorPane`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/views/zone_editor.py#L21).

Compact zone controls; image mapping and processing stay outside the view.

- **`ZoneEditorPane.__init__(self, controller: QtDocumentController, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L38))
  Actualiza estado: `self._busy`, `self._document_available`, `self._grid_visible`, `self._save_available`, `self.all_button`, `self.apply_button`, `self.apply_save_button`, `self.clear_button`, `self.custom_grid`, `self.error_label`, `self.filter_controls`, `self.grid_button`, `self.invert_button`, `self.kernel_button`, `self.mode_buttons`, `self.selection_status`, `self.set_custom_button`. Colabora mediante: `AsciiActionButton`, `AsciiFilterControls`, `AsciiSectionLabel`, `QGridLayout`, `QHBoxLayout`, `QLabel`, `QSpinBox`, `QVBoxLayout`, `QWidget`, `__init__`, `action_layout.addWidget`, `action_layout.setColumnStretch`, `action_layout.setContentsMargins`, `action_layout.setHorizontalSpacing`, `action_layout.setVerticalSpacing`, `button.clicked.connect`, `button.setProperty`, `button.setSizePolicy`, `commit_layout.addWidget`, `commit_layout.setColumnStretch`, `commit_layout.setContentsMargins`, `commit_layout.setVerticalSpacing`, `controller.enabled_filter_specs`, `controller.parameters_visible`, `controller.selected_filter_for`, `custom_label.setMinimumWidth`, `custom_label.setProperty`, `custom_layout.addStretch`, `custom_layout.addWidget`, `custom_layout.setContentsMargins`, `custom_layout.setSpacing`, `enumerate`, `filter_section.rule.setMinimumWidth`, `help_label.setObjectName`, `help_label.setProperty`, `help_label.setWordWrap`, `max`, `mode_layout.addWidget`, `mode_layout.setColumnStretch`, `mode_layout.setContentsMargins`, `mode_layout.setHorizontalSpacing`, `mode_layout.setVerticalSpacing`, `navigation.setObjectName`, `navigation_layout.addWidget`, `navigation_layout.setContentsMargins`, `navigation_layout.setSpacing`, `range`, `root.addStretch`, `root.addWidget`, `root.setContentsMargins`, `root.setSpacing`, `self._sync_enabled`, `self.all_button.clicked.connect`, `self.apply_button.clicked.connect`, `self.apply_button.setProperty`, `self.apply_save_button.clicked.connect`, `self.clear_button.clicked.connect`, `self.custom_grid.setButtonSymbols`, `self.custom_grid.setFixedWidth`, `self.custom_grid.setObjectName`, `self.custom_grid.setProperty`, `self.custom_grid.setRange`, `self.custom_grid.setValue`, `self.error_label.hide`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.filter_controls.filter_changed.connect`, `self.filter_controls.parameter_changed.connect`, `self.filter_controls.reset_requested.connect`, `self.grid_button.clicked.connect`, `self.grid_button.setProperty`, `self.grid_button.setToolTip`, `self.invert_button.clicked.connect`, `self.kernel_button.clicked.connect`, `self.kernel_button.setMinimumHeight`, `self.kernel_button.setProperty`, `self.kernel_button.setSizePolicy`, `self.selection_status.setObjectName`, `self.selection_status.setProperty`, `self.selection_status.setWordWrap`, `self.setMinimumWidth`, `self.setObjectName`, `self.setProperty`, `self.setSizePolicy`, `self.set_custom_button.clicked.connect`, `self.sync_from_controller`, `super`.

- **`ZoneEditorPane.set_custom_grid_policy(self, maximum: int, current: int) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L188))
  Preserve an oversized active draft; enforce the new ceiling on its next change. Colabora mediante: `QSignalBlocker`, `int`, `max`, `self.custom_grid.setRange`, `self.custom_grid.setValue`.

- **`ZoneEditorPane.settle_custom_grid_policy(self, maximum: int) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L196))
  Colabora mediante: `int`, `self.custom_grid.setMaximum`, `self.custom_grid.value`.

- **`ZoneEditorPane.set_grid_visible(self, visible: bool, *, emit: bool=False) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L200))
  Actualiza estado: `self._grid_visible`. Colabora mediante: `bool`, `polish`, `self.grid_button.setProperty`, `self.grid_button.style`, `self.grid_visibility_changed.emit`, `unpolish`.

- **`ZoneEditorPane._emit_custom_size(self) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L208))
  Colabora mediante: `int`, `self.custom_grid.value`, `self.custom_size_requested.emit`.

- **`ZoneEditorPane._toggle_grid(self) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L211))
  Actualiza estado: `self._grid_visible`. Colabora mediante: `polish`, `self.grid_button.setProperty`, `self.grid_button.style`, `self.grid_visibility_changed.emit`, `unpolish`.

- **`ZoneEditorPane.grid_visible(self) -> bool`** ([código](../kernelft/ui/qt/views/zone_editor.py#L219)) · decoradores: `property`
  Devuelve `bool`.

- **`ZoneEditorPane.set_mode_state(self, mode: str) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L222))
  Colabora mediante: `button.setProperty`, `button.style`, `polish`, `self.mode_buttons.items`, `unpolish`.

- **`ZoneEditorPane.sync_selection(self, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L228))
  Colabora mediante: `controller.zone_mode.upper`, `controller.zone_selection_count`, `self.clear_error`, `self.selection_status.setText`, `self.set_mode_state`.

- **`ZoneEditorPane.sync_from_controller(self, controller: QtDocumentController) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L236))
  Colabora mediante: `QSignalBlocker`, `controller.selected_filter_for`, `self.custom_grid.setValue`, `self.filter_controls.set_selected`, `self.filter_controls.sync_current`, `self.sync_selection`.

- **`ZoneEditorPane.set_document_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L244))
  Actualiza estado: `self._document_available`. Colabora mediante: `self._sync_enabled`.

- **`ZoneEditorPane.set_busy(self, busy: bool) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L248))
  Actualiza estado: `self._busy`. Colabora mediante: `self._sync_enabled`.

- **`ZoneEditorPane.set_save_available(self, available: bool) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L252))
  Actualiza estado: `self._save_available`. Colabora mediante: `bool`, `self._sync_enabled`.

- **`ZoneEditorPane._sync_enabled(self) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L256))
  Colabora mediante: `self.all_button.setEnabled`, `self.apply_button.setEnabled`, `self.apply_save_button.setEnabled`, `self.clear_button.setEnabled`, `self.custom_grid.setEnabled`, `self.filter_controls.selector.count`, `self.filter_controls.setEnabled`, `self.grid_button.setEnabled`, `self.invert_button.setEnabled`, `self.kernel_button.setEnabled`, `self.set_custom_button.setEnabled`.

- **`ZoneEditorPane.show_error(self, text: str) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L269))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`.

- **`ZoneEditorPane.clear_error(self) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L273))
  Colabora mediante: `self.filter_controls.set_error`, `self.show_error`.

#### Clase `ZoneEditorScroll`

Base(s): `QScrollArea`. [Código](../kernelft/ui/qt/views/zone_editor.py#L278).

Frameless technical scroll wrapper for the zone controls.

- **`ZoneEditorScroll.__init__(self, pane: ZoneEditorPane, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/views/zone_editor.py#L281))
  Colabora mediante: `__init__`, `self.horizontalScrollBarPolicy`, `self.setFrameStyle`, `self.setHorizontalScrollBarPolicy`, `self.setObjectName`, `self.setProperty`, `self.setWidget`, `self.setWidgetResizable`, `super`.

<a id="archivo-kernelft-ui-qt-visual-system-py"></a>

## `kernelft/ui/qt/visual_system.py`

[Archivo](../kernelft/ui/qt/visual_system.py) · import: `kernelft.ui.qt.visual_system`.

Reusable Qt primitives for KernelFT's ASCII/TUI visual language.

Datos/constantes del módulo: `__all__`.

Consumido directamente por: `kernelft/ui/qt/__init__.py`, `kernelft/ui/qt/ascii_frame.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/layout.py`, `kernelft/ui/qt/views/docs_view.py`, `kernelft/ui/qt/views/editor_inspector.py`, `kernelft/ui/qt/views/gallery_view.py`, `kernelft/ui/qt/views/kernel_editor.py`, `kernelft/ui/qt/views/neural_edge_view.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `kernelft/ui/qt/views/save_dialog.py`, `kernelft/ui/qt/views/settings_view.py`, `kernelft/ui/qt/views/updates_dialog.py`, `kernelft/ui/qt/widgets/ascii_parameter_controls.py`, `tests/test_neural_edge.py`, `tests/test_qt_shell.py`.

#### Clase `AsciiComboBox`

Base(s): `QComboBox`. [Código](../kernelft/ui/qt/visual_system.py#L23).

One non-native popup and caret contract for every application selector.

- **`AsciiComboBox.__init__(self, *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L26))
  Colabora mediante: `QListView`, `__init__`, `popup.setAutoFillBackground`, `popup.setObjectName`, `popup.setProperty`, `popup.setSpacing`, `popup.setTextElideMode`, `popup.setUniformItemSizes`, `self.setMaxVisibleItems`, `self.setObjectName`, `self.setProperty`, `self.setView`, `super`.

- **`AsciiComboBox.paintEvent(self, event: QPaintEvent) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L45))
  Colabora mediante: `QPainter`, `adjusted`, `color`, `paintEvent`, `painter.drawText`, `painter.setFont`, `painter.setPen`, `self.font`, `self.foregroundRole`, `self.palette`, `self.rect`, `super`.

- **`AsciiComboBox.showPopup(self) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L56))
  Colabora mediante: `QApplication.instance`, `all`, `application.property`, `name.title`, `self.view`, `setStyleSheet`, `showPopup`, `str`, `super`, `values.values`.

#### Clase `AsciiRule`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/visual_system.py#L84).

A responsive run of terminal dashes used to join header content.

- **`AsciiRule.__init__(self, *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L87))
  Actualiza estado: `self._line_color`. Colabora mediante: `QColor`, `__init__`, `self.setFixedHeight`, `self.setMinimumWidth`, `self.setObjectName`, `self.setProperty`, `self.setSizePolicy`, `super`.

- **`AsciiRule.lineColor(self) -> QColor`** ([código](../kernelft/ui/qt/visual_system.py#L97)) · decoradores: `Property(QColor)`
  Devuelve `QColor`. Colabora mediante: `Property`.

- **`AsciiRule.lineColor(self, color: QColor) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L101)) · decoradores: `lineColor.setter`
  Actualiza estado: `self._line_color`. Colabora mediante: `QColor`, `self.update`.

- **`AsciiRule.paintEvent(self, event: QPaintEvent) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L105))
  Colabora mediante: `QPainter`, `max`, `metrics.ascent`, `metrics.descent`, `metrics.horizontalAdvance`, `paintEvent`, `painter.drawText`, `painter.fontMetrics`, `painter.setFont`, `painter.setPen`, `self.font`, `self.height`, `self.width`, `super`.

#### Clase `AsciiPanel`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/visual_system.py#L117).

A real Qt container with one continuous, title-integrated TUI border.

- **`AsciiPanel.__init__(self, title: str='', *, object_name: str, body_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L120))
  Actualiza estado: `self._panel_background_color`, `self._panel_layout`, `self._structure_color`, `self._title`, `self._title_color`, `self.body`, `self.body_layout`. Colabora mediante: `QColor`, `QVBoxLayout`, `QWidget`, `__init__`, `self._panel_layout.addWidget`, `self._panel_layout.setSpacing`, `self._sync_panel_margins`, `self.body.setAttribute`, `self.body.setObjectName`, `self.body.setProperty`, `self.body.setSizePolicy`, `self.body_layout.setContentsMargins`, `self.body_layout.setSpacing`, `self.setAccessibleName`, `self.setAttribute`, `self.setObjectName`, `self.setProperty`, `super`.

- **`AsciiPanel.title(self) -> str`** ([código](../kernelft/ui/qt/visual_system.py#L154)) · decoradores: `property`
  Devuelve `str`.

- **`AsciiPanel.set_title(self, title: str) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L157))
  Actualiza estado: `self._title`. Colabora mediante: `self.setAccessibleName`, `self.update`, `str`.

- **`AsciiPanel._sync_panel_margins(self) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L162))
  Colabora mediante: `max`, `metrics.height`, `metrics.horizontalAdvance`, `self._panel_layout.setContentsMargins`, `self.fontMetrics`.

- **`AsciiPanel.structureColor(self) -> QColor`** ([código](../kernelft/ui/qt/visual_system.py#L169)) · decoradores: `Property(QColor)`
  Devuelve `QColor`. Colabora mediante: `Property`.

- **`AsciiPanel.structureColor(self, color: QColor) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L173)) · decoradores: `structureColor.setter`
  Actualiza estado: `self._structure_color`. Colabora mediante: `QColor`, `self.update`.

- **`AsciiPanel.titleColor(self) -> QColor`** ([código](../kernelft/ui/qt/visual_system.py#L178)) · decoradores: `Property(QColor)`
  Devuelve `QColor`. Colabora mediante: `Property`.

- **`AsciiPanel.titleColor(self, color: QColor) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L182)) · decoradores: `titleColor.setter`
  Actualiza estado: `self._title_color`. Colabora mediante: `QColor`, `self.update`.

- **`AsciiPanel.panelBackgroundColor(self) -> QColor`** ([código](../kernelft/ui/qt/visual_system.py#L187)) · decoradores: `Property(QColor)`
  Devuelve `QColor`. Colabora mediante: `Property`.

- **`AsciiPanel.panelBackgroundColor(self, color: QColor) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L191)) · decoradores: `panelBackgroundColor.setter`
  Actualiza estado: `self._panel_background_color`. Colabora mediante: `QColor`, `self.update`.

- **`AsciiPanel.paintEvent(self, event: QPaintEvent) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L195))
  Colabora mediante: `QFont`, `QPainter`, `QPen`, `lead.rstrip`, `max`, `metrics.ascent`, `metrics.descent`, `metrics.height`, `metrics.horizontalAdvance`, `min`, `paintEvent`, `painter.drawLine`, `painter.drawText`, `painter.fillRect`, `painter.fontMetrics`, `painter.setFont`, `painter.setPen`, `painter.setRenderHint`, `pen.setCosmetic`, `pen.setWidth`, `self.font`, `self.height`, `self.width`, `super`, `title_font.setBold`.

#### Clase `AsciiHeaderBar`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/visual_system.py#L255).

Compact terminal header with a rule joining context and clock.

- **`AsciiHeaderBar.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L258))
  Actualiza estado: `self._clock_timer`, `self.clock_label`. Colabora mediante: `AsciiRule`, `QHBoxLayout`, `QLabel`, `QTimer`, `__init__`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `mark.setObjectName`, `self._clock_timer.start`, `self._clock_timer.timeout.connect`, `self._update_clock`, `self.clock_label.setAlignment`, `self.clock_label.setObjectName`, `self.setObjectName`, `self.setProperty`, `subtitle.setObjectName`, `super`, `title.setObjectName`.

- **`AsciiHeaderBar._update_clock(self) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L289))
  Colabora mediante: `astimezone`, `datetime.now`, `self.clock_label.setText`, `strftime`.

#### Clase `AsciiNavList`

Base(s): `AsciiPanel`. [Código](../kernelft/ui/qt/visual_system.py#L294).

One framed navigation list with uniform, terminal-style rows.

- **`AsciiNavList.__init__(self, items: Iterable[tuple[str, str]], *, active_key: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L297))
  Actualiza estado: `self.buttons`. Colabora mediante: `QPushButton`, `__init__`, `button.setFocusPolicy`, `button.setObjectName`, `button.setProperty`, `button.setSizePolicy`, `self.body_layout.addWidget`, `self.body_layout.setContentsMargins`, `self.body_layout.setSpacing`, `self.setSizePolicy`, `super`.

#### Clase `AsciiSelect`

Base(s): `AsciiPanel`. [Código](../kernelft/ui/qt/visual_system.py#L327).

A terminal field with a consistently styled, non-native popup list.

- **`AsciiSelect.__init__(self, title: str, items: Iterable[tuple[str, str]], *, current_key: str, object_name: str, combo_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L330))
  Actualiza estado: `self.combo`. Colabora mediante: `AsciiComboBox`, `QHBoxLayout`, `QWidget`, `__init__`, `row.setProperty`, `row_layout.addWidget`, `row_layout.setContentsMargins`, `row_layout.setSpacing`, `self.body_layout.addWidget`, `self.body_layout.setContentsMargins`, `self.combo.addItem`, `self.combo.findData`, `self.combo.setCurrentIndex`, `self.setSizePolicy`, `super`.

#### Clase `AsciiShortcutBlock`

Base(s): `AsciiPanel`. [Código](../kernelft/ui/qt/visual_system.py#L364).

A consistently aligned terminal shortcut legend.

- **`AsciiShortcutBlock.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L367))
  Colabora mediante: `QLabel`, `__init__`, `enumerate`, `label.setObjectName`, `label.setProperty`, `self.body_layout.addWidget`, `self.body_layout.setContentsMargins`, `self.body_layout.setSpacing`, `self.setSizePolicy`, `super`.

#### Clase `AsciiStatusBar`

Base(s): `AsciiPanel`. [Código](../kernelft/ui/qt/visual_system.py#L387).

A two-line footer with continuous status, history, and actions.

- **`AsciiStatusBar.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/visual_system.py#L393))
  Actualiza estado: `self.redo_button`, `self.shortcuts_label`, `self.status_label`, `self.undo_button`. Colabora mediante: `QHBoxLayout`, `QLabel`, `QPushButton`, `QWidget`, `__init__`, `context.setMinimumWidth`, `context.setObjectName`, `context.setSizePolicy`, `horizontalAdvance`, `self.body_layout.addWidget`, `self.body_layout.setContentsMargins`, `self.body_layout.setSpacing`, `self.redo_button.clicked.connect`, `self.redo_button.fontMetrics`, `self.redo_button.setMinimumWidth`, `self.redo_button.setObjectName`, `self.redo_button.setProperty`, `self.redo_button.setSizePolicy`, `self.redo_button.text`, `self.setSizePolicy`, `self.status_label.setObjectName`, `self.undo_button.clicked.connect`, `self.undo_button.fontMetrics`, `self.undo_button.setMinimumWidth`, `self.undo_button.setObjectName`, `self.undo_button.setProperty`, `self.undo_button.setSizePolicy`, `self.undo_button.text`, `shortcuts.setObjectName`, `shortcuts.setWordWrap`, `status_layout.addWidget`, `status_layout.setContentsMargins`, `status_layout.setSpacing`, `status_row.setProperty`, `super`.

<a id="archivo-kernelft-ui-qt-widgets---init---py"></a>

## `kernelft/ui/qt/widgets/__init__.py`

[Archivo](../kernelft/ui/qt/widgets/__init__.py) · import: `kernelft.ui.qt.widgets`.

Reusable native Qt widgets for the KernelFT frontend.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.ui.qt.widgets.ascii_controls`, `kernelft.ui.qt.widgets.ascii_parameter_controls`, `kernelft.ui.qt.widgets.raster_image_view`.

Consumido directamente por: `kernelft/ui/qt/__init__.py`, `kernelft/ui/qt/shell/layout.py`, `kernelft/ui/qt/views/docs_view.py`, `kernelft/ui/qt/views/editor_inspector.py`, `kernelft/ui/qt/views/editor_preview.py`, `kernelft/ui/qt/views/gallery_view.py`, `kernelft/ui/qt/views/kernel_editor.py`, `kernelft/ui/qt/views/neural_edge_view.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `kernelft/ui/qt/views/save_dialog.py`, `kernelft/ui/qt/views/settings_view.py`, `kernelft/ui/qt/views/updates_dialog.py`, `kernelft/ui/qt/views/zone_editor.py`, `tests/test_qt_editor_controls.py`, `tests/test_qt_phase3_regressions.py`, `tests/test_qt_raster_image_view.py`, `tests/test_qt_scharr_workflow.py`, `tests/test_qt_shell.py`, `tests/test_qt_undo_redo.py`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-kernelft-ui-qt-widgets-ascii-controls-py"></a>

## `kernelft/ui/qt/widgets/ascii_controls.py`

[Archivo](../kernelft/ui/qt/widgets/ascii_controls.py) · import: `kernelft.ui.qt.widgets.ascii_controls`.

Real Qt controls styled through the KernelFT ASCII design contract.

Datos/constantes del módulo: `__all__`.

Consumido directamente por: `kernelft/ui/qt/widgets/__init__.py`, `kernelft/ui/qt/widgets/ascii_parameter_controls.py`.

#### Clase `AsciiActionButton`

Base(s): `QPushButton`. [Código](../kernelft/ui/qt/widgets/ascii_controls.py#L10).

A keyboard-focusable action using the shared terminal syntax.

- **`AsciiActionButton.__init__(self, label: str, *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L13))
  Colabora mediante: `__init__`, `self.setObjectName`, `self.setProperty`, `super`.

#### Clase `AsciiCheckBox`

Base(s): `QPushButton`. [Código](../kernelft/ui/qt/widgets/ascii_controls.py#L25).

A full-row checkbox whose visible state follows the shared ASCII grammar.

- **`AsciiCheckBox.__init__(self, label: str, *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L28))
  Actualiza estado: `self._label`. Colabora mediante: `__init__`, `self._sync_text`, `self.isChecked`, `self.setCheckable`, `self.setMinimumWidth`, `self.setObjectName`, `self.setProperty`, `self.setSizePolicy`, `self.toggled.connect`, `super`.

- **`AsciiCheckBox._sync_text(self, checked: bool) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L45))
  Colabora mediante: `self.setText`.

- **`AsciiCheckBox.set_label(self, label: str) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L48))
  Actualiza estado: `self._label`. Colabora mediante: `self._sync_text`, `self.isChecked`.

- **`AsciiCheckBox.minimumSizeHint(self) -> QSize`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L52))
  Devuelve `QSize`. Colabora mediante: `QSize`, `hint.height`, `minimumSizeHint`, `super`.

#### Clase `AsciiElidedLabel`

Base(s): `QLabel`. [Código](../kernelft/ui/qt/widgets/ascii_controls.py#L57).

A compact terminal value that keeps its full text as source of truth.

- **`AsciiElidedLabel.__init__(self, text: str='', *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L60))
  Actualiza estado: `self._full_text`. Colabora mediante: `__init__`, `self._update_visible_text`, `self.setObjectName`, `self.setProperty`, `self.setSizePolicy`, `super`.

- **`AsciiElidedLabel.full_text(self) -> str`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L75)) · decoradores: `property`
  Devuelve `str`.

- **`AsciiElidedLabel.set_full_text(self, text: str) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L78))
  Actualiza estado: `self._full_text`. Colabora mediante: `self._update_visible_text`.

- **`AsciiElidedLabel._update_visible_text(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L82))
  Colabora mediante: `elidedText`, `max`, `self.contentsRect`, `self.fontMetrics`, `setText`, `super`, `width`.

- **`AsciiElidedLabel.resizeEvent(self, event: QResizeEvent) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_controls.py#L91))
  Colabora mediante: `resizeEvent`, `self._update_visible_text`, `super`.

<a id="archivo-kernelft-ui-qt-widgets-ascii-parameter-controls-py"></a>

## `kernelft/ui/qt/widgets/ascii_parameter_controls.py`

[Archivo](../kernelft/ui/qt/widgets/ascii_parameter_controls.py) · import: `kernelft.ui.qt.widgets.ascii_parameter_controls`.

Reusable real Qt inputs expressed in KernelFT's compact ASCII grammar.

Datos/constantes del módulo: `_PARAMETER_LABEL_WIDTH`, `_PARAMETER_ROW_TOP_BOTTOM`, `_PARAMETER_ROW_RIGHT`, `ParameterControl`, `__all__`.

Dependencias internas: `kernelft.domain.adjustments`, `kernelft.domain.filter_catalog`, `kernelft.domain.filters`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets.ascii_controls`.

Consumido directamente por: `kernelft/ui/qt/widgets/__init__.py`.

- **`_object_key(value: str) -> str`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L36))
  Devuelve `str`. Colabora mediante: `re.sub`, `strip`, `value.lower`.

- **`_decimals(step: float) -> int`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L40))
  Devuelve `int`. Colabora mediante: `Decimal`, `as_tuple`, `max`, `min`, `str`.

#### Clase `AsciiSectionLabel`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L45).

An internal section heading joined to the same dash grammar as panels.

- **`AsciiSectionLabel.__init__(self, title: str, *, object_name: str, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L48))
  Actualiza estado: `self.rule`. Colabora mediante: `AsciiRule`, `QHBoxLayout`, `QLabel`, `__init__`, `label.setProperty`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `self.setObjectName`, `self.setProperty`, `super`.

#### Clase `AsciiNumericControl`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L68).

Label, native slider, and precise native spin box kept in sync.

- **`AsciiNumericControl.__init__(self, key: str, label: str, minimum: float, maximum: float, step: float, value: int | float, *, kind: str='float', odd: bool=False, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L73))
  Actualiza estado: `self.key`, `self.kind`, `self.maximum`, `self.minimum`, `self.slider`, `self.spin`, `self.step`. Colabora mediante: `QDoubleSpinBox`, `QHBoxLayout`, `QLabel`, `QSlider`, `QSpinBox`, `__init__`, `_decimals`, `_object_key`, `float`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSizeConstraint`, `layout.setSpacing`, `max`, `min`, `name.setMaximumWidth`, `name.setMinimumWidth`, `name.setObjectName`, `name.setProperty`, `name.setSizePolicy`, `round`, `self.objectName`, `self.setObjectName`, `self.setProperty`, `self.set_value`, `self.slider.maximum`, `self.slider.setMinimumWidth`, `self.slider.setObjectName`, `self.slider.setPageStep`, `self.slider.setProperty`, `self.slider.setRange`, `self.slider.setSingleStep`, `self.slider.setSizePolicy`, `self.slider.valueChanged.connect`, `self.spin.setButtonSymbols`, `self.spin.setFixedWidth`, `self.spin.setKeyboardTracking`, `self.spin.setObjectName`, `self.spin.setProperty`, `self.spin.valueChanged.connect`, `spin.setDecimals`, `spin.setRange`, `spin.setSingleStep`, `super`.

- **`AsciiNumericControl.value(self) -> int | float`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L148)) · decoradores: `property`
  Devuelve `int | float`. Colabora mediante: `float`, `int`, `self.spin.value`.

- **`AsciiNumericControl._value_from_tick(self, tick: int) -> int | float`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L152))
  Devuelve `int | float`. Colabora mediante: `int`, `min`, `round`.

- **`AsciiNumericControl._tick_from_value(self, value: int | float) -> int`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L156))
  Devuelve `int`. Colabora mediante: `float`, `max`, `min`, `round`, `self.slider.maximum`.

- **`AsciiNumericControl.set_value(self, value: int | float) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L162))
  Colabora mediante: `QSignalBlocker`, `float`, `int`, `round`, `self._tick_from_value`, `self.slider.setValue`, `self.spin.setValue`.

- **`AsciiNumericControl._slider_changed(self, tick: int) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L170))
  Colabora mediante: `QSignalBlocker`, `self._value_from_tick`, `self.changed.emit`, `self.spin.setValue`.

- **`AsciiNumericControl._spin_changed(self, value: float) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L177))
  Colabora mediante: `QSignalBlocker`, `float`, `int`, `round`, `self._tick_from_value`, `self.changed.emit`, `self.slider.setValue`.

#### Clase `AsciiChoiceControl`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L187).

- **`AsciiChoiceControl.__init__(self, key: str, label: str, choices: Iterable[FilterValue], value: FilterValue, *, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L190))
  Actualiza estado: `self.combo`, `self.key`. Colabora mediante: `AsciiComboBox`, `QHBoxLayout`, `QLabel`, `__init__`, `_object_key`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSizeConstraint`, `layout.setSpacing`, `name.setMaximumWidth`, `name.setMinimumWidth`, `name.setProperty`, `self.combo.addItem`, `self.combo.currentIndexChanged.connect`, `self.combo.setMinimumWidth`, `self.combo.setSizePolicy`, `self.objectName`, `self.setObjectName`, `self.setProperty`, `self.set_value`, `str`, `super`.

- **`AsciiChoiceControl.value(self) -> FilterValue`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L227)) · decoradores: `property`
  Devuelve `FilterValue`. Colabora mediante: `self.combo.currentData`.

- **`AsciiChoiceControl.set_value(self, value: FilterValue) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L230))
  Colabora mediante: `QSignalBlocker`, `self.combo.findData`, `self.combo.setCurrentIndex`.

- **`AsciiChoiceControl._emit_value(self, _index: int) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L235))
  Colabora mediante: `self.changed.emit`, `self.combo.currentData`.

#### Clase `AsciiBooleanControl`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L239).

- **`AsciiBooleanControl.__init__(self, key: str, label: str, value: bool, *, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L242))
  Actualiza estado: `self.checkbox`, `self.key`. Colabora mediante: `QCheckBox`, `QHBoxLayout`, `__init__`, `_object_key`, `layout.addStretch`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSizeConstraint`, `self.checkbox.setChecked`, `self.checkbox.setProperty`, `self.checkbox.toggled.connect`, `self.setObjectName`, `self.setProperty`, `super`.

- **`AsciiBooleanControl.value(self) -> bool`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L272)) · decoradores: `property`
  Devuelve `bool`. Colabora mediante: `self.checkbox.isChecked`.

- **`AsciiBooleanControl.set_value(self, value: bool) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L275))
  Colabora mediante: `QSignalBlocker`, `self.checkbox.setChecked`.

#### Clase `AsciiFilterControls`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L284).

Dynamic native controls driven directly by shared FilterSpec objects.

- **`AsciiFilterControls.__init__(self, specs: tuple[FilterSpec, ...], values: dict[str, dict[str, FilterValue]], selected: str, parent: QWidget | None=None, *, show_parameters: bool=True) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L291))
  Actualiza estado: `self.compact_label`, `self.empty_label`, `self.error_label`, `self.parameter_box`, `self.parameter_controls`, `self.parameter_layout`, `self.reset_button`, `self.selected_name`, `self.selector`, `self.selector_row`, `self.show_parameters`, `self.specs`, `self.values`. Colabora mediante: `AsciiActionButton`, `AsciiComboBox`, `QHBoxLayout`, `QLabel`, `QVBoxLayout`, `QWidget`, `__init__`, `bool`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSizeConstraint`, `layout.setSpacing`, `selector_label.setMaximumWidth`, `selector_label.setMinimumWidth`, `selector_label.setProperty`, `selector_layout.addWidget`, `selector_layout.setContentsMargins`, `selector_layout.setSizeConstraint`, `selector_layout.setSpacing`, `self._populate_selector`, `self.compact_label.setAlignment`, `self.compact_label.setMinimumHeight`, `self.compact_label.setMinimumWidth`, `self.compact_label.setObjectName`, `self.compact_label.setProperty`, `self.compact_label.setSizePolicy`, `self.compact_label.setToolTip`, `self.compact_label.setWordWrap`, `self.error_label.setObjectName`, `self.error_label.setProperty`, `self.error_label.setWordWrap`, `self.parameter_box.setProperty`, `self.parameter_layout.setContentsMargins`, `self.parameter_layout.setSizeConstraint`, `self.parameter_layout.setSpacing`, `self.rebuild`, `self.reset_button.clicked.connect`, `self.reset_button.setEnabled`, `self.selector.currentIndexChanged.connect`, `self.selector.setMinimumWidth`, `self.selector.setSizePolicy`, `self.selector_row.setProperty`, `self.setObjectName`, `self.setProperty`, `super`.

- **`AsciiFilterControls._spec(self) -> FilterSpec | None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L374))
  Devuelve `FilterSpec | None`. Colabora mediante: `next`.

- **`AsciiFilterControls._populate_selector(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L380))
  Keep actual filter names as data while showing family labels. Colabora mediante: `QSignalBlocker`, `bool`, `groups.get`, `self.reset_button.setEnabled`, `self.reset_button.setVisible`, `self.selector.addItem`, `self.selector.clear`, `self.selector.count`, `self.selector.findData`, `self.selector.setCurrentIndex`, `self.selector.setEnabled`, `self.selector.setItemData`, `self.selector_row.setVisible`.

- **`AsciiFilterControls.set_available(self, specs: tuple[FilterSpec, ...], selected: str, *, show_parameters: bool=True) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L396))
  Actualiza estado: `self.selected_name`, `self.show_parameters`, `self.specs`. Colabora mediante: `any`, `self._populate_selector`, `self.rebuild`.

- **`AsciiFilterControls._clear_parameters(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L405))
  Actualiza estado: `self.empty_label`. Colabora mediante: `item.widget`, `self.parameter_controls.clear`, `self.parameter_layout.count`, `self.parameter_layout.takeAt`, `widget.deleteLater`, `widget.hide`.

- **`AsciiFilterControls.rebuild(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L415))
  Actualiza estado: `self.empty_label`. Colabora mediante: `QLabel`, `control.changed.connect`, `self._clear_parameters`, `self._control_for`, `self._spec`, `self.compact_label.setVisible`, `self.parameter_box.setMinimumHeight`, `self.parameter_box.setVisible`, `self.parameter_layout.addWidget`, `self.parameter_layout.setContentsMargins`, `unavailable.setAlignment`, `unavailable.setMinimumHeight`, `unavailable.setMinimumWidth`, `unavailable.setObjectName`, `unavailable.setProperty`, `unavailable.setSizePolicy`, `unavailable.setWordWrap`.

- **`AsciiFilterControls._control_for(parameter: FilterParameterSpec, value: FilterValue) -> ParameterControl`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L446)) · decoradores: `staticmethod`
  Devuelve `ParameterControl`. Colabora mediante: `AsciiBooleanControl`, `AsciiChoiceControl`, `AsciiNumericControl`, `bool`, `float`, `parameter.label.upper`.

- **`AsciiFilterControls._selection_changed(self, _index: int) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L474))
  Actualiza estado: `self.selected_name`. Colabora mediante: `self.filter_changed.emit`, `self.rebuild`, `self.selector.currentData`, `self.set_error`, `str`.

- **`AsciiFilterControls.set_selected(self, name: str) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L483))
  Actualiza estado: `self.selected_name`. Colabora mediante: `QSignalBlocker`, `self.rebuild`, `self.selector.currentData`, `self.selector.findData`, `self.selector.setCurrentIndex`.

- **`AsciiFilterControls.sync_current(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L492))
  Colabora mediante: `control.set_value`, `self.parameter_controls.items`.

- **`AsciiFilterControls.set_error(self, text: str='') -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L499))
  Colabora mediante: `bool`, `self.error_label.setText`, `self.error_label.setVisible`.

#### Clase `AsciiToneControls`

Base(s): `QWidget`. [Código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L504).

- **`AsciiToneControls.__init__(self, values: dict[str, float], parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L507))
  Actualiza estado: `self.controls`, `self.values`. Colabora mediante: `QVBoxLayout`, `__init__`, `control.changed.connect`, `layout.addWidget`, `layout.setContentsMargins`, `layout.setSpacing`, `self._control_for`, `self.setObjectName`, `self.setProperty`, `super`.

- **`AsciiToneControls._control_for(spec: AdjustmentSpec, value: float) -> AsciiNumericControl`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L527)) · decoradores: `staticmethod`
  Devuelve `AsciiNumericControl`. Colabora mediante: `AsciiNumericControl`.

- **`AsciiToneControls.sync_values(self) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L541))
  Colabora mediante: `control.set_value`, `self.controls.items`.

- **`AsciiToneControls.set_values(self, values: dict[str, float]) -> None`** ([código](../kernelft/ui/qt/widgets/ascii_parameter_controls.py#L545))
  Display a retained set without changing the controller draft. Colabora mediante: `control.set_value`, `self.controls.items`.

<a id="archivo-kernelft-ui-qt-widgets-raster-image-view-py"></a>

## `kernelft/ui/qt/widgets/raster_image_view.py`

[Archivo](../kernelft/ui/qt/widgets/raster_image_view.py) · import: `kernelft.ui.qt.widgets.raster_image_view`.

Native Qt raster surface with a persistent, non-destructive zone overlay.

Datos/constantes del módulo: `__all__`.

Consumido directamente por: `kernelft/ui/qt/views/neural_edge_view.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `kernelft/ui/qt/widgets/__init__.py`, `tests/test_qt_raster_image_view.py`, `tools/neural_reconstruction_gain_preview.py`.

- **`bgr_to_qimage(image_bgr: np.ndarray) -> QImage`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L27))
  Return an owning RGB QImage without changing the uint8 BGR source. Puede lanzar explícitamente: `ValueError`. Devuelve `QImage`. Colabora mediante: `QImage`, `ValueError`, `image.convertToFormat`, `int`, `np.asarray`, `np.ascontiguousarray`.

#### Clase `ZoneOverlayItem`

Base(s): `QGraphicsObject`. [Código](../kernelft/ui/qt/widgets/raster_image_view.py#L45).

Draw selection geometry above the pixmap without changing raster pixels.

- **`ZoneOverlayItem.__init__(self, parent=None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L54))
  Actualiza estado: `self._cells`, `self._grid_cache_image`, `self._grid_size`, `self._mask_image`, `self._mode`, `self._selection_rect`, `self._source_size`. Colabora mediante: `__init__`, `frozenset`, `self.hide`, `self.setAcceptedMouseButtons`, `self.setZValue`, `super`.

- **`ZoneOverlayItem.source_size(self) -> tuple[int, int]`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L68)) · decoradores: `property`
  Devuelve `tuple[int, int]`.

- **`ZoneOverlayItem.boundingRect(self) -> QRectF`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L71))
  Devuelve `QRectF`. Colabora mediante: `QRectF`, `float`.

- **`ZoneOverlayItem.set_source_size(self, width: int, height: int) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L75))
  Actualiza estado: `self._source_size`. Colabora mediante: `int`, `self._rebuild_grid_cache`, `self.prepareGeometryChange`, `self.update`.

- **`ZoneOverlayItem.set_overlay(self, mode: str | None=None, cells: frozenset[tuple[int, int]] | set[tuple[int, int]]=frozenset(), grid_size: int=0, mask: np.ndarray | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L84))
  Actualiza estado: `self._cells`, `self._grid_size`, `self._mask_image`, `self._mode`, `self._selection_rect`. Colabora mediante: `bool`, `frozenset`, `int`, `self._mask_to_image`, `self._rebuild_grid_cache`, `self.setVisible`, `self.update`.

- **`ZoneOverlayItem.set_selection_rect(self, rectangle: tuple[int, int, int, int] | None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L102))
  Actualiza estado: `self._selection_rect`. Colabora mediante: `bool`, `self.setVisible`, `self.update`.

- **`ZoneOverlayItem._mask_to_image(mask: np.ndarray | None) -> QImage | None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L119)) · decoradores: `staticmethod`
  Devuelve `QImage | None`. Colabora mediante: `QImage`, `ZoneOverlayItem.MASK_COLOR.rgba`, `array.any`, `image.bits`, `image.bytesPerLine`, `image.fill`, `int`, `np.asarray`, `np.multiply`, `np.ndarray`, `np.uint32`.

- **`ZoneOverlayItem._rebuild_grid_cache(self) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L140))
  Rasterize dense overlays once so repaints stay cheap at grids above 48. Actualiza estado: `self._grid_cache_image`. Colabora mediante: `QImage`, `QPainter`, `QPen`, `QPointF`, `QRectF`, `float`, `image.fill`, `min`, `painter.drawLine`, `painter.drawRect`, `painter.end`, `painter.fillRect`, `painter.setPen`, `painter.setRenderHint`, `range`.

- **`ZoneOverlayItem.paint(self, painter: QPainter, _option, _widget=None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L171))
  Colabora mediante: `QPen`, `QPointF`, `QRectF`, `abs`, `float`, `max`, `min`, `painter.drawImage`, `painter.drawLine`, `painter.drawRect`, `painter.fillRect`, `painter.setBrush`, `painter.setPen`, `painter.setRenderHint`, `range`.

#### Clase `RasterImageView`

Base(s): `QGraphicsView`. [Código](../kernelft/ui/qt/widgets/raster_image_view.py#L215).

FIT-only native renderer with persistent pixmap and overlay items.

- **`RasterImageView.__init__(self, parent: QWidget | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L220))
  Actualiza estado: `self._dragging`, `self._empty_color`, `self._empty_item`, `self._overlay_item`, `self._pixmap_item`, `self._rectangle_dragging`, `self._rectangle_previous`, `self._rectangle_start`, `self._scene`, `self._selection_enabled`, `self._source_size`. Colabora mediante: `QBrush`, `QColor`, `QGraphicsPixmapItem`, `QGraphicsScene`, `QGraphicsSimpleTextItem`, `ZoneOverlayItem`, `__init__`, `self._empty_item.setBrush`, `self._empty_item.setFont`, `self._layout_empty_state`, `self._pixmap_item.setTransformationMode`, `self._scene.addItem`, `self._scene.setItemIndexMethod`, `self.font`, `self.setAlignment`, `self.setContextMenuPolicy`, `self.setFrameStyle`, `self.setHorizontalScrollBarPolicy`, `self.setMouseTracking`, `self.setObjectName`, `self.setProperty`, `self.setRenderHint`, `self.setResizeAnchor`, `self.setScene`, `self.setTransformationAnchor`, `self.setVerticalScrollBarPolicy`, `self.setViewportUpdateMode`, `super`.

- **`RasterImageView.emptyColor(self) -> QColor`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L260)) · decoradores: `Property(QColor)`
  Devuelve `QColor`. Colabora mediante: `Property`.

- **`RasterImageView.emptyColor(self, color: QColor) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L264)) · decoradores: `emptyColor.setter`
  Actualiza estado: `self._empty_color`. Colabora mediante: `QBrush`, `QColor`, `self._empty_item.setBrush`, `self.viewport`, `update`.

- **`RasterImageView.pixmap_item(self) -> QGraphicsPixmapItem`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L270)) · decoradores: `property`
  Devuelve `QGraphicsPixmapItem`.

- **`RasterImageView.overlay_item(self) -> ZoneOverlayItem`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L274)) · decoradores: `property`
  Devuelve `ZoneOverlayItem`.

- **`RasterImageView.source_size(self) -> tuple[int, int] | None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L278)) · decoradores: `property`
  Return source width and height; the display never rewrites them. Devuelve `tuple[int, int] | None`.

- **`RasterImageView.has_image(self) -> bool`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L283)) · decoradores: `property`
  Devuelve `bool`. Colabora mediante: `isNull`, `self._pixmap_item.pixmap`.

- **`RasterImageView.set_image(self, image_bgr: np.ndarray) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L286))
  Replace only the persistent item's pixmap and preserve source pixels. Actualiza estado: `self._source_size`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `QPixmap.fromImage`, `QRectF`, `ValueError`, `bgr_to_qimage`, `image.height`, `image.width`, `pixmap.isNull`, `self._empty_item.hide`, `self._overlay_item.set_source_size`, `self._pixmap_item.boundingRect`, `self._pixmap_item.setPixmap`, `self._scene.setSceneRect`, `self.fit_image`.

- **`RasterImageView.clear_image(self) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L302))
  Actualiza estado: `self._source_size`. Colabora mediante: `QPixmap`, `self._empty_item.show`, `self._layout_empty_state`, `self._overlay_item.set_overlay`, `self._overlay_item.set_source_size`, `self._pixmap_item.setPixmap`, `self.resetTransform`.

- **`RasterImageView.set_selection_enabled(self, enabled: bool) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L311))
  Actualiza estado: `self._dragging`, `self._rectangle_dragging`, `self._rectangle_previous`, `self._rectangle_start`, `self._selection_enabled`. Colabora mediante: `bool`.

- **`RasterImageView.selection_enabled(self) -> bool`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L320)) · decoradores: `property`
  Devuelve `bool`.

- **`RasterImageView.set_overlay(self, *, mode: str | None=None, cells: frozenset[tuple[int, int]] | set[tuple[int, int]]=frozenset(), grid_size: int=0, mask: np.ndarray | None=None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L323))
  Colabora mediante: `frozenset`, `self._overlay_item.set_overlay`.

- **`RasterImageView.clear_overlay(self) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L333))
  Colabora mediante: `self._overlay_item.set_overlay`, `self._overlay_item.set_selection_rect`.

- **`RasterImageView.set_selection_rect(self, rectangle: tuple[int, int, int, int] | None) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L337))
  Colabora mediante: `self._overlay_item.set_selection_rect`.

- **`RasterImageView.fit_image(self) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L343))
  Center the full pixmap with KeepAspectRatio and smooth sampling. Colabora mediante: `height`, `self.fitInView`, `self.resetTransform`, `self.viewport`, `width`.

- **`RasterImageView.display_rect(self)`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L350))
  Return the fitted raster bounds in viewport coordinates. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `QRect`, `boundingRect`, `self._pixmap_item.sceneBoundingRect`, `self.mapFromScene`.

- **`RasterImageView.image_point_at(self, viewport_point: QPoint) -> QPointF | None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L356))
  Map a viewport point through letterboxing/FIT into image coordinates. Devuelve `QPointF | None`. Colabora mediante: `contains`, `self._pixmap_item.boundingRect`, `self._pixmap_item.mapFromScene`, `self.mapToScene`.

- **`RasterImageView._image_point_from_event(self, event) -> tuple[int, int] | None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L366))
  Devuelve `tuple[int, int] | None`. Colabora mediante: `event.position`, `int`, `max`, `min`, `point.x`, `point.y`, `self.image_point_at`, `toPoint`.

- **`RasterImageView.mousePressEvent(self, event) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L376))
  Actualiza estado: `self._dragging`, `self._rectangle_dragging`, `self._rectangle_previous`, `self._rectangle_start`. Colabora mediante: `event.accept`, `event.button`, `mousePressEvent`, `self._image_point_from_event`, `self.pointer_event.emit`, `super`.

- **`RasterImageView.mouseMoveEvent(self, event) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L395))
  Actualiza estado: `self._rectangle_previous`. Colabora mediante: `event.accept`, `mouseMoveEvent`, `self._image_point_from_event`, `self.pointer_event.emit`, `super`.

- **`RasterImageView.mouseReleaseEvent(self, event) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L409))
  Actualiza estado: `self._dragging`, `self._rectangle_dragging`, `self._rectangle_previous`, `self._rectangle_start`. Colabora mediante: `event.accept`, `event.button`, `mouseReleaseEvent`, `self._image_point_from_event`, `self.pointer_event.emit`, `super`.

- **`RasterImageView._layout_empty_state(self) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L431))
  Colabora mediante: `bounds.height`, `bounds.width`, `float`, `height`, `max`, `self._empty_item.boundingRect`, `self._empty_item.setPos`, `self._scene.setSceneRect`, `self.viewport`, `width`.

- **`RasterImageView.resizeEvent(self, event: QResizeEvent) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L438))
  Colabora mediante: `resizeEvent`, `self._layout_empty_state`, `self.fit_image`, `super`.

- **`RasterImageView.showEvent(self, event: QShowEvent) -> None`** ([código](../kernelft/ui/qt/widgets/raster_image_view.py#L445))
  Colabora mediante: `self._layout_empty_state`, `self.fit_image`, `showEvent`, `super`.

<a id="archivo-kernelft-ui-qt-widgets-wrapping-layout-py"></a>

## `kernelft/ui/qt/widgets/wrapping_layout.py`

[Archivo](../kernelft/ui/qt/widgets/wrapping_layout.py) · import: `kernelft.ui.qt.widgets.wrapping_layout`.

A toolbar layout that wraps controls using their current size hints.

Consumido directamente por: `kernelft/ui/qt/views/editor_inspector.py`, `kernelft/ui/qt/views/editor_preview.py`, `kernelft/ui/qt/views/gallery_view.py`, `kernelft/ui/qt/views/neural_edge_view.py`, `kernelft/ui/qt/views/reconstruction_view.py`, `tests/test_qt_wrapping_layout.py`.

#### Clase `WrappingLayout`

Base(s): `QLayout`. [Código](../kernelft/ui/qt/widgets/wrapping_layout.py#L7).

- **`WrappingLayout.__init__(self, parent=None, *, centered=False)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L8))
  Actualiza estado: `self._centered`, `self._items`, `self._stretch`. Colabora mediante: `__init__`, `self.setSpacing`, `super`.

- **`WrappingLayout.addItem(self, item)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L15))
  Colabora mediante: `self._items.append`.

- **`WrappingLayout.addWidget(self, widget, stretch=0)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L18))
  Colabora mediante: `addWidget`, `super`.

- **`WrappingLayout.count(self)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L22))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `len`.

- **`WrappingLayout.itemAt(self, index)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L25))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `len`.

- **`WrappingLayout.takeAt(self, index)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L28))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `item.widget`, `len`, `self._items.pop`, `self._stretch.pop`.

- **`WrappingLayout.expandingDirections(self)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L35))
  Devuelve un resultado calculado o una decisión de salida.

- **`WrappingLayout.hasHeightForWidth(self)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L38))
  Devuelve un resultado calculado o una decisión de salida.

- **`WrappingLayout.heightForWidth(self, width)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L41))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `QRect`, `self._arrange`.

- **`WrappingLayout.minimumSize(self)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L44))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `QSize`, `item.isEmpty`, `item.minimumSize`, `margins.bottom`, `margins.left`, `margins.right`, `margins.top`, `self.contentsMargins`, `size.expandedTo`.

- **`WrappingLayout.sizeHint(self)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L52))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `self.minimumSize`.

- **`WrappingLayout.setGeometry(self, rect)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L55))
  Colabora mediante: `self._arrange`, `setGeometry`, `super`.

- **`WrappingLayout._arrange(self, rect, apply)`** ([código](../kernelft/ui/qt/widgets/wrapping_layout.py#L59))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `QRect`, `expandedTo`, `item.isEmpty`, `item.minimumSize`, `item.setGeometry`, `item.sizeHint`, `item.widget`, `len`, `margins.bottom`, `margins.left`, `margins.right`, `margins.top`, `max`, `min`, `rect.width`, `rect.x`, `rect.y`, `row.append`, `rows.append`, `self._stretch.get`, `self.contentsMargins`, `self.spacing`, `size.height`, `size.setWidth`, `size.width`, `sum`, `widget`, `width`.

<a id="archivo-kernelft-ui-themes-py"></a>

## `kernelft/ui/themes.py`

[Archivo](../kernelft/ui/themes.py) · import: `kernelft.ui.themes`.

Datos/constantes del módulo: `THEMES`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.protocols`.

Consumido directamente por: `kernelft/ui/qt/app.py`, `kernelft/ui/qt/main_window.py`, `kernelft/ui/qt/shell/settings.py`, `kernelft/ui/qt/views/settings_view.py`, `tests/test_qt_settings.py`, `tests/test_qt_shell.py`, `tests/test_qt_themes_shortcuts.py`, `tests/test_ui_logic.py`.

#### Clase `ThemeDefinition`

Base(s): `object`. [Código](../kernelft/ui/themes.py#L13).

Campos/contrato: `key: str`, `label: str`, `background: str`, `panel: str`, `panel_alt: str`, `input: str`, `text: str`, `muted: str`, `primary: str`, `accent: str`, `accent_hover: str`, `border: str`, `danger: str`.

#### Clase `ThemeManager`

Base(s): `object`. [Código](../kernelft/ui/themes.py#L69).

- **`ThemeManager.__init__(self, settings_repository: SettingsRepository) -> None`** ([código](../kernelft/ui/themes.py#L70))
  Actualiza estado: `self.settings`, `self.settings_repository`. Colabora mediante: `replace`, `settings_repository.load`.

- **`ThemeManager.current(self) -> ThemeDefinition`** ([código](../kernelft/ui/themes.py#L80)) · decoradores: `property`
  Devuelve `ThemeDefinition`.

- **`ThemeManager.set_theme(self, key: str) -> ThemeDefinition`** ([código](../kernelft/ui/themes.py#L83))
  Actualiza estado: `self.settings`. Puede lanzar explícitamente: `ValueError`. Devuelve `ThemeDefinition`. Colabora mediante: `ValueError`, `replace`, `self.settings.appearance.select`, `self.settings_repository.save`.

- **`ThemeManager.update_settings(self, settings: AppSettings) -> None`** ([código](../kernelft/ui/themes.py#L94))
  Actualiza estado: `self.settings`.

<a id="archivo-packaging-github-release-py"></a>

## `packaging/github_release.py`

[Archivo](../packaging/github_release.py) · import: `packaging.github_release`.

Maintainer-only publishing tool. Credentials come from Git, never from files.

Datos/constantes del módulo: `REPO`, `API`.

Dependencias internas: `kernelft`.

- **`credential()`** ([código](../packaging/github_release.py#L19))
  Puede lanzar explícitamente: `RuntimeError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `RuntimeError`, `dict`, `fields.get`, `line.split`, `os.environ.get`, `result.stdout.splitlines`, `subprocess.run`.

- **`api(path='', *, method='GET', data=None, binary=None)`** ([código](../packaging/github_release.py#L33))
  Puede lanzar explícitamente: `RuntimeError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `Request`, `RuntimeError`, `credential`, `encode`, `json.dumps`, `json.load`, `path.startswith`, `urlopen`.

- **`sha256_file(path: Path) -> str`** ([código](../packaging/github_release.py#L48))
  Hash large assets without retaining their contents in memory. Devuelve `str`. Colabora mediante: `digest.hexdigest`, `digest.update`, `hashlib.sha256`, `iter`, `path.open`.

- **`upload_asset(release_id: int, path: Path) -> dict`** ([código](../packaging/github_release.py#L57))
  Stream one already-audited asset to GitHub and return its server metadata. Puede lanzar explícitamente: `RuntimeError`. Devuelve `dict`. Colabora mediante: `RuntimeError`, `connection.close`, `connection.endheaders`, `connection.getresponse`, `connection.putheader`, `connection.putrequest`, `connection.send`, `credential`, `headers.items`, `http.client.HTTPSConnection`, `iter`, `json.load`, `len`, `max`, `path.open`, `path.stat`, `print`, `str`, `urlencode`.

- **`main()`** ([código](../packaging/github_release.py#L87))
  Puede lanzar explícitamente: `RuntimeError`. Colabora mediante: `Path`, `RuntimeError`, `any`, `api`, `argparse.ArgumentParser`, `args.installer.parent.glob`, `args.notes.read_text`, `assets.append`, `checksum_file.write_text`, `file.is_file`, `file.is_symlink`, `file.stat`, `get`, `hashes.items`, `join`, `json.dumps`, `len`, `parser.add_argument`, `parser.parse_args`, `print`, `repo.get`, `resolve`, `sha256_file`, `sorted`, `upload_asset`, `uploaded.get`, `uploaded_assets.get`.

<a id="archivo-packaging-launcher-py"></a>

## `packaging/launcher.py`

[Archivo](../packaging/launcher.py) · import: `packaging.launcher`.

Windowed release entry point with a bounded local startup error log.

Dependencias internas: `kernelft.infrastructure.paths`, `kernelft.infrastructure.release_diagnostics`, `kernelft.ui.qt.app`.

- **`launch()`** ([código](../packaging/launcher.py#L5))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `AppPaths.create`, `RotatingFileHandler`, `ctypes.windll.user32.MessageBoxW`, `len`, `logger.addHandler`, `logger.exception`, `logging.getLogger`, `main`, `root.mkdir`, `self_test`.

<a id="archivo-packaging-prepare-py"></a>

## `packaging/prepare.py`

[Archivo](../packaging/prepare.py) · import: `packaging.prepare`.

Prepare only approved model files and required third-party notices.

Datos/constantes del módulo: `ROOT`.

Dependencias internas: `kernelft.infrastructure.neural_edge`.

- **`prepare(model_folder: Path)`** ([código](../packaging/prepare.py#L12))
  Puede lanzar explícitamente: `SystemExit`, `ValueError`. Colabora mediante: `NeuralEdgeModelContract.read`, `NeuralEdgeModelManager._validate_onnx_graph`, `Path`, `SystemExit`, `ValueError`, `any`, `contract_path.read_text`, `copied.append`, `destination.parent.mkdir`, `dist.locate_file`, `inventory.append`, `isinstance`, `join`, `json.dumps`, `json.loads`, `len`, `metadata.distribution`, `notices.mkdir`, `part.lower`, `payload.get`, `payload.values`, `print`, `replace`, `sha256_file`, `shutil.copyfile`, `source.is_file`, `source.suffix.lower`, `split`, `startswith`, `str`, `target.mkdir`, `write_text`.

<a id="archivo-packaging-stage-release-py"></a>

## `packaging/stage_release.py`

[Archivo](../packaging/stage_release.py) · import: `packaging.stage_release`.

Prepare a privacy-checked release snapshot in an existing clean publication clone.

Datos/constantes del módulo: `ROOT`, `DOCUMENTS`, `ROOT_FILES`, `TEXT_SUFFIXES`.

- **`private_material_kind(content: str) -> str | None`** ([código](../packaging/stage_release.py#L27))
  Detect credential shapes and identifying local paths without logging their values. Devuelve `str | None`. Colabora mediante: `checks.items`, `re.search`.

- **`release_files() -> list[str]`** ([código](../packaging/stage_release.py#L44))
  Select versioned product assets plus explicitly approved documentation/test helpers. Devuelve `list[str]`. Colabora mediante: `Path`, `name.startswith`, `selected.update`, `selected_sources`, `set`, `sorted`, `splitlines`, `str`, `subprocess.check_output`, `suffix.lower`.

- **`source_bytes(relative: str) -> bytes`** ([código](../packaging/stage_release.py#L54))
  Use canonical LF text while preserving the exact bytes of pinned inference artifacts. Devuelve `bytes`. Colabora mediante: `content.replace`, `path.name.startswith`, `path.read_bytes`, `path.suffix.lower`, `relative.startswith`.

- **`audit(files: list[str]) -> list[dict]`** ([código](../packaging/stage_release.py#L64))
  Validate every candidate before copying any file; return a path/hash/size inventory. Puede lanzar explícitamente: `RuntimeError`. Devuelve `list[dict]`. Colabora mediante: `RuntimeError`, `hashlib.sha256`, `hexdigest`, `inventory.append`, `is_relative_to`, `join`, `len`, `path.is_file`, `path.is_symlink`, `path.name.startswith`, `path.read_text`, `path.resolve`, `path.suffix.lower`, `private_material_kind`, `problems.append`, `relative.startswith`, `source_bytes`.

- **`stage(target: Path) -> None`** ([código](../packaging/stage_release.py#L84))
  Replace only an explicitly selected clean publication tree under build/. Puede lanzar explícitamente: `RuntimeError`. Colabora mediante: `RuntimeError`, `audit`, `destination.parent.mkdir`, `destination.write_bytes`, `is_dir`, `json.dumps`, `len`, `print`, `release_files`, `resolve`, `source_bytes`, `str`, `strip`, `subprocess.check_output`, `subprocess.run`, `target.is_relative_to`, `target.resolve`, `write_text`.

<a id="archivo-tests-conftest-py"></a>

## `tests/conftest.py`

[Archivo](../tests/conftest.py) · import: `tests.conftest`.

Shared test hygiene. Qt tests create a MainWindow (and dialogs) per test and only ''close()'' them. Closing hides a widget but does not destroy it, and signal lambdas keep the Python wrappers alive, so hundreds of hidden windows used to accumulate. Every later stylesheet change then repolished all of them, which made the suite slower with each test.

- **`_destroy_closed_top_level_widgets()`** ([código](../tests/conftest.py#L15)) · decoradores: `pytest.fixture(autouse=True)`
  Produce elementos de forma incremental. Colabora mediante: `QApplication.instance`, `QCoreApplication.sendPostedEvents`, `application.topLevelWidgets`, `isinstance`, `pytest.fixture`, `widget.deleteLater`, `widget.isVisible`.

<a id="archivo-tests-fuzz-test-fuzz-inputs-py"></a>

## `tests/fuzz/test_fuzz_inputs.py`

[Archivo](../tests/fuzz/test_fuzz_inputs.py) · import: `tests.fuzz.test_fuzz_inputs`.

Property-based fuzzing of every parser/validator that sees untrusted input. The invariant everywhere is the same: hostile input produces a *controlled* outcome (a valid value or the module's documented exception), never an unexpected exception, a hang, or a value outside its declared bounds. Default profile is quick enough for CI. A massive run: KERNELFT_FUZZ=massive python -m pytest tests/fuzz -q

Datos/constantes del módulo: `hypothesis`, `ROOT`, `json_scalars`, `json_values`, `hostile_text`, `CONTRACT_KEYS`, `_TOKENIZER`, `_TRICKS`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.application.image_export`, `kernelft.application.reconstruction_plan_guard`, `kernelft.application.reconstruction_request_policy`, `kernelft.domain.filters`, `kernelft.domain.models`, `kernelft.domain.selections`, `kernelft.infrastructure.instructir_wordpiece`, `kernelft.infrastructure.neural_edge`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.infrastructure.settings`, `kernelft.ui.editor_logic`, `kernelft.ui.qt.views.updates_dialog`.

- **`test_settings_loader_never_escapes(payload)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L45)) · decoradores: `given(st.dictionaries(st.sampled_from(['general', 'appearance', 'zones', 'filters', 'performance', 'ai', 'warnings', 'extra', 'legacy_import_complete', 'x']), json_values, max_siz…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_validated_settings`, `given`, `isinstance`, `st.dictionaries`, `st.sampled_from`.

- **`test_settings_file_bytes(tmp_path_factory, content)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L52)) · decoradores: `given(st.binary(max_size=600) | json_values.map(lambda v: json.dumps(v).encode()))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `given`, `isinstance`, `json_values.map`, `load`, `path.write_bytes`, `st.binary`, `tmp_path_factory.mktemp`.

- **`test_neural_contract_only_controlled_errors(payload)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L68)) · decoradores: `given(st.dictionaries(st.sampled_from(CONTRACT_KEYS), json_values, max_size=20))`
  Colabora mediante: `NeuralEdgeModelContract.from_mapping`, `given`, `st.dictionaries`, `st.sampled_from`.

- **`test_neural_contract_mutations_of_the_bundled_one(data)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L77)) · decoradores: `given(st.data())`
  Start from the real contract and corrupt one field: still only controlled errors. Colabora mediante: `NeuralEdgeModelContract.from_mapping`, `data.draw`, `given`, `json.loads`, `read_text`, `sorted`, `st.data`, `st.sampled_from`.

- **`test_request_policy_total(prompt, selection)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L91)) · decoradores: `given(hostile_text, st.booleans())`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`, `given`, `normalize_restoration_prompt`, `requests_resolution`, `st.booleans`.

- **`test_plan_guard_total(request_text, candidate)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L102)) · decoradores: `given(hostile_text, json_values)`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `given`, `isinstance`, `review_candidate`.

- **`test_planner_prompt_cannot_inject_chat_turns(request_text)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L109)) · decoradores: `given(hostile_text)`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `all`, `given`, `len`, `turn.endswith`, `turn.startswith`, `user_turn`.

- **`test_wordpiece_total(text)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L121)) · decoradores: `given(hostile_text)`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `BertWordPiece`, `_TOKENIZER.append`, `all`, `given`, `isinstance`, `set`, `tokenizer.encode`, `tokenizer.vocab.values`.

- **`test_filter_parameters_stay_in_bounds(data)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L134)) · decoradores: `given(st.data())`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `data.draw`, `given`, `isinstance`, `math.isfinite`, `sorted`, `spec.normalize`, `st.data`, `st.dictionaries`, `st.sampled_from`.

- **`test_changelog_sections_total(text)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L157)) · decoradores: `given(st.text(max_size=300))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_release_sections`, `given`, `st.text`.

- **`test_packed_mask_roundtrip(h, w, seed)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L164)) · decoradores: `given(st.integers(1, 64), st.integers(1, 64), st.integers(0, 2 ** 31 - 1))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `PackedMask.from_array`, `given`, `np.array_equal`, `np.random.default_rng`, `random`, `st.integers`, `to_array`.

- **`test_packed_mask_rejects_tampered_payload(blob, h, w)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L171)) · decoradores: `given(st.binary(max_size=200), st.integers(-5, 70), st.integers(-5, 70))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `PackedMask`, `given`, `st.binary`, `st.integers`, `to_array`.

- **`test_line_points_contiguous(a, offset)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L183)) · decoradores: `given(st.tuples(st.integers(-10 ** 6, 10 ** 6), st.integers(-10 ** 6, 10 ** 6)), st.tuples(st.integers(-3000, 3000), st.integers(-3000, 3000)))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `abs`, `all`, `given`, `line_points`, `list`, `max`, `st.integers`, `st.tuples`, `zip`.

- **`test_image_format_from_path(name)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L192)) · decoradores: `given(st.text(max_size=80))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ImageFormat.from_path`, `Path`, `given`, `isinstance`, `st.text`.

- **`test_gallery_names(name)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L202)) · decoradores: `given(st.text(max_size=260))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryService._validate_name`, `given`, `len`, `st.text`, `value.strip`.

- **`test_export_destination_tricks(tmp_path_factory, trick, gallery_target)`** ([código](../tests/fuzz/test_fuzz_inputs.py#L217)) · decoradores: `pytest.mark.skipif(os.name != 'nt', reason='Windows path semantics'), given(st.sampled_from(_TRICKS), st.booleans())`
  Colabora mediante: `Path`, `gallery.mkdir`, `given`, `lower`, `pytest.mark.skipif`, `pytest.raises`, `replace`, `source.write_bytes`, `st.booleans`, `st.sampled_from`, `str`, `tmp_path_factory.mktemp`, `trick.format`, `upper`, `validate_export_destination`.

<a id="archivo-tests-test-doc-examples-py"></a>

## `tests/test_doc_examples.py`

[Archivo](../tests/test_doc_examples.py) · import: `tests.test_doc_examples`.

- **`test_doc_examples_are_generated_by_the_real_engine(tmp_path)`** ([código](../tests/test_doc_examples.py#L9))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `cv2.imread`, `endswith`, `generate`, `items`, `json.loads`, `len`, `read_text`, `set`, `str`.

- **`test_packaged_doc_manifest_matches_expected_dimensions()`** ([código](../tests/test_doc_examples.py#L27))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `all`, `json.loads`, `read_text`, `resolve`, `values`.

<a id="archivo-tests-test-document-py"></a>

## `tests/test_document.py`

[Archivo](../tests/test_document.py) · import: `tests.test_document`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`.

- **`sample_image()`** ([código](../tests/test_document.py#L10))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `np.arange`, `reshape`.

- **`test_one_hundred_operations_undo_redo_are_deterministic()`** ([código](../tests/test_document.py#L15))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `ToneOperation`, `document.commit`, `document.current.copy`, `document.redo`, `document.undo`, `np.testing.assert_array_equal`, `range`, `sample_image`.

- **`test_new_operation_after_undo_discards_redo_branch()`** ([código](../tests/test_document.py#L33))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `ToneOperation`, `document.commit`, `document.undo`, `len`, `sample_image`.

- **`test_restore_source_is_undoable()`** ([código](../tests/test_document.py#L43))
  Colabora mediante: `ImageDocument`, `OpenCVImageProcessor`, `ResetOperation`, `ToneOperation`, `document.commit`, `document.current.copy`, `document.undo`, `np.testing.assert_array_equal`, `sample_image`.

- **`test_documents_do_not_share_source_or_history()`** ([código](../tests/test_document.py#L54))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `first.commit`, `np.full`, `np.testing.assert_array_equal`, `sample_image`.

- **`test_parameterized_filter_is_deterministic_through_undo_redo()`** ([código](../tests/test_document.py#L64))
  Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `document.commit`, `document.current.copy`, `document.redo`, `document.undo`, `freeze_filter_parameters`, `np.testing.assert_array_equal`, `sample_image`.

<a id="archivo-tests-test-filter-settings-py"></a>

## `tests/test_filter_settings.py`

[Archivo](../tests/test_filter_settings.py) · import: `tests.test_filter_settings`.

Filter visibility is a persisted UI policy, not a processing format change.

Dependencias internas: `kernelft.application.settings_service`, `kernelft.domain.filter_catalog`, `kernelft.domain.filters`, `kernelft.domain.kernels`, `kernelft.domain.models`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

- **`_window(path)`** ([código](../tests/test_filter_settings.py#L23))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SettingsService`, `application.processEvents`, `create_application`, `window._show_page`, `window.settings_view.set_category`, `window.show`.

- **`test_filter_catalog_groups_cover_every_built_in_filter_and_preset()`** ([código](../tests/test_filter_settings.py#L36))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `grouped_names`, `index`, `set`.

- **`test_filter_choices_are_independent_and_persist_after_reopening(tmp_path)`** ([código](../tests/test_filter_settings.py#L43))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `isChecked`, `reopened.close`, `reopened.editor_inspector.filter_controls.selector.findData`, `reopened.editor_inspector.kernel_editor.preset_selector.findData`, `reopened.editor_inspector.zone_editor.filter_controls.selector.findData`, `reopened_controller.enabled_filter_specs`, `reopened_controller.selected_filter_for`, `view._apply`, `window.close`.

- **`test_change_all_can_hide_every_filter_without_disabling_custom_kernel(tmp_path)`** ([código](../tests/test_filter_settings.py#L73))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `len`, `view._apply`, `view._restore_draft`, `view.filter_apply_all.setChecked`, `window.close`, `window.editor_inspector.apply_filter_button.isEnabled`, `window.editor_inspector.kernel_editor.matrix.isEnabled`, `window.editor_inspector.kernel_editor.preset_selector.isEnabled`, `window.editor_inspector.zone_editor.apply_button.isEnabled`.

- **`test_empty_filter_states_are_centered_and_restore_when_enabled(tmp_path)`** ([código](../tests/test_filter_settings.py#L96))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `contentsRect`, `controls.height`, `controls.parameter_box.contentsRect`, `controls.parameter_box.height`, `controls.parameter_box.minimumHeight`, `controls.parameter_box.sizeHint`, `controls.selector_row.isVisible`, `controls.sizeHint`, `height`, `inspector.filter_controls.selector_row.isVisible`, `inspector.set_document_available`, `inspector.set_mode`, `kernel.matrix.isEnabled`, `kernel.preset_empty.alignment`, `kernel.preset_empty.geometry`, `kernel.preset_empty.height`, `kernel.preset_empty.isVisible`, `kernel.preset_empty.parentWidget`, `kernel.preset_row.isVisible`, `label.alignment`, `label.geometry`, `label.isVisible`, `right`, `view._apply`, `view._restore_draft`, `view.filter_apply_all.setChecked`, `window._show_page`, `window.close`, `window.resize`.

- **`test_parameter_visibility_is_independent_persistent_and_keeps_values(tmp_path)`** ([código](../tests/test_filter_settings.py#L150))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `controller.filter_operation`, `controller.parameters_visible`, `controller.set_filter_parameter`, `dict`, `inspector.filter_controls.compact_label.geometry`, `inspector.filter_controls.compact_label.isVisible`, `inspector.filter_controls.contentsRect`, `inspector.filter_controls.parameter_box.isVisible`, `inspector.kernel_editor.contentsRect`, `inspector.kernel_editor.matrix.isVisible`, `inspector.kernel_editor.parameters_hidden_label.geometry`, `inspector.kernel_editor.parameters_widget.isVisible`, `inspector.set_document_available`, `inspector.set_mode`, `inspector.zone_editor.filter_controls.parameter_box.isVisible`, `isChecked`, `reopened.close`, `reopened_controller.enabled_filter_specs`, `right`, `toolTip`, `view._apply`, `window._show_page`, `window.close`, `window.resize`.

- **`test_parameter_cancel_and_disabled_filters_remain_independent(tmp_path)`** ([código](../tests/test_filter_settings.py#L193))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `isChecked`, `reopened.close`, `reopened_controller.enabled_filter_specs`, `view._apply`, `view._cancel`, `window.close`.

- **`test_hiding_parameters_and_all_filters_keeps_three_modes_usable(tmp_path)`** ([código](../tests/test_filter_settings.py#L224))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `all`, `application.processEvents`, `check.isChecked`, `click`, `controller.enabled_filter_specs`, `controls.compact_label.isVisible`, `controls.empty_label.isVisible`, `controls.selector_row.isVisible`, `inspector.kernel_editor.matrix.isEnabled`, `inspector.kernel_editor.parameters_hidden_label.isVisible`, `inspector.kernel_editor.preset_empty.isVisible`, `inspector.set_document_available`, `inspector.set_mode`, `reopened.close`, `reopened.settings_view._filter_parameter_checks.values`, `reopened_controller.enabled_filter_specs`, `scroll.viewport`, `scroll.widget`, `view._apply`, `view._filter_parameter_checks.values`, `view.filter_apply_all.setChecked`, `width`, `window._show_page`, `window.close`, `window.resize`.

- **`test_selected_gabor_falls_back_safely_when_parameters_are_hidden(tmp_path)`** ([código](../tests/test_filter_settings.py#L266))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.filter_operation`, `controller.selected_filter_for`, `controller.set_filter`, `isChecked`, `view._apply`, `window.close`.

- **`test_filter_cancel_keeps_saved_visibility(tmp_path)`** ([código](../tests/test_filter_settings.py#L280))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `isChecked`, `path.exists`, `view._cancel`, `window.close`.

- **`test_change_all_propagates_matching_names_and_groups(tmp_path)`** ([código](../tests/test_filter_settings.py#L293))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `all`, `application.processEvents`, `click`, `isChecked`, `text`, `view.filter_apply_all.setChecked`, `window.close`.

- **`test_failed_filter_save_keeps_draft_and_runtime_unchanged(tmp_path, monkeypatch)`** ([código](../tests/test_filter_settings.py#L308))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `click`, `controller.enabled_filter_specs`, `controller.parameters_visible`, `isChecked`, `monkeypatch.setattr`, `path.exists`, `view._apply`, `window.close`.

- **`test_failed_filter_save_keeps_draft_and_runtime_unchanged.<local>.fail_save(_settings)`** ([código](../tests/test_filter_settings.py#L315))
  Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_selections_are_independent_and_hiding_filters_keeps_committed_history()`** ([código](../tests/test_filter_settings.py#L330))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterSettings`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `controller.accept_loaded`, `controller.configure_filter_visibility`, `controller.filter_operation`, `controller.pending_preview_operation`, `controller.set_active_mode`, `controller.set_filter`, `document.commit`, `document.current.copy`, `document.redo`, `document.undo`, `grouped_names`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`.

<a id="archivo-tests-test-gallery-py"></a>

## `tests/test_gallery.py`

[Archivo](../tests/test_gallery.py) · import: `tests.test_gallery`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.domain.models`, `kernelft.infrastructure.gallery_repository`, `kernelft.infrastructure.settings`.

- **`service_for(tmp_path: Path, legacy: Path | None=None)`** ([código](../tests/test_gallery.py#L13))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `GalleryService`, `JsonSettingsRepository`, `SqlAlchemyGalleryRepository`.

- **`image(value=80)`** ([código](../tests/test_gallery.py#L19))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `np.full`.

- **`test_pagination_search_dates_and_metadata_persist(tmp_path)`** ([código](../tests/test_gallery.py#L23))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `SaveGalleryRequest`, `astimezone`, `datetime.now`, `identifiers.append`, `image`, `len`, `range`, `repository.get`, `service.page`, `service.save`, `service.update_name`, `service_for`, `timedelta`.

- **`test_format_conversion_is_persistent_and_removes_old_file(tmp_path)`** ([código](../tests/test_gallery.py#L43))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `astimezone`, `datetime.now`, `image`, `old_path.exists`, `repository.get`, `service.convert_format`, `service.save`, `service_for`, `updated.file_path.exists`.

- **`test_legacy_import_is_idempotent_and_skips_corrupt_files(tmp_path)`** ([código](../tests/test_gallery.py#L54))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `cv2.imwrite`, `image`, `legacy.mkdir`, `service.import_legacy`, `service.page`, `service_for`, `str`, `write_bytes`.

- **`test_legacy_import_retries_after_temporary_read_failure(tmp_path, monkeypatch)`** ([código](../tests/test_gallery.py#L67))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `cv2.imwrite`, `image`, `legacy.mkdir`, `monkeypatch.setattr`, `service.import_legacy`, `service.page`, `service.settings_repository.load`, `service_for`, `str`.

- **`test_legacy_import_retries_after_temporary_read_failure.<local>.fail_once(path)`** ([código](../tests/test_gallery.py#L75))
  Puede lanzar explícitamente: `OSError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `OSError`, `checksum`.

<a id="archivo-tests-test-image-processor-py"></a>

## `tests/test_image_processor.py`

[Archivo](../tests/test_image_processor.py) · import: `tests.test_image_processor`.

Dependencias internas: `kernelft.infrastructure.image_processor`.

- **`test_all_filters_keep_bgr_shape_and_uint8()`** ([código](../tests/test_image_processor.py#L7))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `image.copy`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `processor.apply_filter`, `set`.

- **`test_all_filter_defaults_validate_and_parameters_change_results()`** ([código](../tests/test_image_processor.py#L19))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `dict`, `integers`, `np.array_equal`, `np.random.default_rng`, `processor.apply_filter`, `spec.normalize`.

- **`test_filter_parameters_reject_unsafe_values(name, parameters)`** ([código](../tests/test_image_processor.py#L44)) · decoradores: `pytest.mark.parametrize(('name', 'parameters'), [('Blur', {'radius': 0}), ('Blur', {'sigma_x': float('nan')}), ('Bilateral Filter', {'diameter': 2}), ('Edge Detection', {'low_thre…`
  Colabora mediante: `OpenCVImageProcessor`, `apply_filter`, `float`, `np.zeros`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_tone_lut_matches_previous_float_formula_within_one_level()`** ([código](../tests/test_image_processor.py#L50))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `actual.astype`, `astype`, `copy`, `expected.astype`, `image.astype`, `integers`, `np.abs`, `np.clip`, `np.max`, `np.random.default_rng`, `processor.apply_tone`.

- **`test_zone_filter_and_kernel_are_safe_on_small_images()`** ([código](../tests/test_image_processor.py#L63))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `frozenset`, `np.full`, `processor.apply_filter_to_cells`, `processor.apply_kernel`.

- **`test_zone_filter_uses_the_selected_filter_parameters()`** ([código](../tests/test_image_processor.py#L75))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `frozenset`, `integers`, `np.array_equal`, `np.random.default_rng`, `processor.apply_filter_to_cells`.

<a id="archivo-tests-test-infrastructure-py"></a>

## `tests/test_infrastructure.py`

[Archivo](../tests/test_infrastructure.py) · import: `tests.test_infrastructure`.

Dependencias internas: `kernelft.application.document`, `kernelft.application.gallery_service`, `kernelft.domain.models`, `kernelft.domain.operations`, `kernelft.infrastructure.gallery_repository`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.paths`, `kernelft.infrastructure.settings`.

- **`make_service(root: Path)`** ([código](../tests/test_infrastructure.py#L19))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `GalleryService`, `JsonSettingsRepository`, `SqlAlchemyGalleryRepository`.

- **`test_paths_and_settings_use_user_directories(tmp_path, monkeypatch)`** ([código](../tests/test_infrastructure.py#L25))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppPaths.create`, `AppSettings`, `AppearanceSettings`, `JsonSettingsRepository`, `monkeypatch.setattr`, `paths.cache_dir.is_dir`, `paths.config_dir.is_dir`, `paths.database_dir.is_dir`, `paths.gallery_dir.is_dir`, `repository.load`, `repository.save`.

- **`test_gallery_combines_format_date_and_sort_filters(tmp_path)`** ([código](../tests/test_infrastructure.py#L44))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `SaveGalleryRequest`, `astimezone`, `datetime.now`, `make_service`, `np.full`, `service.page`, `service.save`, `timedelta`.

- **`test_exact_page_boundaries(tmp_path, count, expected_pages)`** ([código](../tests/test_infrastructure.py#L59)) · decoradores: `pytest.mark.parametrize('count, expected_pages', [(0, 1), (1, 1), (20, 1), (21, 2), (40, 2), (41, 3)])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryItem`, `GalleryQuery`, `astimezone`, `datetime.now`, `make_service`, `pytest.mark.parametrize`, `range`, `repository.add`, `service.page`, `str`, `timedelta`.

- **`test_format_failure_keeps_original_file_and_metadata(tmp_path, monkeypatch)`** ([código](../tests/test_infrastructure.py#L74))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `astimezone`, `datetime.now`, `item.file_path.exists`, `make_service`, `monkeypatch.setattr`, `np.full`, `pytest.raises`, `repository.get`, `service.convert_format`, `service.save`.

- **`test_second_filter_uses_first_filter_result()`** ([código](../tests/test_infrastructure.py#L87))
  Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `document.commit`, `document.current.copy`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `processor.apply_filter`.

<a id="archivo-tests-test-installer-components-py"></a>

## `tests/test_installer_components.py`

[Archivo](../tests/test_installer_components.py) · import: `tests.test_installer_components`.

Installer components: the editor works without AI models, and the script ships each model only with its component (1.6: "with or without AI models").

Datos/constantes del módulo: `ROOT`, `ISS`.

Dependencias internas: `kernelft.infrastructure`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.neural_edge`, `kernelft.infrastructure.paths`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.ui.qt.app`, `kernelft.ui.qt.views.reconstruction_view`.

- **`test_install_types_and_ai_components_are_declared()`** ([código](../tests/test_installer_components.py#L16))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ISS.splitlines`, `l.startswith`, `next`, `re.search`.

- **`test_each_model_ships_only_with_its_component(folder, component)`** ([código](../tests/test_installer_components.py#L31)) · decoradores: `pytest.mark.parametrize('folder,component', [('bundled_model', 'ai\\neuraledge'), ('bundled_instructir', 'ai\\reconstruction'), ('bundled_planner', 'ai\\planner')])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ISS.splitlines`, `any`, `is_dir`, `l.startswith`, `next`, `pytest.mark.parametrize`.

- **`test_uninstall_keeps_user_data_unless_the_user_says_yes()`** ([código](../tests/test_installer_components.py#L42))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ISS.split`, `is_file`.

- **`test_editor_only_install_starts_and_explains_how_to_add_models(tmp_path, monkeypatch)`** ([código](../tests/test_installer_components.py#L49))
  Simulate the 'Editor only' type: no bundled model folders at all. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppPaths`, `InstructIRFiles.bundled`, `PlannerFiles.bundled`, `ReconstructionView`, `_build_runtime_services`, `create_application`, `directory.mkdir`, `manager.managed_default_sha256`, `monkeypatch.setattr`, `pytest.raises`, `runtime.prepare`, `view.close`.

<a id="archivo-tests-test-instructir-15-py"></a>

## `tests/test_instructir_15.py`

[Archivo](../tests/test_instructir_15.py) · import: `tests.test_instructir_15`.

The 1.5 reconstruction path must preserve image state and revision safety.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.inference_stop`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.instructir_wordpiece`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views.reconstruction_view`.

#### Clase `FakeInstructIR`

Base(s): `object`. [Código](../tests/test_instructir_15.py#L23).

- **`FakeInstructIR.__init__(self)`** ([código](../tests/test_instructir_15.py#L24))
  Actualiza estado: `self.calls`.

- **`FakeInstructIR.restore(self, image, prompt, *, cancel=None, token_limit=200)`** ([código](../tests/test_instructir_15.py#L27))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `astype`, `cancel.is_set`, `image.astype`, `np.minimum`, `self.calls.append`.

- **`_wait(app, predicate)`** ([código](../tests/test_instructir_15.py#L36))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

- **`test_free_text_preview_reused_on_apply_and_recorded_in_history(tmp_path)`** ([código](../tests/test_instructir_15.py#L45))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeInstructIR`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `_wait`, `controller.accept_loaded`, `coordinator.request`, `coordinator.select_model`, `create_application`, `document.redo`, `document.undo`, `gc.collect`, `hasattr`, `np.full`, `np.testing.assert_array_equal`, `runtime_reference`, `weakref.ref`, `window._present_document`, `window._show_page`, `window.close`, `window.reconstruction_view.message.text`, `window.reconstruction_view.prompt.setPlainText`, `window.reconstruction_view.set_model_status`.

- **`test_changed_image_discards_worker_result(tmp_path)`** ([código](../tests/test_instructir_15.py#L91))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeInstructIR`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `_wait`, `controller.accept_loaded`, `coordinator.failed.connect`, `coordinator.request`, `create_application`, `np.zeros`, `window._present_document`, `window.close`.

- **`test_ambiguous_and_unsupported_requests_do_not_run_visual_model(tmp_path)`** ([código](../tests/test_instructir_15.py#L111))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeInstructIR`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `controller.accept_loaded`, `coordinator.failed.connect`, `coordinator.request`, `create_application`, `len`, `np.zeros`, `window._present_document`, `window.close`.

- **`test_original_model_cannot_silently_claim_pixel_upscaling(tmp_path)`** ([código](../tests/test_instructir_15.py#L134))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeInstructIR`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `controller.accept_loaded`, `coordinator.failed.connect`, `coordinator.request`, `create_application`, `np.zeros`, `window._present_document`, `window.close`.

- **`test_repeated_prompts_chain_on_latest_image_and_history_compares_last_step(tmp_path)`** ([código](../tests/test_instructir_15.py#L152))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeInstructIR`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `_wait`, `controller.accept_loaded`, `coordinator.request`, `create_application`, `np.full`, `np.testing.assert_array_equal`, `view._history_dialog.close`, `view._history_dialog.isVisible`, `view.history_button.click`, `view.prompt.setPlainText`, `view.redo_button.click`, `view.undo_button.click`, `window._present_document`, `window._show_page`, `window.close`, `window.reconstruction_view.prompt.setPlainText`, `window.reconstruction_view.set_model_status`.

- **`test_unrecognized_artifact_is_rejected_before_onnx_load(tmp_path)`** ([código](../tests/test_instructir_15.py#L204))
  Colabora mediante: `InstructIRFiles.from_directory`, `pytest.raises`, `verify`, `write_bytes`.

- **`test_bundled_artifacts_and_instruction_limit()`** ([código](../tests/test_instructir_15.py#L212))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `BertWordPiece`, `InstructIRFiles.bundled`, `InstructIRRuntime.__new__`, `files.verify`, `len`, `pytest.raises`, `runtime.token_ids`.

- **`test_real_onnx_sessions_stay_loaded_across_restorations()`** ([código](../tests/test_instructir_15.py#L226))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `InstructIRFiles.bundled`, `InstructIRRuntime`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `runtime.restore`, `runtime.visual.get_session_options`.

- **`test_stop_token_terminates_running_onnx_options()`** ([código](../tests/test_instructir_15.py#L237))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `InferenceStop`, `stop.run_options`, `stop.set`.

- **`test_preview_counter_and_difference_show_actual_pixel_change(tmp_path)`** ([código](../tests/test_instructir_15.py#L246))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `BertWordPiece`, `InstructIRFiles.bundled`, `InstructIRRuntime.__new__`, `ReconstructionView`, `create_application`, `len`, `np.full_like`, `np.testing.assert_array_equal`, `np.zeros`, `np.zeros_like`, `original.copy`, `runtime.token_ids`, `view.close`, `view.compare.currentIndex`, `view.compare.setCurrentIndex`, `view.comparison_stats.text`, `view.message.text`, `view.preview_button.isEnabled`, `view.prompt.setPlainText`, `view.set_document`, `view.set_model_status`, `view.set_token_limit`, `view.show_preview`, `view.token_limit_label.text`.

- **`test_preview_export_cannot_replace_source(tmp_path, monkeypatch)`** ([código](../tests/test_instructir_15.py#L273))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ReconstructionView`, `create_application`, `monkeypatch.setattr`, `np.full`, `source.read_bytes`, `source.write_bytes`, `view._export`, `view.close`, `view.message.text`, `view.set_document`, `view.show_preview`.

- **`test_cancelled_inference_never_enters_history(tmp_path)`** ([código](../tests/test_instructir_15.py#L288))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SlowFake`, `_wait`, `controller.accept_loaded`, `coordinator.cancel`, `coordinator.request`, `create_application`, `np.zeros`, `window._present_document`, `window.close`.

#### Clase `test_cancelled_inference_never_enters_history.<local>.SlowFake`

Base(s): `FakeInstructIR`. [Código](../tests/test_instructir_15.py#L296).

- **`test_cancelled_inference_never_enters_history.<local>.SlowFake.restore(self, image, prompt, *, cancel=None, token_limit=200)`** ([código](../tests/test_instructir_15.py#L297))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `restore`, `super`, `time.sleep`.

- **`test_changed_token_limit_discards_running_result(tmp_path)`** ([código](../tests/test_instructir_15.py#L311))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SlowFake`, `_wait`, `controller.accept_loaded`, `coordinator.configure_token_limit`, `coordinator.request`, `create_application`, `np.zeros`, `window._present_document`, `window.close`.

#### Clase `test_changed_token_limit_discards_running_result.<local>.SlowFake`

Base(s): `FakeInstructIR`. [Código](../tests/test_instructir_15.py#L319).

- **`test_changed_token_limit_discards_running_result.<local>.SlowFake.restore(self, image, prompt, *, cancel=None, token_limit=200)`** ([código](../tests/test_instructir_15.py#L320))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `restore`, `super`, `time.sleep`.

<a id="archivo-tests-test-neural-edge-py"></a>

## `tests/test_neural_edge.py`

[Archivo](../tests/test_neural_edge.py) · import: `tests.test_neural_edge`.

Dependencias internas: `kernelft.application.document`, `kernelft.application.settings_service`, `kernelft.domain.models`, `kernelft.domain.neural_edge`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.neural_edge`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`, `kernelft.ui.qt.views.neural_edge_view`, `kernelft.ui.qt.visual_system`.

- **`_contract(digest: str) -> dict[str, object]`** ([código](../tests/test_neural_edge.py#L32))
  Devuelve `dict[str, object]`.

- **`_install(tmp_path: Path)`** ([código](../tests/test_neural_edge.py#L59))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `NeuralEdgeModelManager`, `_contract`, `contract.write_text`, `hashlib.sha256`, `hexdigest`, `json.dumps`, `manager.install`, `source.read_bytes`, `source.write_bytes`.

- **`test_parameters_reject_soft_or_unbounded_product_controls() -> None`** ([código](../tests/test_neural_edge.py#L69))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `NeuralEdgeParameters.preset`, `NeuralEdgeParameters.refined`, `pytest.raises`.

- **`test_versioned_interpretations_keep_balanced_contract() -> None`** ([código](../tests/test_neural_edge.py#L81))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.preset`, `NeuralEdgeParameters.refined`.

- **`test_rgb_guidance_detects_an_isoluminant_chromatic_boundary() -> None`** ([código](../tests/test_neural_edge.py#L92))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `all`, `build_rgb_guidance`, `float`, `max`, `np.isfinite`, `np.zeros`, `pytest.approx`.

- **`test_compositor_copies_only_original_bgr_pixels_bit_for_bit() -> None`** ([código](../tests/test_neural_edge.py#L104))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `any`, `compose_rgb_edges`, `integers`, `np.any`, `np.ones`, `np.random.default_rng`, `np.testing.assert_array_equal`, `np.zeros`, `selected.sum`.

- **`test_model_manager_installs_immutable_checksum_addressed_artifact(tmp_path: Path) -> None`** ([código](../tests/test_neural_edge.py#L122))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_install`, `installed.model_path.write_bytes`, `manager.managed_default_sha256`, `manager.resolve`, `manager.set_managed_default`, `pytest.raises`.

- **`test_preparation_reuses_session_but_never_bypasses_inference_integrity(tmp_path, monkeypatch)`** ([código](../tests/test_neural_edge.py#L133))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `OnnxNeuralEdgeRuntime`, `_install`, `installed.model_path.write_bytes`, `len`, `monkeypatch.setattr`, `np.zeros`, `pytest.raises`, `runtime.prepare`, `runtime.process`.

- **`test_preparation_reuses_session_but_never_bypasses_inference_integrity.<local>.resolve(digest)`** ([código](../tests/test_neural_edge.py#L138))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `original_resolve`, `resolutions.append`.

- **`test_preparation_reuses_session_but_never_bypasses_inference_integrity.<local>.session_factory(path, threads)`** ([código](../tests/test_neural_edge.py#L144))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `object`, `sessions.append`.

- **`test_tiled_runtime_uses_probability_cache_and_preserves_rgb(tmp_path: Path) -> None`** ([código](../tests/test_neural_edge.py#L158))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `OnnxNeuralEdgeRuntime`, `_install`, `any`, `np.any`, `np.testing.assert_array_equal`, `np.zeros`, `runtime.process`.

#### Clase `test_tiled_runtime_uses_probability_cache_and_preserves_rgb.<local>.Session`

Base(s): `object`. [Código](../tests/test_neural_edge.py#L161).

- **`test_tiled_runtime_uses_probability_cache_and_preserves_rgb.<local>.Session.run(self, output_names, feeds)`** ([código](../tests/test_neural_edge.py#L164))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `max`.

- **`test_neural_cache_byte_budget_and_session_lru(tmp_path)`** ([código](../tests/test_neural_edge.py#L189))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OnnxNeuralEdgeRuntime`, `_install`, `image.copy`, `len`, `list`, `np.zeros`, `replace`, `runtime._cache.values`, `runtime._session`, `runtime.probability`, `sum`.

#### Clase `test_neural_cache_byte_budget_and_session_lru.<local>.Session`

Base(s): `object`. [Código](../tests/test_neural_edge.py#L194).

- **`test_neural_cache_byte_budget_and_session_lru.<local>.Session.run(self, output_names, feeds)`** ([código](../tests/test_neural_edge.py#L195))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`, `max`.

- **`test_forced_neural_checkpoint_makes_redo_independent_of_runtime() -> None`** ([código](../tests/test_neural_edge.py#L225))
  Colabora mediante: `ImageDocument`, `NeuralEdgeOperation`, `NeuralEdgeParameters`, `OpenCVImageProcessor`, `Runtime`, `document.commit_precomputed`, `document.redo`, `document.undo`, `np.full`, `np.testing.assert_array_equal`, `operation.apply`.

#### Clase `test_forced_neural_checkpoint_makes_redo_independent_of_runtime.<local>.Runtime`

Base(s): `object`. [Código](../tests/test_neural_edge.py#L228).

- **`test_forced_neural_checkpoint_makes_redo_independent_of_runtime.<local>.Runtime.process(self, image, parameters, **kwargs)`** ([código](../tests/test_neural_edge.py#L232))
  Puede lanzar explícitamente: `RuntimeError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `RuntimeError`, `np.zeros_like`.

- **`test_neural_edge_is_an_independent_page_below_shortcuts() -> None`** ([código](../tests/test_neural_edge.py#L252))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `layout.indexOf`, `window.close`, `window.findChild`, `window.navigation_panel.layout`, `window.neural_edge_navigation_button.click`, `window.neural_edge_view.preview_button.isEnabled`, `window.page_stack.currentWidget`, `window.show`.

- **`test_settings_imports_custom_model_as_draft_and_persists_sha(tmp_path: Path) -> None`** ([código](../tests/test_neural_edge.py#L269))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MemorySettingsRepository`, `SettingsService`, `SettingsView`, `_install`, `application.processEvents`, `create_application`, `view._value_for`, `view.apply_draft`, `view.close`, `view.install_neural_edge_model`, `view.model_jobs.wait_for_done`.

- **`test_qt_neural_edge_apply_commits_full_resolution_result(tmp_path: Path) -> None`** ([código](../tests/test_neural_edge.py#L290))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AiSettings`, `AppSettings`, `MainWindow`, `MemorySettingsRepository`, `NeuralEdgeParameters`, `OnnxNeuralEdgeRuntime`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `SettingsService`, `_install`, `any`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `np.any`, `np.testing.assert_array_equal`, `np.zeros`, `window._neural_apply_requested`, `window._present_document`, `window._show_page`, `window.close`, `window.neural_edge_coordinator.wait_for_done`, `window.neural_edge_view.apply_button.isEnabled`.

#### Clase `test_qt_neural_edge_apply_commits_full_resolution_result.<local>.Session`

Base(s): `object`. [Código](../tests/test_neural_edge.py#L294).

- **`test_qt_neural_edge_apply_commits_full_resolution_result.<local>.Session.run(self, output_names, feeds)`** ([código](../tests/test_neural_edge.py#L295))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `max`.

- **`test_refined_compositor_matches_approved_study_and_preserves_rgb()`** ([código](../tests/test_neural_edge.py#L338))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.refined`, `astype`, `blank.any`, `build_rgb_guidance`, `compose_rgb_edges`, `cv2.dilate`, `cv2.getStructuringElement`, `integers`, `mask_from`, `np.ones`, `np.random.default_rng`, `np.testing.assert_array_equal`, `np.zeros_like`, `random`, `thin.astype`, `thin_response`.

- **`test_balanced_is_pixel_identical_to_original_thin_v2_values()`** ([código](../tests/test_neural_edge.py#L357))
  Colabora mediante: `NeuralEdgeParameters`, `NeuralEdgeParameters.preset`, `build_rgb_guidance`, `compose_rgb_edges`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `random`.

- **`test_refined_preview_apply_share_512_cache_and_honor_cached_cancellation(tmp_path)`** ([código](../tests/test_neural_edge.py#L371))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `NeuralEdgeParameters.preset`, `NeuralEdgeParameters.refined`, `OnnxNeuralEdgeRuntime`, `_install`, `all`, `event.set`, `integers`, `len`, `np.random.default_rng`, `np.testing.assert_array_equal`, `pytest.raises`, `runtime.process`.

#### Clase `test_refined_preview_apply_share_512_cache_and_honor_cached_cancellation.<local>.Session`

Base(s): `object`. [Código](../tests/test_neural_edge.py#L376).

- **`test_refined_preview_apply_share_512_cache_and_honor_cached_cancellation.<local>.Session.run(self, outputs, feeds)`** ([código](../tests/test_neural_edge.py#L377))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`, `max`.

- **`test_refined_ui_export_embeds_configuration_and_exact_rgb(tmp_path, monkeypatch)`** ([código](../tests/test_neural_edge.py#L398))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.refined`, `NeuralEdgeView`, `QImage`, `app.processEvents`, `create_application`, `cv2.imread`, `integers`, `json.loads`, `m11`, `monkeypatch.setattr`, `np.random.default_rng`, `np.testing.assert_array_equal`, `str`, `text`, `view._export_png`, `view._toggle_zoom`, `view.close`, `view.compare.setCurrentIndex`, `view.export_button.isEnabled`, `view.image_view.transform`, `view.parameters`, `view.resize`, `view.set_document`, `view.show`, `view.show_preview`, `view.threshold.setValue`.

- **`test_interpretation_switch_refreshes_ready_preview_and_tracks_values()`** ([código](../tests/test_neural_edge.py#L426))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.preset`, `NeuralEdgeView`, `QSignalSpy`, `app.processEvents`, `create_application`, `np.full`, `requests.at`, `requests.count`, `view.close`, `view.export_button.isEnabled`, `view.interpretation.findData`, `view.interpretation.setCurrentIndex`, `view.parameters`, `view.preset_description.text`, `view.set_document`, `view.set_model_status`, `view.show_preview`.

- **`test_interpretation_rollback_restores_original_balanced_controls()`** ([código](../tests/test_neural_edge.py#L446))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.refined`, `NeuralEdgeView`, `create_application`, `view.close`, `view.interpretation.parent`, `view.parameters`, `view.preset_button.text`.

<a id="archivo-tests-test-neural-edge-bundled-py"></a>

## `tests/test_neural_edge_bundled.py`

[Archivo](../tests/test_neural_edge_bundled.py) · import: `tests.test_neural_edge_bundled`.

Bundled PiDi-Edge model, the preprocessing contracts, per-model presets and upgrade.

Datos/constantes del módulo: `ROOT`, `BUNDLED`, `V1_SHA256`, `UNION_SHA256`, `GUIDED`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.neural_edge`, `kernelft.infrastructure`, `kernelft.infrastructure.files`, `kernelft.infrastructure.neural_edge`.

- **`_contract(**changes) -> dict`** ([código](../tests/test_neural_edge_bundled.py#L27))
  Devuelve `dict`. Colabora mediante: `json.loads`, `read_text`.

- **`test_bundled_contract_is_pidi_edge_and_matches_its_weights()`** ([código](../tests/test_neural_edge_bundled.py#L31))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeModelContract.read`, `sha256_file`.

- **`test_rgb_input_is_the_image_itself_in_rgb_order()`** ([código](../tests/test_neural_edge_bundled.py#L41))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `build_rgb`, `image.astype`, `np.allclose`, `np.zeros`, `pytest.raises`, `support.any`.

- **`test_contract_rejects_channels_that_do_not_match_the_preprocessing(changes)`** ([código](../tests/test_neural_edge_bundled.py#L58)) · decoradores: `pytest.mark.parametrize('changes', [{'input_channels': GUIDED}, {'preprocessing_id': PREPROCESSING_V2_ID}, {'support_threshold': 0.03}, {'preprocessing_id': 'unknown'}])`
  Colabora mediante: `NeuralEdgeModelContract.from_mapping`, `_contract`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_graph_channels_must_match_the_contract(tmp_path)`** ([código](../tests/test_neural_edge_bundled.py#L63))
  Colabora mediante: `NeuralEdgeModelManager`, `_contract`, `guided.write_text`, `install`, `json.dumps`, `pytest.importorskip`, `pytest.raises`.

- **`test_guidance_v2_uses_fixed_normalization_and_rgb_order()`** ([código](../tests/test_neural_edge_bundled.py#L71))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `build_rgb_guidance_v2`, `features.max`, `features.min`, `max`, `np.allclose`, `np.zeros`.

- **`test_guidance_v2_does_not_depend_on_image_statistics()`** ([código](../tests/test_neural_edge_bundled.py#L85))
  Unlike v1 (per-image percentile), adding content elsewhere must not rescale a guide. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `base.copy`, `build_rgb_guidance_v2`, `np.allclose`, `np.full`.

- **`test_presets_come_from_the_model_or_fall_back_to_legacy()`** ([código](../tests/test_neural_edge_bundled.py#L96))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters.preset`, `pytest.raises`.

- **`test_runtime_runs_the_bundled_model_and_remembers_its_contract(tmp_path)`** ([código](../tests/test_neural_edge_bundled.py#L104))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeModelManager`, `OnnxNeuralEdgeRuntime`, `all`, `astype`, `manager.install`, `np.isfinite`, `np.random.default_rng`, `probability.max`, `probability.min`, `pytest.importorskip`, `random`, `runtime.preprocessing_id`, `runtime.preset_table`, `runtime.probability`.

#### Clase `_Settings`

Base(s): `object`. [Código](../tests/test_neural_edge_bundled.py#L119).

- **`_Settings.__init__(self, settings: AppSettings)`** ([código](../tests/test_neural_edge_bundled.py#L120))
  Actualiza estado: `self.value`.

- **`_Settings.load(self)`** ([código](../tests/test_neural_edge_bundled.py#L123))
  Devuelve un resultado calculado o una decisión de salida.

- **`_Settings.save(self, settings)`** ([código](../tests/test_neural_edge_bundled.py#L126))
  Actualiza estado: `self.value`.

- **`test_upgrade_moves_only_users_of_the_previous_bundled_model(tmp_path, previous, source, expected_new)`** ([código](../tests/test_neural_edge_bundled.py#L136)) · decoradores: `pytest.mark.parametrize('previous,source,expected_new', [(V1_SHA256, 'managed', True), (UNION_SHA256, 'managed', True), ('a' * 64, 'managed', False), (UNION_SHA256, 'custom', Fals…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppSettings`, `NeuralEdgeModelManager`, `_Settings`, `bundled_model.seed_model`, `json.loads`, `manager.managed_default_sha256`, `pytest.mark.parametrize`, `read_text`, `replace`.

- **`test_old_history_models_keep_replaying_with_their_own_preprocessing(tmp_path, preprocessing, support, presets)`** ([código](../tests/test_neural_edge_bundled.py#L152)) · decoradores: `pytest.mark.parametrize('preprocessing,support,presets', [(PREPROCESSING_ID, 0.03, None), (PREPROCESSING_V2_ID, 0.0, {'balanced': [0.85, 0.5]})])`
  Guided models installed by earlier releases still resolve and receive six channels. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeModelManager`, `OnnxNeuralEdgeRuntime`, `_contract`, `json.dumps`, `manager.install`, `np.zeros`, `payload.pop`, `pytest.mark.parametrize`, `runtime.probability`, `shutil.copy`, `write_text`.

#### Clase `test_old_history_models_keep_replaying_with_their_own_preprocessing.<local>.Session`

Base(s): `object`. [Código](../tests/test_neural_edge_bundled.py#L164).

- **`test_old_history_models_keep_replaying_with_their_own_preprocessing.<local>.Session.run(self, _outputs, feeds)`** ([código](../tests/test_neural_edge_bundled.py#L165))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `np.zeros`, `seen.append`.

<a id="archivo-tests-test-neural-edge-refinement-study-py"></a>

## `tests/test_neural_edge_refinement_study.py`

[Archivo](../tests/test_neural_edge_refinement_study.py) · import: `tests.test_neural_edge_refinement_study`.

- **`test_hysteresis_keeps_connected_weak_edge_and_rejects_island()`** ([código](../tests/test_neural_edge_refinement_study.py#L6))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `all`, `mask.sum`, `mask_from`, `np.zeros`.

- **`test_flat_response_cannot_become_full_mask()`** ([código](../tests/test_neural_edge_refinement_study.py#L16))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `any`, `mask_from`, `np.full`, `thin_response`.

- **`test_tiles_cover_entire_odd_sized_axis()`** ([código](../tests/test_neural_edge_refinement_study.py#L22))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `covered.all`, `np.zeros`, `positions`.

- **`test_procedural_target_tracks_visible_color_transitions()`** ([código](../tests/test_neural_edge_refinement_study.py#L28))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `fixture`, `np.any`, `np.array_equal`, `np.zeros`.

<a id="archivo-tests-test-preview-cache-py"></a>

## `tests/test_preview_cache.py`

[Archivo](../tests/test_preview_cache.py) · import: `tests.test_preview_cache`.

Dependencias internas: `kernelft.infrastructure.preview_cache`, `kernelft.infrastructure.resource_budget`.

- **`test_preview_cache_hits_and_file_replacement(tmp_path)`** ([código](../tests/test_preview_cache.py#L9))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `PreviewCache`, `cache.close`, `cache.read`, `len`, `np.all`, `path.write_bytes`.

- **`test_preview_cache_hits_and_file_replacement.<local>.read(path)`** ([código](../tests/test_preview_cache.py#L13))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`, `len`, `np.full`, `path.read_bytes`.

- **`test_preview_lru_byte_limit_and_resize(tmp_path)`** ([código](../tests/test_preview_cache.py#L31))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `PreviewCache`, `cache.read`, `len`, `path.touch`, `range`, `single.read`, `str`, `tiny.read`.

- **`test_preview_lru_byte_limit_and_resize.<local>.read(path)`** ([código](../tests/test_preview_cache.py#L34))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`, `np.zeros`.

- **`test_changed_during_decode_is_not_cached(tmp_path)`** ([código](../tests/test_preview_cache.py#L57))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `PreviewCache`, `cache.read`, `path.write_bytes`.

- **`test_changed_during_decode_is_not_cached.<local>.read(path)`** ([código](../tests/test_preview_cache.py#L60))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `np.zeros`, `path.write_bytes`.

- **`test_optional_native_cpu_budget(monkeypatch)`** ([código](../tests/test_preview_cache.py#L68))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `configure_native_cpu`, `inference_threads`, `monkeypatch.delenv`, `monkeypatch.setattr`, `monkeypatch.setenv`, `pytest.raises`.

<a id="archivo-tests-test-preview-history-py"></a>

## `tests/test_preview_history.py`

[Archivo](../tests/test_preview_history.py) · import: `tests.test_preview_history`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`.

- **`test_repeated_tone_previews_do_not_create_history_entries()`** ([código](../tests/test_preview_history.py#L8))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ImageDocument`, `OpenCVImageProcessor`, `ToneOperation`, `document.commit`, `document.preview_operation`, `float`, `len`, `np.full`, `np.testing.assert_array_equal`, `range`.

- **`test_discarding_preview_keeps_current_image_and_history_unchanged()`** ([código](../tests/test_preview_history.py#L24))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ImageDocument`, `OpenCVImageProcessor`, `ToneOperation`, `document.clear_preview`, `document.preview_operation`, `np.full`, `np.testing.assert_array_equal`.

<a id="archivo-tests-test-preview-queue-py"></a>

## `tests/test_preview_queue.py`

[Archivo](../tests/test_preview_queue.py) · import: `tests.test_preview_queue`.

Dependencias internas: `kernelft.application.preview_queue`.

- **`test_latest_request_slot_keeps_one_active_and_only_the_latest_pending()`** ([código](../tests/test_preview_queue.py#L4))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `range`, `slot.complete`, `slot.offer`.

- **`test_latest_request_slot_can_cancel_stale_pending_work()`** ([código](../tests/test_preview_queue.py#L18))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `slot.cancel_pending`, `slot.complete`, `slot.offer`.

<a id="archivo-tests-test-processing-baseline-py"></a>

## `tests/test_processing_baseline.py`

[Archivo](../tests/test_processing_baseline.py) · import: `tests.test_processing_baseline`.

Immutable mathematical baseline captured before the Qt frontend was added.

Dependencias internas: `kernelft.domain.filters`, `kernelft.domain.operations`, `kernelft.domain.selections`, `kernelft.infrastructure.image_processor`.

- **`_digest(image: np.ndarray) -> str`** ([código](../tests/test_processing_baseline.py#L20))
  Devuelve `str`. Colabora mediante: `hexdigest`, `image.tobytes`, `sha256`.

- **`test_pre_qt_processing_hashes_remain_exact()`** ([código](../tests/test_processing_baseline.py#L24))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `KernelOperation`, `MaskFilterOperation`, `OpenCVImageProcessor`, `PackedMask.from_array`, `ToneOperation`, `ZoneFilterOperation`, `_digest`, `apply`, `astype`, `freeze_filter_parameters`, `frozenset`, `np.indices`, `np.stack`, `np.zeros`.

<a id="archivo-tests-test-product-workflows-py"></a>

## `tests/test_product_workflows.py`

[Archivo](../tests/test_product_workflows.py) · import: `tests.test_product_workflows`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.application.image_export`, `kernelft.application.settings_service`, `kernelft.domain.models`, `kernelft.infrastructure.gallery_repository`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

- **`gallery_at(path)`** ([código](../tests/test_product_workflows.py#L26))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `GalleryService`, `JsonSettingsRepository`, `SqlAlchemyGalleryRepository`.

- **`save(service, value)`** ([código](../tests/test_product_workflows.py#L31))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `SaveGalleryRequest`, `astimezone`, `datetime.now`, `np.full`, `service.save`.

- **`wait(app, predicate)`** ([código](../tests/test_product_workflows.py#L36))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

- **`test_export_formats_unicode_and_no_source_mutation(tmp_path, fmt)`** ([código](../tests/test_product_workflows.py#L46)) · decoradores: `pytest.mark.parametrize('fmt', list(ImageFormat))`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ExportRequest`, `ImageExportService`, `copy_path.read_bytes`, `cv2.imdecode`, `image.copy`, `integers`, `list`, `np.frombuffer`, `np.random.default_rng`, `np.testing.assert_array_equal`, `path.read_bytes`, `pytest.mark.parametrize`, `pytest.raises`, `service.save`, `tmp_path.glob`.

- **`test_permanent_delete_requires_trash_and_keeps_external_sources(tmp_path)`** ([código](../tests/test_product_workflows.py#L69))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `external.exists`, `external.write_bytes`, `gallery_at`, `item.file_path.exists`, `item.file_path.read_bytes`, `pytest.raises`, `save`, `service.delete_permanently`, `service.repository.get`, `service.repository.is_trashed`, `service.set_trashed`.

- **`test_format_conversion_rejects_external_and_other_gallery_files(tmp_path)`** ([código](../tests/test_product_workflows.py#L90))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `exists`, `external.write_bytes`, `gallery_at`, `item.file_path.read_bytes`, `pytest.raises`, `save`, `service.convert_format`, `unsafe_path.exists`.

- **`test_delete_file_failure_keeps_record_and_db_failure_is_retryable(tmp_path, monkeypatch)`** ([código](../tests/test_product_workflows.py#L108))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `context.setattr`, `gallery_at`, `item.file_path.exists`, `monkeypatch.context`, `pytest.raises`, `save`, `service.delete_permanently`, `service.repository.get`, `service.repository.is_trashed`, `service.set_trashed`.

- **`test_delete_file_failure_keeps_record_and_db_failure_is_retryable.<local>.fail_file(path, *args, **kwargs)`** ([código](../tests/test_product_workflows.py#L113))
  Puede lanzar explícitamente: `PermissionError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `PermissionError`, `original_unlink`.

- **`test_recent_theme_queue_persistence_dedup_and_write_failure(tmp_path, monkeypatch)`** ([código](../tests/test_product_workflows.py#L131))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `SettingsService`, `monkeypatch.setattr`, `pytest.raises`, `replace`, `repo.load`, `service.apply_category`.

- **`test_recent_theme_preview_cancel_and_quick_choice_preserve_document(tmp_path)`** ([código](../tests/test_product_workflows.py#L145))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `SettingsService`, `click`, `controller.accept_loaded`, `create_application`, `np.full`, `np.testing.assert_array_equal`, `view.appearance_theme.findData`, `view.appearance_theme.setCurrentIndex`, `view.apply_draft`, `view.discard_draft`, `window._present_document`, `window._show_page`, `window.close`.

- **`test_gallery_checkbox_pages_restore_delete_and_cancel(tmp_path, monkeypatch)`** ([código](../tests/test_product_workflows.py#L174))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `all`, `create_application`, `gallery_at`, `item.file_path.exists`, `len`, `monkeypatch.setattr`, `range`, `save`, `service.page`, `set`, `view._next_page`, `view.batch_delete_button.click`, `view.batch_trash_button.click`, `view.select_page_button.click`, `view.trash_toggle.click`, `wait`, `window._show_page`, `window.close`.

- **`test_editor_and_gallery_export_full_resolution_snapshot(tmp_path, monkeypatch)`** ([código](../tests/test_product_workflows.py#L213))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `SaveGalleryRequest`, `astimezone`, `controller.accept_loaded`, `create_application`, `cv2.imread`, `datetime.now`, `gallery_at`, `monkeypatch.setattr`, `np.full`, `np.testing.assert_array_equal`, `original.copy`, `service.save`, `str`, `toString`, `wait`, `window._present_document`, `window._show_page`, `window.close`, `window.editor_preview.export_button.click`, `window.export_action.shortcut`, `window.export_action.trigger`.

<a id="archivo-tests-test-qt-docs-py"></a>

## `tests/test_qt_docs.py`

[Archivo](../tests/test_qt_docs.py) · import: `tests.test_qt_docs`.

Dependencias internas: `kernelft.ui.documentation`, `kernelft.ui.qt.app`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views.docs_view`.

- **`test_docs_page_reuses_topics_and_navigation_contract()`** ([código](../tests/test_qt_docs.py#L14))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `body.text`, `create_application`, `property`, `tuple`, `window._show_page`, `window.close`, `window.docs_view.findChild`, `window.page_stack.currentIndex`, `window.show`.

- **`test_docs_topic_selection_updates_scroll_target_and_footer()`** ([código](../tests/test_qt_docs.py#L32))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `click`, `create_application`, `property`, `window._show_page`, `window.close`, `window.show`, `window.status_context_label.text`.

- **`test_docs_back_returns_to_editor_without_touching_document()`** ([código](../tests/test_qt_docs.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `window._show_page`, `window.close`, `window.docs_view.back_button.click`, `window.page_stack.currentIndex`, `window.show`.

- **`test_docs_tab_order_and_minimum_viewport_stay_usable()`** ([código](../tests/test_qt_docs.py#L59))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClick`, `application.focusWidget`, `application.processEvents`, `create_application`, `list`, `maximum`, `setFocus`, `window._show_page`, `window.close`, `window.docs_view._topic_buttons.values`, `window.docs_view.content_scroll.horizontalScrollBar`, `window.resize`, `window.show`.

- **`test_docs_builds_one_page_at_a_time_and_reuses_it()`** ([código](../tests/test_qt_docs.py#L90))
  1.6: pages are built on first visit (startup no longer decodes every example image). Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DocsView`, `application.processEvents`, `create_application`, `set`, `view.close`, `view.content_scroll.widget`, `view.findChild`, `view.set_topic`, `view.show`.

- **`test_docs_previous_next_and_chapters_follow_reading_order()`** ([código](../tests/test_qt_docs.py#L107))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DocsView`, `application.processEvents`, `create_application`, `view.close`, `view.next_button.click`, `view.next_button.isEnabled`, `view.previous_button.isEnabled`, `view.set_topic`, `view.show`.

- **`test_docs_reference_is_collapsed_and_topics_open_in_windows()`** ([código](../tests/test_qt_docs.py#L124))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DocsView`, `application.processEvents`, `body.isVisible`, `create_application`, `first.close`, `first.findChild`, `first.findChildren`, `first.isModal`, `first.isVisible`, `join`, `label.text`, `second.close`, `second.isVisible`, `toggle.click`, `view.close`, `view.findChild`, `view.open_window`, `view.set_topic`, `view.show`.

<a id="archivo-tests-test-qt-edit-coordinator-py"></a>

## `tests/test_qt_edit_coordinator.py`

[Archivo](../tests/test_qt_edit_coordinator.py) · import: `tests.test_qt_edit_coordinator`.

Dependencias internas: `kernelft.domain.adjustments`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`.

- **`_wait_for_signal(application, spy: QSignalSpy, timeout: float=1.5) -> bool`** ([código](../tests/test_qt_edit_coordinator.py#L19))
  Devuelve `bool`. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`_source() -> np.ndarray`** ([código](../tests/test_qt_edit_coordinator.py#L28))
  Devuelve `np.ndarray`. Colabora mediante: `astype`, `np.indices`, `np.stack`.

- **`test_tone_control_contract_is_shared_with_the_domain_model()`** ([código](../tests/test_qt_edit_coordinator.py#L40))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción.

- **`test_qt_document_controller_builds_existing_operations_and_validates_values()`** ([código](../tests/test_qt_edit_coordinator.py#L45))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CompositeOperation`, `FilterOperation`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `ToneOperation`, `_source`, `controller.accept_loaded`, `controller.filter_commit_operation`, `controller.filter_operation`, `controller.pending_preview_operation`, `controller.set_filter`, `controller.set_filter_parameter`, `controller.set_tone_value`, `controller.tone_operation`, `np.array_equal`, `operation.apply`, `processor.apply_filter`, `pytest.raises`.

#### Clase `DelayedOperation`

Base(s): `object`. [Código](../tests/test_qt_edit_coordinator.py#L77).

- **`DelayedOperation.__init__(self, label: str, value: int, delay: float) -> None`** ([código](../tests/test_qt_edit_coordinator.py#L78))
  Actualiza estado: `self.delay`, `self.label`, `self.value`.

- **`DelayedOperation.apply(self, image, source, processor)`** ([código](../tests/test_qt_edit_coordinator.py#L83))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `np.full_like`, `time.sleep`.

- **`test_qt_edit_preview_is_non_mutating_and_latest_result_wins()`** ([código](../tests/test_qt_edit_coordinator.py#L89))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DelayedOperation`, `OpenCVImageProcessor`, `Path`, `QSignalSpy`, `QtDocumentController`, `QtEditCoordinator`, `_source`, `_wait_for_signal`, `application.processEvents`, `controller.accept_loaded`, `coordinator.close`, `coordinator.schedule_preview`, `coordinator.wait_for_done`, `create_application`, `np.all`, `np.array_equal`, `ready.at`, `ready.count`.

- **`test_qt_edit_commit_uses_shared_document_and_resets_only_matching_draft()`** ([código](../tests/test_qt_edit_coordinator.py#L115))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `Path`, `QSignalSpy`, `QtDocumentController`, `QtEditCoordinator`, `_source`, `_wait_for_signal`, `committed.count`, `controller.accept_loaded`, `controller.filter_commit_operation`, `controller.set_filter`, `controller.set_filter_parameter`, `controller.set_tone_value`, `controller.tone_commit_operation`, `coordinator.close`, `coordinator.request_commit`, `create_application`, `np.array_equal`, `operation.apply`, `tone.apply`.

- **`test_edit_coordinator_closes_after_worker_finishes_before_signal_delivery()`** ([código](../tests/test_qt_edit_coordinator.py#L150))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DelayedOperation`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `QtEditCoordinator`, `_source`, `application.processEvents`, `controller.accept_loaded`, `coordinator.close`, `coordinator.schedule_preview`, `coordinator.wait_for_done`, `create_application`.

<a id="archivo-tests-test-qt-editor-controls-py"></a>

## `tests/test_qt_editor_controls.py`

[Archivo](../tests/test_qt_editor_controls.py) · import: `tests.test_qt_editor_controls`.

Dependencias internas: `kernelft.domain.adjustments`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`, `kernelft.ui.qt.widgets`.

- **`_wait_for_signal(application, spy: QSignalSpy, timeout: float=1.5) -> bool`** ([código](../tests/test_qt_editor_controls.py#L32))
  Devuelve `bool`. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`_source() -> np.ndarray`** ([código](../tests/test_qt_editor_controls.py#L41))
  Devuelve `np.ndarray`. Colabora mediante: `astype`, `np.indices`, `np.stack`.

- **`_window_with_source(tmp_path: Path, name: str='phase-3.png')`** ([código](../tests/test_qt_editor_controls.py#L53))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `_source`, `application.processEvents`, `create_application`, `cv2.imwrite`, `str`, `window.load_path`, `window.resize`, `window.show`.

- **`test_phase_3_controls_use_qwidget_grammar_and_only_a_frameless_scroll_area()`** ([código](../tests/test_qt_editor_controls.py#L68))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `EditorInspectorPane`, `OpenCVImageProcessor`, `QtDocumentController`, `application.processEvents`, `create_application`, `inspect.getsource`, `issubclass`, `pane.close`, `pane.filter_controls.selector.count`, `pane.scroll.frameShape`, `pane.show`, `tuple`.

- **`test_filter_rows_keep_one_spaced_control_column_for_choice_and_numeric_filters()`** ([código](../tests/test_qt_editor_controls.py#L96))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `EditorInspectorPane`, `OpenCVImageProcessor`, `QPoint`, `QtDocumentController`, `amount.height`, `amount.slider.height`, `amount.slider.mapTo`, `application.processEvents`, `control.combo.height`, `control.combo.mapTo`, `control.height`, `control.slider.height`, `control.slider.mapTo`, `create_application`, `isinstance`, `pane.close`, `pane.resize`, `pane.show`, `selector.findData`, `selector.mapTo`, `selector.setCurrentIndex`, `x`.

- **`test_filter_controls_preview_and_commit_the_existing_operation(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L128))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `amount.spin.setValue`, `changed_preview.at`, `inspector.apply_filter_button.click`, `isinstance`, `np.array_equal`, `previewed.at`, `processor.apply_filter`, `selector.findData`, `selector.setCurrentIndex`, `window.close`, `window.editor_preview.fit_label.text`, `window.status_context_label.text`.

- **`test_rgb_brightness_contrast_preview_one_by_one_then_commit(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L176))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `apply`, `controller.tone_operation`, `inspector.apply_tone_button.click`, `np.array_equal`, `operation.apply`, `previewed.at`, `spin.setValue`, `values.items`, `window.close`.

- **`test_pending_tone_blocks_filter_and_discard_restores_committed_preview(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L218))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `application.processEvents`, `inspector.apply_filter_button.click`, `inspector.discard_tone_button.click`, `np.array_equal`, `spin.setValue`, `window.close`, `window.editor_preview.fit_label.text`, `window.status_label.text`.

- **`test_filter_combination_validation_resynchronizes_the_native_control(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L246))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window_with_source`, `application.processEvents`, `inspector.filter_controls.error_label.text`, `isinstance`, `low.spin.setValue`, `selector.findData`, `selector.setCurrentIndex`, `window.close`, `window.status_label.text`.

- **`test_qt_actions_reproduce_the_pre_qt_blur_and_tone_hashes(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L268))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `controller.document.current.tobytes`, `hexdigest`, `sha256`, `spin.setValue`, `window.close`, `window.editor_inspector.apply_filter_button.click`, `window.editor_inspector.apply_tone_button.click`.

- **`test_identity_filter_is_explicit_and_keeps_the_source_unchanged(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L306))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `inspector.filter_controls.selector.findData`, `inspector.filter_controls.selector.setCurrentIndex`, `isinstance`, `np.array_equal`, `previewed.at`, `processor.apply_filter`, `window.close`.

- **`test_filter_and_rgb_drafts_are_previewed_together_on_the_selected_filter(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L327))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `amount.spin.setValue`, `combined_preview.at`, `isinstance`, `np.array_equal`, `processor.apply_filter`, `processor.apply_tone`, `selector.findData`, `selector.setCurrentIndex`, `spin.setValue`, `window.close`.

- **`test_keep_rgb_tone_parameters_retains_controls_after_commit(tmp_path)`** ([código](../tests/test_qt_editor_controls.py#L358))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait_for_signal`, `_window_with_source`, `inspector.apply_tone_button.click`, `inspector.discard_tone_button.click`, `inspector.keep_tone_button.click`, `spin.setValue`, `window.close`.

- **`test_undo_and_redo_are_disabled_on_gallery_and_docs_then_restore_in_editor()`** ([código](../tests/test_qt_editor_controls.py#L390))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `MainWindow`, `OpenCVImageProcessor`, `Path`, `QSignalSpy`, `QtDocumentController`, `_source`, `_wait_for_signal`, `controller.accept_loaded`, `create_application`, `document.commit`, `window._present_document`, `window._redo`, `window._show_page`, `window._sync_history_actions`, `window._undo`, `window.close`, `window.redo_action.isEnabled`, `window.status_bar.redo_button.isEnabled`, `window.status_bar.undo_button.isEnabled`, `window.undo_action.isEnabled`.

<a id="archivo-tests-test-qt-gallery-py"></a>

## `tests/test_qt_gallery.py`

[Archivo](../tests/test_qt_gallery.py) · import: `tests.test_qt_gallery`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.domain.models`, `kernelft.infrastructure.gallery_repository`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`.

- **`_wait(application, predicate, timeout=2.0)`** ([código](../tests/test_qt_gallery.py#L24))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `application.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

- **`_service(tmp_path: Path) -> GalleryService`** ([código](../tests/test_qt_gallery.py#L33))
  Devuelve `GalleryService`. Colabora mediante: `GalleryService`, `JsonSettingsRepository`, `SqlAlchemyGalleryRepository`.

- **`_gallery_window(tmp_path: Path)`** ([código](../tests/test_qt_gallery.py#L39))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `_service`, `application.processEvents`, `create_application`, `window._show_page`, `window.show`.

- **`test_gallery_close_flushes_pending_metadata_and_stops_timers(tmp_path)`** ([código](../tests/test_qt_gallery.py#L51))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery._metadata_timer.isActive`, `gallery._query_timer.isActive`, `gallery._query_timer.start`, `gallery._schedule_metadata`, `gallery.close`, `gallery.name_edit.setText`, `gallery.reload`, `np.zeros`, `service.save`, `window.close`.

- **`test_gallery_opens_original_in_neural_edge_without_running_inference(tmp_path)`** ([código](../tests/test_qt_gallery.py#L70))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery.open_neural_button.click`, `gallery.open_neural_button.isEnabled`, `gallery.reload`, `max`, `np.full`, `np.testing.assert_array_equal`, `service.save`, `window.close`, `window.neural_edge_view.preview_button.isEnabled`, `window.status_context_label.text`.

- **`test_gallery_opens_original_in_reconstruction_without_running_inference(tmp_path)`** ([código](../tests/test_qt_gallery.py#L91))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery.open_reconstruction_button.click`, `gallery.open_reconstruction_button.isEnabled`, `gallery.reload`, `np.full`, `np.testing.assert_array_equal`, `service.save`, `window.close`, `window.reconstruction_view.preview_button.isEnabled`.

- **`test_gallery_latest_open_keeps_destination_and_reports_missing_file(tmp_path)`** ([código](../tests/test_qt_gallery.py#L109))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `np.full`, `np.zeros`, `replace`, `service.save`, `window._open_gallery_item`, `window._open_gallery_item_neural`, `window.close`.

- **`test_gallery_trash_cancel_restore_and_persistence(tmp_path, monkeypatch)`** ([código](../tests/test_qt_gallery.py#L125))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_service`, `_wait`, `astimezone`, `datetime.now`, `gallery.name_edit.isEnabled`, `gallery.reload`, `gallery.trash_button.click`, `gallery.trash_button.icon`, `gallery.trash_button.text`, `gallery.trash_toggle.click`, `isNull`, `item.file_path.read_bytes`, `monkeypatch.setattr`, `np.full`, `repository.is_trashed`, `service.repository.is_trashed`, `service.save`, `window.close`.

- **`test_trash_preserves_missing_files_and_rejects_writes(tmp_path)`** ([código](../tests/test_qt_gallery.py#L155))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryQuery`, `SaveGalleryRequest`, `_service`, `astimezone`, `datetime.now`, `item.file_path.exists`, `item.file_path.unlink`, `np.zeros`, `pytest.raises`, `service.convert_format`, `service.page`, `service.save`, `service.set_trashed`, `service.update_name`.

- **`test_trash_transaction_failure_and_ordered_close(tmp_path, monkeypatch)`** ([código](../tests/test_qt_gallery.py#L173))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `QtGalleryCoordinator`, `SaveGalleryRequest`, `_service`, `app.processEvents`, `astimezone`, `context.setattr`, `coordinator.close`, `coordinator.pool.waitForDone`, `coordinator.set_trashed`, `coordinator.update_name`, `create_application`, `datetime.now`, `entered.wait`, `item.file_path.exists`, `monkeypatch.context`, `monkeypatch.setattr`, `np.ones`, `pytest.raises`, `release.set`, `service.repository.get`, `service.repository.is_trashed`, `service.save`, `service.set_trashed`, `threading.Event`, `threading.Timer`, `timer.join`, `timer.start`.

- **`test_trash_transaction_failure_and_ordered_close.<local>.fail_commit(self)`** ([código](../tests/test_qt_gallery.py#L181))
  Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_trash_transaction_failure_and_ordered_close.<local>.slow_update(item_id, name)`** ([código](../tests/test_qt_gallery.py#L190))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `entered.set`, `release.wait`, `update`.

- **`test_gallery_index_preview_pagination_and_open_in_editor(tmp_path)`** ([código](../tests/test_qt_gallery.py#L213))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `SaveGalleryRequest`, `_gallery_window`, `_wait`, `abs`, `application.processEvents`, `astimezone`, `center`, `data`, `datetime.now`, `gallery.count_label.text`, `gallery.detail_scroll.verticalScrollBar`, `gallery.detail_scroll.viewport`, `gallery.details.rect`, `gallery.open_button.click`, `gallery.open_button.geometry`, `gallery.open_button.isVisibleTo`, `gallery.open_neural_button.geometry`, `gallery.reload`, `gallery.selected_name.geometry`, `gallery.table.horizontalHeader`, `gallery.table.item`, `gallery.table.rowCount`, `gallery.table.selectRow`, `gallery.trash_button.geometry`, `header.fontMetrics`, `header.sectionSize`, `horizontalAdvance`, `maximum`, `next`, `np.ones`, `np.zeros`, `opened.at`, `opened.count`, `range`, `right`, `service.save`, `timedelta`, `top`, `window.close`, `window.resize`, `x`.

- **`test_gallery_metadata_and_format_actions_reuse_service(tmp_path)`** ([código](../tests/test_qt_gallery.py#L263))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `changed_date.strftime`, `datetime.now`, `gallery.date_edit.editingFinished.emit`, `gallery.date_edit.setText`, `gallery.item_format.findData`, `gallery.item_format.setCurrentIndex`, `gallery.name_edit.editingFinished.emit`, `gallery.name_edit.setText`, `gallery.reload`, `np.zeros`, `service.repository.get`, `service.save`, `timedelta`, `window.close`.

- **`test_gallery_query_validation_and_name_display_contract(tmp_path)`** ([código](../tests/test_qt_gallery.py#L299))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_gallery_window`, `gallery.date_from.setText`, `gallery.error_label.text`, `gallery.reload`, `truncate_gallery_name`, `window.close`.

- **`test_gallery_pagination_filters_dates_sort_and_selection_persist(tmp_path)`** ([código](../tests/test_qt_gallery.py#L311))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery.date_from.setText`, `gallery.date_to.returnPressed.emit`, `gallery.date_to.setText`, `gallery.format_selector.findData`, `gallery.format_selector.setCurrentIndex`, `gallery.next_button.click`, `gallery.next_button.isEnabled`, `gallery.page_label.text`, `gallery.prev_button.isEnabled`, `gallery.reload`, `gallery.search_edit.clear`, `gallery.search_edit.setText`, `gallery.sort_selector.findData`, `gallery.sort_selector.setCurrentIndex`, `gallery.table.rowCount`, `items.append`, `np.full`, `range`, `service.save`, `strftime`, `timedelta`, `window.close`.

- **`test_stale_metadata_completion_does_not_replace_newer_selection(tmp_path)`** ([código](../tests/test_qt_gallery.py#L393))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery._select_item`, `gallery.coordinator.update_name`, `gallery.reload`, `np.ones`, `np.zeros`, `release.set`, `service.save`, `started.wait`, `threading.Event`, `timedelta`, `window.close`.

- **`test_stale_metadata_completion_does_not_replace_newer_selection.<local>.delayed_update(item_id, value)`** ([código](../tests/test_qt_gallery.py#L412))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `original_update`, `release.wait`, `started.set`.

- **`test_failed_metadata_write_restores_selected_item_controls(tmp_path)`** ([código](../tests/test_qt_gallery.py#L434))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryRequest`, `_gallery_window`, `_wait`, `astimezone`, `datetime.now`, `gallery.item_format.currentData`, `gallery.item_format.findData`, `gallery.item_format.setCurrentIndex`, `gallery.reload`, `np.zeros`, `service.repository.get`, `service.save`, `window.close`.

- **`test_failed_metadata_write_restores_selected_item_controls.<local>.fail_conversion(_item_id, _target)`** ([código](../tests/test_qt_gallery.py#L446))
  Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_gallery_detail_scroll_keeps_long_metadata_actions_reachable(tmp_path)`** ([código](../tests/test_qt_gallery.py#L462))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QPoint`, `SaveGalleryRequest`, `_gallery_window`, `_wait`, `application.processEvents`, `astimezone`, `bottom.y`, `datetime.now`, `gallery.detail_scroll.ensureWidgetVisible`, `gallery.detail_scroll.horizontalScrollBar`, `gallery.detail_scroll.viewport`, `gallery.detail_scroll.widget`, `gallery.metadata_status.setText`, `gallery.open_button.height`, `gallery.open_button.mapTo`, `gallery.open_button.width`, `maximum`, `np.zeros`, `service.save`, `top.y`, `viewport.height`, `window.close`, `window.gallery_view.reload`, `window.resize`.

<a id="archivo-tests-test-qt-history-worker-py"></a>

## `tests/test_qt_history_worker.py`

[Archivo](../tests/test_qt_history_worker.py) · import: `tests.test_qt_history_worker`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`.

- **`until(app, predicate)`** ([código](../tests/test_qt_history_worker.py#L20))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

#### Clase `GateOperation`

Base(s): `object`. [Código](../tests/test_qt_history_worker.py#L28).

- **`GateOperation.__init__(self, fail=False)`** ([código](../tests/test_qt_history_worker.py#L31))
  Actualiza estado: `self.entered`, `self.fail`, `self.release`, `self.thread`. Colabora mediante: `Event`.

- **`GateOperation.apply(self, image, source, processor)`** ([código](../tests/test_qt_history_worker.py#L37))
  Actualiza estado: `self.thread`. Puede lanzar explícitamente: `TimeoutError`, `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `TimeoutError`, `ValueError`, `get_ident`, `np.full_like`, `self.entered.set`, `self.release.wait`.

- **`history_case()`** ([código](../tests/test_qt_history_worker.py#L48)) · decoradores: `pytest.fixture`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Produce elementos de forma incremental. Colabora mediante: `GateOperation`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `QtEditCoordinator`, `ToneOperation`, `app.processEvents`, `controller.accept_loaded`, `coordinator.close`, `coordinator.wait_for_done`, `create_application`, `doc.commit_precomputed`, `gate.release.set`, `np.full_like`, `np.zeros`.

- **`test_history_worker_leaves_ui_responsive_and_accepts_atomically(history_case)`** ([código](../tests/test_qt_history_worker.py#L64))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `QTimer.singleShot`, `ToneOperation`, `coordinator.request_commit`, `coordinator.request_history`, `coordinator.schedule_preview`, `gate.release.is_set`, `gate.release.set`, `get_ident`, `np.all`, `until`.

- **`test_stale_history_cannot_replace_a_new_revision_or_document(history_case, replacement)`** ([código](../tests/test_qt_history_worker.py#L88)) · decoradores: `pytest.mark.parametrize('replacement', [False, True])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `ToneOperation`, `controller.accept_loaded`, `coordinator.request_history`, `doc.commit_precomputed`, `gate.release.set`, `np.all`, `np.full_like`, `pytest.mark.parametrize`, `ready.count`, `until`.

- **`test_failed_history_preserves_state_and_can_be_retried(history_case)`** ([código](../tests/test_qt_history_worker.py#L106))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `coordinator.request_history`, `errors.at`, `gate.release.set`, `np.all`, `until`.

- **`test_cancelled_history_skips_remaining_operations_and_releases_tasks(history_case)`** ([código](../tests/test_qt_history_worker.py#L123))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `LaterOperation`, `QSignalSpy`, `ToneOperation`, `app.processEvents`, `coordinator.cancel_all`, `coordinator.request_history`, `coordinator.wait_for_done`, `doc.commit_precomputed`, `gate.release.set`, `ready.count`, `until`.

#### Clase `test_cancelled_history_skips_remaining_operations_and_releases_tasks.<local>.LaterOperation`

Base(s): `object`. [Código](../tests/test_qt_history_worker.py#L127).

- **`test_cancelled_history_skips_remaining_operations_and_releases_tasks.<local>.LaterOperation.apply(self, image, source, processor)`** ([código](../tests/test_qt_history_worker.py#L130))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`, `image.copy`.

- **`test_close_after_completed_history_before_signal_delivery_drops_result(history_case)`** ([código](../tests/test_qt_history_worker.py#L149))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `app.processEvents`, `coordinator.close`, `coordinator.request_history`, `coordinator.wait_for_done`, `gate.release.set`, `ready.count`.

- **`test_forced_checkpoint_redo_does_not_repeat_expensive_operation()`** ([código](../tests/test_qt_history_worker.py#L162))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `ImageDocument`, `MustNotReplay`, `OpenCVImageProcessor`, `doc.accept_history_render`, `doc.commit_precomputed`, `doc.prepare_history_render`, `np.full_like`, `np.testing.assert_array_equal`, `np.zeros`, `plan.render`.

#### Clase `test_forced_checkpoint_redo_does_not_repeat_expensive_operation.<local>.MustNotReplay`

Base(s): `object`. [Código](../tests/test_qt_history_worker.py#L166).

- **`test_forced_checkpoint_redo_does_not_repeat_expensive_operation.<local>.MustNotReplay.apply(self, image, source, processor)`** ([código](../tests/test_qt_history_worker.py#L169))
  Puede lanzar explícitamente: `AssertionError`. Colabora mediante: `AssertionError`.

- **`test_worker_history_matches_sync_replay_after_checkpoint_eviction(budget_frames)`** ([código](../tests/test_qt_history_worker.py#L183)) · decoradores: `pytest.mark.parametrize('budget_frames', [0, 2])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `ToneOperation`, `async_doc.accept_history_render`, `async_doc.prepare_history_render`, `doc.commit`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `plan.render`, `pytest.mark.parametrize`, `range`, `sync_doc.redo`, `sync_doc.undo`.

<a id="archivo-tests-test-qt-kernel-editor-py"></a>

## `tests/test_qt_kernel_editor.py`

[Archivo](../tests/test_qt_kernel_editor.py) · import: `tests.test_qt_kernel_editor`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`.

- **`_wait(application, spy, timeout=1.5)`** ([código](../tests/test_qt_kernel_editor.py#L18))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`_window()`** ([código](../tests/test_qt_kernel_editor.py#L27))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `integers`, `np.random.default_rng`, `window._present_document`, `window.editor_inspector.set_mode`.

- **`test_kernel_preset_preview_sizes_navigation_and_commit()`** ([código](../tests/test_qt_kernel_editor.py#L39))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `QTest.keyClick`, `_finish_edit`, `_wait`, `_window`, `application.processEvents`, `apply`, `click`, `controller.kernel_drafts.matrix`, `controller.kernel_operation`, `kernel.apply_button.click`, `kernel.matrix.focus_cell`, `kernel.preset_selector.findData`, `kernel.preset_selector.setCurrentIndex`, `np.array_equal`, `previewed.at`, `setText`, `window.close`.

- **`test_apply_save_visibility_tracks_gallery_service()`** ([código](../tests/test_qt_kernel_editor.py#L77))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `np.zeros`, `object`, `window_with._present_document`, `window_with.close`, `window_with.editor_inspector.kernel_editor.apply_save_button.isEnabled`, `window_with.editor_inspector.set_mode`, `window_without.close`, `window_without.editor_inspector.kernel_editor.apply_save_button.isEnabled`.

- **`test_save_gallery_dialog_returns_existing_request_contract()`** ([código](../tests/test_qt_kernel_editor.py#L93))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SaveGalleryDialog`, `create_application`, `dialog._accept_request`, `dialog.close`, `dialog.date_edit.setText`, `dialog.name_edit.setText`, `dialog.result`.

- **`test_kernel_preset_renders_scharr_horizontal_and_matrix_is_centered()`** ([código](../tests/test_qt_kernel_editor.py#L105))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `abs`, `application.processEvents`, `center`, `controller.kernel_matrix`, `float`, `kernel.matrix.geometry`, `kernel.preset_selector.findData`, `kernel.preset_selector.setCurrentIndex`, `panel.body.rect`, `range`, `text`, `tuple`, `type`, `window.close`, `window.findChild`, `x`.

- **`test_kernel_and_zone_navigation_buttons_share_inspector_modes()`** ([código](../tests/test_qt_kernel_editor.py#L131))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `inspector.kernel_editor.zone_button.click`, `inspector.set_mode`, `inspector.zone_editor.kernel_button.click`, `window.close`.

- **`test_kernel_parameter_slider_uses_editor_slider_palette()`** ([código](../tests/test_qt_kernel_editor.py#L148))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `color`, `editor_slider.backgroundRole`, `editor_slider.foregroundRole`, `editor_slider.palette`, `kernel_slider.foregroundRole`, `kernel_slider.palette`, `name`, `window.close`.

- **`test_7x7_matrix_and_parameter_values_clear_reserved_scrollbar_gutter()`** ([código](../tests/test_qt_kernel_editor.py#L165))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `bottomRight`, `click`, `control.spin.mapTo`, `control.spin.rect`, `inspector.kernel_editor.parameter_controls.values`, `inspector.set_mode`, `isVisible`, `last_cell.mapTo`, `last_cell.rect`, `right`, `scroll.horizontalScrollBar`, `scroll.verticalScrollBar`, `scroll.viewport`, `viewport.rect`, `window.close`, `window.resize`, `window.show`, `x`.

- **`test_kernel_scrollbar_appears_only_when_content_needs_scrolling()`** ([código](../tests/test_qt_kernel_editor.py#L191))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `isVisible`, `maximum`, `scroll.verticalScrollBar`, `window.close`, `window.resize`, `window.show`.

<a id="archivo-tests-test-qt-load-coordinator-py"></a>

## `tests/test_qt_load_coordinator.py`

[Archivo](../tests/test_qt_load_coordinator.py) · import: `tests.test_qt_load_coordinator`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

- **`_wait_for_signal(application, spy: QSignalSpy, timeout: float=1.0) -> bool`** ([código](../tests/test_qt_load_coordinator.py#L15))
  Pump the real GUI queue while Python worker code can release the GIL. Devuelve `bool`. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

#### Clase `DelayedReader`

Base(s): `object`. [Código](../tests/test_qt_load_coordinator.py#L25).

- **`DelayedReader.read(self, path: Path) -> np.ndarray`** ([código](../tests/test_qt_load_coordinator.py#L26))
  Devuelve `np.ndarray`. Colabora mediante: `np.full`, `time.sleep`.

- **`test_qt_image_load_coordinator_installs_only_latest_result()`** ([código](../tests/test_qt_load_coordinator.py#L36))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `DelayedReader`, `Path`, `QSignalSpy`, `QtDocumentController`, `QtImageLoadCoordinator`, `_wait_for_signal`, `application.processEvents`, `coordinator.close`, `coordinator.load`, `coordinator.wait_for_done`, `create_application`, `loaded.count`, `np.all`.

- **`test_qt_image_load_coordinator_reports_latest_failure_only()`** ([código](../tests/test_qt_load_coordinator.py#L57))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FailingReader`, `Path`, `QSignalSpy`, `QtDocumentController`, `QtImageLoadCoordinator`, `_wait_for_signal`, `coordinator.close`, `coordinator.load`, `create_application`, `failed.at`, `failed.count`.

#### Clase `test_qt_image_load_coordinator_reports_latest_failure_only.<local>.FailingReader`

Base(s): `object`. [Código](../tests/test_qt_load_coordinator.py#L60).

- **`test_qt_image_load_coordinator_reports_latest_failure_only.<local>.FailingReader.read(self, path: Path) -> np.ndarray`** ([código](../tests/test_qt_load_coordinator.py#L61))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`.

- **`test_main_window_interactive_load_returns_before_decode_finishes()`** ([código](../tests/test_qt_load_coordinator.py#L77))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `Path`, `QSignalSpy`, `QtDocumentController`, `SlowReader`, `_wait_for_signal`, `create_application`, `time.perf_counter`, `window.close`, `window.editor_preview.source_label.full_text.endswith`, `window.request_load`.

#### Clase `test_main_window_interactive_load_returns_before_decode_finishes.<local>.SlowReader`

Base(s): `object`. [Código](../tests/test_qt_load_coordinator.py#L80).

- **`test_main_window_interactive_load_returns_before_decode_finishes.<local>.SlowReader.read(self, path: Path) -> np.ndarray`** ([código](../tests/test_qt_load_coordinator.py#L81))
  Devuelve `np.ndarray`. Colabora mediante: `np.full`, `time.sleep`.

<a id="archivo-tests-test-qt-neural-background-py"></a>

## `tests/test_qt_neural_background.py`

[Archivo](../tests/test_qt_neural_background.py) · import: `tests.test_qt_neural_background`.

Dependencias internas: `kernelft.application.settings_service`, `kernelft.domain.neural_edge`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.views.settings_view`.

- **`until(app, predicate)`** ([código](../tests/test_qt_neural_background.py#L23))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

#### Clase `Runtime`

Base(s): `object`. [Código](../tests/test_qt_neural_background.py#L31).

- **`Runtime.__init__(self)`** ([código](../tests/test_qt_neural_background.py#L32))
  Actualiza estado: `self.active_model_sha256`, `self.fail`, `self.manager`, `self.prepare_entered`, `self.prepare_release`, `self.prepared`, `self.process_entered`, `self.process_release`, `self.resolved`, `self.tile_size`, `self.ui_thread`. Colabora mediante: `Event`, `SimpleNamespace`, `get_ident`, `self.prepare_release.set`, `self.process_release.set`.

- **`Runtime.resolve(self, digest)`** ([código](../tests/test_qt_neural_background.py#L47))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SimpleNamespace`, `get_ident`, `self.resolved.append`.

- **`Runtime.prepare(self, digest, *, threads, tile_size)`** ([código](../tests/test_qt_neural_background.py#L54))
  Actualiza estado: `self.active_model_sha256`, `self.tile_size`. Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ValueError`, `bool`, `get_ident`, `self.prepare_entered.set`, `self.prepare_release.wait`, `self.prepared.append`.

- **`Runtime.status(self)`** ([código](../tests/test_qt_neural_background.py#L65))
  Puede lanzar explícitamente: `AssertionError`. Colabora mediante: `AssertionError`.

- **`Runtime.process(self, image, parameters, **kwargs)`** ([código](../tests/test_qt_neural_background.py#L68))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `get_ident`, `image.copy`, `self.process_entered.set`, `self.process_release.wait`.

- **`case()`** ([código](../tests/test_qt_neural_background.py#L76)) · decoradores: `pytest.fixture`
  Produce elementos de forma incremental. Colabora mediante: `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `QtNeuralEdgeCoordinator`, `Runtime`, `app.processEvents`, `controller.accept_loaded`, `coordinator.close`, `create_application`, `np.full`, `runtime.prepare_release.set`, `runtime.process_release.set`.

- **`configure(coordinator, digest='a', **kwargs)`** ([código](../tests/test_qt_neural_background.py#L89))
  Colabora mediante: `coordinator.configure`.

- **`test_preparation_does_not_block_gui_and_identical_config_is_cached(case)`** ([código](../tests/test_qt_neural_background.py#L93))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `QTimer.singleShot`, `configure`, `coordinator.request`, `range`, `runtime.prepare_release.clear`, `runtime.prepare_release.set`, `until`.

- **`test_preparation_keeps_only_latest_pending_model_and_ignores_old_readiness(case)`** ([código](../tests/test_qt_neural_background.py#L112))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `configure`, `range`, `runtime.prepare_release.clear`, `runtime.prepare_release.set`, `states.at`, `states.count`, `until`.

- **`test_failed_preparation_can_retry_and_disabled_model_cannot_run(case)`** ([código](../tests/test_qt_neural_background.py#L127))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `configure`, `coordinator.request`, `until`.

- **`test_model_switch_during_inference_discards_result_and_serializes_prepare(case)`** ([código](../tests/test_qt_neural_background.py#L143))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `QSignalSpy`, `commits.count`, `configure`, `controller.document.current.tobytes`, `coordinator.request`, `hashlib.sha256`, `hexdigest`, `runtime.process_release.clear`, `runtime.process_release.set`, `until`.

- **`test_close_before_preparation_signal_does_not_publish_readiness(case)`** ([código](../tests/test_qt_neural_background.py#L170))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `any`, `app.processEvents`, `configure`, `coordinator.close`, `coordinator.wait_for_done`, `range`, `states.at`, `states.count`.

- **`test_discarded_model_install_does_not_restore_settings_draft()`** ([código](../tests/test_qt_neural_background.py#L180))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `Manager`, `MemorySettingsRepository`, `Path`, `SettingsService`, `SettingsView`, `create_application`, `get_ident`, `release.set`, `until`, `view.apply_draft`, `view.close`, `view.discard_draft`, `view.install_neural_edge.isEnabled`, `view.install_neural_edge_model`.

#### Clase `test_discarded_model_install_does_not_restore_settings_draft.<local>.Manager`

Base(s): `object`. [Código](../tests/test_qt_neural_background.py#L185).

- **`test_discarded_model_install_does_not_restore_settings_draft.<local>.Manager.install(self, *_)`** ([código](../tests/test_qt_neural_background.py#L186))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `SimpleNamespace`, `entered.set`, `get_ident`, `release.wait`.

- **`test_missing_managed_model_preserves_existing_settings_selection()`** ([código](../tests/test_qt_neural_background.py#L213))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Manager`, `MemorySettingsRepository`, `SettingsService`, `SettingsView`, `create_application`, `get_ident`, `until`, `view._use_managed_default`, `view.ai_error.text`, `view.close`, `view.use_managed_neural_edge.isEnabled`.

#### Clase `test_missing_managed_model_preserves_existing_settings_selection.<local>.Manager`

Base(s): `object`. [Código](../tests/test_qt_neural_background.py#L217).

- **`test_missing_managed_model_preserves_existing_settings_selection.<local>.Manager.managed_default_sha256(self)`** ([código](../tests/test_qt_neural_background.py#L218))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `get_ident`.

- **`test_document_replacement_during_neural_preview_rejects_old_pixels(case)`** ([código](../tests/test_qt_neural_background.py#L237))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeParameters`, `Path`, `QSignalSpy`, `configure`, `controller.accept_loaded`, `coordinator.request`, `np.all`, `np.full`, `previews.count`, `runtime.process_release.clear`, `runtime.process_release.set`, `until`.

<a id="archivo-tests-test-qt-neural-layout-py"></a>

## `tests/test_qt_neural_layout.py`

[Archivo](../tests/test_qt_neural_layout.py) · import: `tests.test_qt_neural_layout`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.views.neural_edge_view`.

- **`test_neural_controls_remain_reachable_in_short_window(text_scale)`** ([código](../tests/test_qt_neural_layout.py#L11)) · decoradores: `pytest.mark.parametrize('text_scale', [1, 2])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `NeuralEdgeView`, `app.processEvents`, `app.setStyleSheet`, `app.styleSheet`, `center`, `contains`, `control.mapTo`, `control.objectName`, `control.rect`, `create_application`, `load_stylesheet`, `maximum`, `pytest.mark.parametrize`, `re.sub`, `rect`, `scroll.ensureVisible`, `scroll.verticalScrollBar`, `scroll.viewport`, `scroll.widget`, `target.x`, `target.y`, `view.cancel_button.isHidden`, `view.close`, `view.progress.isHidden`, `view.resize`, `view.set_busy`, `view.show`.

<a id="archivo-tests-test-qt-phase3-regressions-py"></a>

## `tests/test_qt_phase3_regressions.py`

[Archivo](../tests/test_qt_phase3_regressions.py) · import: `tests.test_qt_phase3_regressions`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.widgets`.

- **`_wait_for_signal(application, spy: QSignalSpy, timeout: float=1.5) -> bool`** ([código](../tests/test_qt_phase3_regressions.py#L17))
  Devuelve `bool`. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`test_odd_filter_sliders_keep_every_valid_step()`** ([código](../tests/test_qt_phase3_regressions.py#L26))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `application.processEvents`, `create_application`, `diameter.slider.setValue`, `isinstance`, `kernel.slider.setValue`, `selector.findData`, `selector.setCurrentIndex`, `window.close`.

- **`test_filter_draft_reappears_after_tone_commit_and_discard()`** ([código](../tests/test_qt_phase3_regressions.py#L53))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QSignalSpy`, `QtDocumentController`, `_wait_for_signal`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `filter_after_commit.at`, `filter_after_discard.at`, `integers`, `np.random.default_rng`, `selector.findData`, `selector.setCurrentIndex`, `spin.setValue`, `tone_preview.at`, `window._present_document`, `window.close`, `window.editor_inspector.apply_tone_button.click`, `window.editor_inspector.discard_tone_button.click`, `window.show`.

<a id="archivo-tests-test-qt-raster-image-view-py"></a>

## `tests/test_qt_raster_image_view.py`

[Archivo](../tests/test_qt_raster_image_view.py) · import: `tests.test_qt_raster_image_view`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.widgets`, `kernelft.ui.qt.widgets.raster_image_view`.

- **`test_native_conversion_matches_every_pixel_for_strided_odd_width_inputs()`** ([código](../tests/test_qt_raster_image_view.py#L20))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `array.copy`, `bgr_to_qimage`, `gc.collect`, `getRgb`, `image.format`, `image.pixelColor`, `int`, `integers`, `np.ndindex`, `np.random.default_rng`, `source.fill`, `source.transpose`, `tuple`.

- **`test_packed_overlay_matches_argb_pixels_and_painted_output()`** ([código](../tests/test_qt_raster_image_view.py#L34))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QImage`, `QPainter`, `ZoneOverlayItem._mask_to_image`, `actual.size`, `astype`, `create_application`, `integers`, `mask.copy`, `np.ndindex`, `np.ones`, `np.random.default_rng`, `np.zeros`, `painted.append`, `painter.drawImage`, `painter.end`, `random_mask.copy`, `reference.fill`, `reference.setPixelColor`, `target.fill`.

- **`test_same_size_frame_preserves_fit_and_dimension_change_refits()`** ([código](../tests/test_qt_raster_image_view.py#L60))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `RasterImageView`, `application.processEvents`, `create_application`, `height`, `np.full`, `np.zeros`, `pixelColor`, `red`, `toImage`, `view.close`, `view.display_rect`, `view.pixmap_item.pixmap`, `view.resize`, `view.set_image`, `view.show`, `view.transform`, `view.viewport`.

- **`test_bgr_to_qimage_owns_rgb_pixels_and_preserves_the_source()`** ([código](../tests/test_qt_raster_image_view.py#L79))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `bgr_to_qimage`, `gc.collect`, `getRgb`, `image.height`, `image.pixelColor`, `image.width`, `np.array`, `np.array_equal`, `source.copy`, `source.fill`.

- **`test_bgr_to_qimage_accepts_non_contiguous_bgr_and_rejects_other_shapes()`** ([código](../tests/test_qt_raster_image_view.py#L99))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `bgr_to_qimage`, `image.size`, `np.arange`, `np.testing.assert_raises_regex`, `np.zeros`, `reshape`, `source.astype`, `toTuple`.

- **`test_raster_view_keeps_full_resolution_item_and_refits_without_recreation()`** ([código](../tests/test_qt_raster_image_view.py#L112))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QPoint`, `RasterImageView`, `abs`, `application.processEvents`, `center`, `center.x`, `center.y`, `copy`, `create_application`, `fitted.height`, `fitted.width`, `height`, `np.arange`, `np.array_equal`, `np.empty`, `persistent_item.pixmap`, `persistent_item.transformationMode`, `rect`, `size`, `toTuple`, `view.close`, `view.display_rect`, `view.image_point_at`, `view.resize`, `view.set_image`, `view.show`, `view.viewport`, `width`.

- **`test_qt_load_display_reuses_processor_and_shared_document(tmp_path)`** ([código](../tests/test_qt_raster_image_view.py#L155))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `create_application`, `cv2.imwrite`, `np.array_equal`, `np.zeros`, `size`, `str`, `toTuple`, `window.close`, `window.editor_preview.open_button.isEnabled`, `window.findChild`, `window.load_path`, `window.preview_view.pixmap_item.pixmap`, `window.resize`, `window.show`, `window.status_context_label.text`, `window.status_label.text`.

<a id="archivo-tests-test-qt-read-queues-py"></a>

## `tests/test_qt_read_queues.py`

[Archivo](../tests/test_qt_read_queues.py) · import: `tests.test_qt_read_queues`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`.

- **`until(app, predicate)`** ([código](../tests/test_qt_read_queues.py#L17))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

#### Clase `Reader`

Base(s): `object`. [Código](../tests/test_qt_read_queues.py#L25).

- **`Reader.__init__(self, fail=False)`** ([código](../tests/test_qt_read_queues.py#L26))
  Actualiza estado: `self.calls`, `self.fail`, `self.lock`, `self.release`. Colabora mediante: `Event`, `Lock`.

- **`Reader.read(self, path)`** ([código](../tests/test_qt_read_queues.py#L32))
  Puede lanzar explícitamente: `TimeoutError`, `ValueError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `TimeoutError`, `ValueError`, `int`, `np.full`, `self.calls.append`, `self.release.wait`.

- **`test_load_burst_keeps_two_active_and_only_latest_pending(fail)`** ([código](../tests/test_qt_read_queues.py#L44)) · decoradores: `pytest.mark.parametrize('fail', [False, True])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `QtDocumentController`, `QtImageLoadCoordinator`, `Reader`, `app.processEvents`, `coordinator.close`, `coordinator.load`, `coordinator.wait_for_done`, `create_application`, `errors.count`, `len`, `np.all`, `pytest.mark.parametrize`, `range`, `reader.release.set`, `until`.

- **`test_load_close_drops_pending_and_ignores_finished_signals()`** ([código](../tests/test_qt_read_queues.py#L74))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `QtDocumentController`, `QtImageLoadCoordinator`, `Reader`, `app.processEvents`, `coordinator.close`, `coordinator.load`, `coordinator.wait_for_done`, `create_application`, `pytest.raises`, `range`, `reader.release.set`, `ready.count`, `until`.

- **`test_latest_load_can_finish_while_previous_decode_is_still_blocked()`** ([código](../tests/test_qt_read_queues.py#L98))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `QtDocumentController`, `QtImageLoadCoordinator`, `Reader`, `app.processEvents`, `coordinator.close`, `coordinator.load`, `coordinator.wait_for_done`, `create_application`, `reader.release.is_set`, `reader.release.set`, `until`.

#### Clase `Service`

Base(s): `object`. [Código](../tests/test_qt_read_queues.py#L117).

- **`Service.__init__(self, reader)`** ([código](../tests/test_qt_read_queues.py#L118))
  Actualiza estado: `self.pages`, `self.reader`, `self.writes`.

- **`Service.page(self, query)`** ([código](../tests/test_qt_read_queues.py#L123))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `Path`, `self.pages.append`, `self.reader.read`.

- **`Service.update_name(self, item_id, name)`** ([código](../tests/test_qt_read_queues.py#L128))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `SimpleNamespace`, `self.writes.append`.

- **`test_gallery_orders_same_item_writes_without_blocking_other_items(fail_first)`** ([código](../tests/test_qt_read_queues.py#L134)) · decoradores: `pytest.mark.parametrize('fail_first', [False, True])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `OrderedService`, `QSignalSpy`, `QtGalleryCoordinator`, `Reader`, `app.processEvents`, `coordinator.close`, `coordinator.convert_format`, `coordinator.pool.waitForDone`, `coordinator.update_date`, `coordinator.update_name`, `create_application`, `entered.wait`, `errors.count`, `independent.wait`, `int`, `pytest.mark.parametrize`, `release.set`, `saved.count`.

#### Clase `test_gallery_orders_same_item_writes_without_blocking_other_items.<local>.OrderedService`

Base(s): `object`. [Código](../tests/test_qt_read_queues.py#L139).

- **`test_gallery_orders_same_item_writes_without_blocking_other_items.<local>.OrderedService.update_name(self, item_id, name)`** ([código](../tests/test_qt_read_queues.py#L140))
  Puede lanzar explícitamente: `ValueError`. Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ValueError`, `calls.append`, `entered.set`, `independent.set`, `release.wait`.

- **`test_gallery_orders_same_item_writes_without_blocking_other_items.<local>.OrderedService.update_date(self, item_id, value)`** ([código](../tests/test_qt_read_queues.py#L151))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`.

- **`test_gallery_orders_same_item_writes_without_blocking_other_items.<local>.OrderedService.convert_format(self, item_id, target)`** ([código](../tests/test_qt_read_queues.py#L155))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `calls.append`.

- **`test_gallery_close_drains_same_item_queue_without_gui_callbacks()`** ([código](../tests/test_qt_read_queues.py#L190))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ClosingService`, `Event`, `QSignalSpy`, `QtGalleryCoordinator`, `Reader`, `Timer`, `app.processEvents`, `coordinator.close`, `coordinator.pool.waitForDone`, `coordinator.update_name`, `create_application`, `entered.wait`, `pytest.raises`, `release.set`, `saved.count`, `timer.join`, `timer.start`.

#### Clase `test_gallery_close_drains_same_item_queue_without_gui_callbacks.<local>.ClosingService`

Base(s): `object`. [Código](../tests/test_qt_read_queues.py#L195).

- **`test_gallery_close_drains_same_item_queue_without_gui_callbacks.<local>.ClosingService.update_name(self, item_id, name)`** ([código](../tests/test_qt_read_queues.py#L196))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `calls.append`, `entered.set`, `release.wait`.

- **`test_gallery_coalesces_each_read_stream_without_discarding_writes()`** ([código](../tests/test_qt_read_queues.py#L228))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `QtGalleryCoordinator`, `Reader`, `Service`, `SimpleNamespace`, `app.processEvents`, `coordinator.close`, `coordinator.load_page`, `coordinator.load_preview`, `coordinator.pool.waitForDone`, `coordinator.update_name`, `create_application`, `len`, `pages.at`, `previews.at`, `range`, `reader.release.set`, `set`, `sorted`, `str`, `until`.

- **`test_gallery_close_keeps_accepted_writes_and_suppresses_late_ui_results()`** ([código](../tests/test_qt_read_queues.py#L262))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `QSignalSpy`, `QtGalleryCoordinator`, `Reader`, `Service`, `SimpleNamespace`, `Timer`, `app.processEvents`, `coordinator.close`, `coordinator.load_preview`, `coordinator.pool.waitForDone`, `coordinator.update_name`, `create_application`, `range`, `reader.release.set`, `ready.count`, `release.join`, `release.start`, `saved.count`, `set`, `str`, `until`.

<a id="archivo-tests-test-qt-scharr-workflow-py"></a>

## `tests/test_qt_scharr_workflow.py`

[Archivo](../tests/test_qt_scharr_workflow.py) · import: `tests.test_qt_scharr_workflow`.

Dependencias internas: `kernelft.domain.operations`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.widgets`.

- **`until(app, predicate, seconds=5)`** ([código](../tests/test_qt_scharr_workflow.py#L22))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `predicate`, `time.perf_counter`, `time.sleep`.

- **`shown(window)`** ([código](../tests/test_qt_scharr_workflow.py#L31))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `convertToFormat`, `toImage`, `window.preview_view.pixmap_item.pixmap`.

- **`test_scharr_ui_tone_zones_kernel_and_history_match_legacy(direction)`** ([código](../tests/test_qt_scharr_workflow.py#L36)) · decoradores: `pytest.mark.parametrize('direction', ['X', 'Y', 'Magnitude'])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CandidateScharrProcessor`, `LegacyScharrProcessor`, `MainWindow`, `Path`, `QSignalSpy`, `QtDocumentController`, `action`, `app.processEvents`, `bgr_to_qimage`, `combo.currentData`, `commit`, `controller.accept_loaded`, `coordinator.wait_for_done`, `create_application`, `inspector.set_mode`, `integers`, `len`, `list`, `np.random.default_rng`, `np.testing.assert_array_equal`, `preview`, `pytest.mark.parametrize`, `range`, `shown`, `source.copy`, `until`, `window._present_document`, `window.close`, `window.preview_view.overlay_item.isVisible`, `window.preview_view.scale`, `window.preview_view.transform`, `window.show`.

- **`test_scharr_ui_tone_zones_kernel_and_history_match_legacy.<local>.preview(action)`** ([código](../tests/test_qt_scharr_workflow.py#L50))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `action`, `apply`, `bgr_to_qimage`, `controller.pending_preview_operation`, `np.testing.assert_array_equal`, `shown`, `spy.at`, `spy.count`, `until`, `window.preview_view.transform`.

- **`test_scharr_ui_tone_zones_kernel_and_history_match_legacy.<local>.commit(action)`** ([código](../tests/test_qt_scharr_workflow.py#L59))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `action`, `apply`, `bgr_to_qimage`, `controller.pending_preview_operation`, `frames.append`, `np.testing.assert_array_equal`, `shown`, `until`, `window.preview_view.transform`.

- **`test_scharr_ui_tone_zones_kernel_and_history_match_legacy.<local>.burst()`** ([código](../tests/test_qt_scharr_workflow.py#L79))
  Colabora mediante: `spin.setValue`.

- **`test_inflight_scharr_cannot_replace_new_document_or_survive_close(close_window)`** ([código](../tests/test_qt_scharr_workflow.py#L118)) · decoradores: `pytest.mark.parametrize('close_window', [False, True])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `FilterOperation`, `MainWindow`, `Path`, `PausedScharr`, `QSignalSpy`, `QtDocumentController`, `app.processEvents`, `bgr_to_qimage`, `controller.accept_loaded`, `coordinator.schedule_preview`, `coordinator.wait_for_done`, `create_application`, `np.full_like`, `np.testing.assert_array_equal`, `np.zeros`, `pytest.mark.parametrize`, `release.set`, `shown`, `spy.count`, `until`, `window._present_document`, `window.close`.

#### Clase `test_inflight_scharr_cannot_replace_new_document_or_survive_close.<local>.PausedScharr`

Base(s): `CandidateScharrProcessor`. [Código](../tests/test_qt_scharr_workflow.py#L120).

- **`test_inflight_scharr_cannot_replace_new_document_or_survive_close.<local>.PausedScharr.apply_filter(self, image, name, parameters=None)`** ([código](../tests/test_qt_scharr_workflow.py#L121))
  Puede lanzar explícitamente: `TimeoutError`. Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `TimeoutError`, `apply_filter`, `entered.set`, `release.wait`, `super`.

<a id="archivo-tests-test-qt-settings-py"></a>

## `tests/test_qt_settings.py`

[Archivo](../tests/test_qt_settings.py) · import: `tests.test_qt_settings`.

Dependencias internas: `kernelft.application.settings_service`, `kernelft.domain.models`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views.settings_view`, `kernelft.ui.themes`.

#### Clase `CountingSettingsRepository`

Base(s): `object`. [Código](../tests/test_qt_settings.py#L30).

- **`CountingSettingsRepository.__init__(self, settings=None, *, fail=False)`** ([código](../tests/test_qt_settings.py#L31))
  Actualiza estado: `self.fail`, `self.save_count`, `self.settings`. Colabora mediante: `AppSettings`.

- **`CountingSettingsRepository.load(self)`** ([código](../tests/test_qt_settings.py#L36))
  Devuelve un resultado calculado o una decisión de salida.

- **`CountingSettingsRepository.save(self, settings)`** ([código](../tests/test_qt_settings.py#L39))
  Actualiza estado: `self.save_count`, `self.settings`. Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_schema_v1_is_migrated_without_losing_internal_state(tmp_path)`** ([código](../tests/test_qt_settings.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `json.dumps`, `load`, `path.write_text`.

- **`test_reconstruction_token_limit_defaults_and_persists(tmp_path)`** ([código](../tests/test_qt_settings.py#L63))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `json.dumps`, `json.loads`, `replace`, `repository.load`, `repository.path.read_text`, `repository.path.write_text`, `repository.save`.

- **`test_reconstruction_token_limit_ui_updates_runtime(tmp_path)`** ([código](../tests/test_qt_settings.py#L75))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SettingsService`, `create_application`, `page._apply`, `page.set_category`, `page.text_token_limit.count`, `page.text_token_limit.findData`, `page.text_token_limit.itemData`, `page.text_token_limit.setCurrentIndex`, `range`, `window.close`, `window.reconstruction_view.token_limit_label.text`.

- **`test_settings_apply_is_scoped_and_reset_preserves_user_state(tmp_path)`** ([código](../tests/test_qt_settings.py#L90))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppearanceSettings`, `JsonSettingsRepository`, `SettingsService`, `ZoneSettings`, `service.apply_category`, `service.reset_all`.

- **`test_settings_page_applies_zone_policy_without_clipping_active_draft(tmp_path)`** ([código](../tests/test_qt_settings.py#L109))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SettingsService`, `ThemeManager`, `ZoneSettings`, `application.processEvents`, `controller.set_custom_grid_size`, `create_application`, `page._apply`, `page.set_category`, `page.zone_default.setValue`, `page.zone_grid_visible.setChecked`, `page.zone_maximum.setValue`, `pytest.raises`, `service.apply_category`, `window._show_page`, `window.close`, `window.editor_inspector.zone_editor.custom_grid.maximum`, `window.editor_inspector.zone_editor.settle_custom_grid_policy`, `window.editor_inspector.zone_editor.sync_from_controller`, `window.show`.

- **`test_appearance_cancel_restores_committed_theme(tmp_path)`** ([código](../tests/test_qt_settings.py#L143))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `repository.load`, `view._cancel`, `view.appearance_theme.currentData`, `view.appearance_theme.findData`, `view.appearance_theme.setCurrentIndex`, `view.set_category`, `window.close`, `window.show`, `window.styleSheet`.

- **`test_settings_categories_and_reserved_pages_remain_available()`** ([código](../tests/test_qt_settings.py#L165))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `tuple`, `view._apply`, `view.ai_enabled.isChecked`, `view.ai_provider.currentData`, `view.ai_threads.currentData`, `view.ai_tile_size.currentData`, `view.hide_cpu_warning.isChecked`, `view.hide_fidelity_warning.isChecked`, `view.preferred_model.text`, `view.set_category`, `view.stack.currentWidget`, `view.startup_page.findData`, `view.startup_page.setCurrentIndex`, `window._show_page`, `window.close`, `window.show`.

- **`test_settings_theme_preview_and_apply_writes_once()`** ([código](../tests/test_qt_settings.py#L204))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `view._apply`, `view.appearance_theme.currentData`, `view.appearance_theme.findData`, `view.appearance_theme.setCurrentIndex`, `view.set_category`, `window._show_page`, `window.close`, `window.show`, `window.styleSheet`.

- **`test_pending_controls_cancel_and_page_restore_use_one_global_draft()`** ([código](../tests/test_qt_settings.py#L235))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `general_apply.isEnabled`, `general_cancel.isEnabled`, `view._cancel`, `view._restore_draft`, `view.appearance_theme.currentData`, `view.appearance_theme.findData`, `view.appearance_theme.setCurrentIndex`, `view.set_category`, `view.startup_page.currentData`, `view.startup_page.findData`, `view.startup_page.setCurrentIndex`, `window._show_page`, `window.close`, `window.show`, `window.status_context_label.text`.

- **`test_invalid_grid_is_explained_and_cannot_be_applied()`** ([código](../tests/test_qt_settings.py#L271))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `isEnabled`, `view._apply`, `view.set_category`, `view.zone_default.setValue`, `view.zone_default.text`, `view.zone_maximum.setValue`, `view.zone_maximum.text`, `view.zones_error.text`, `window._show_page`, `window.close`, `window.show`.

- **`test_back_confirmation_can_remain_discard_or_apply(monkeypatch)`** ([código](../tests/test_qt_settings.py#L294))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `create_application`, `monkeypatch.setattr`, `view.startup_page.findData`, `view.startup_page.setCurrentIndex`, `window._request_page`, `window._show_page`, `window.close`, `window.show`.

- **`test_save_failure_keeps_draft_and_settings_open()`** ([código](../tests/test_qt_settings.py#L324))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `view._apply`, `view.startup_page.currentData`, `view.startup_page.findData`, `view.startup_page.setCurrentIndex`, `window._show_page`, `window.close`, `window.show`, `window.status_context_label.text`.

- **`test_unknown_top_level_and_nested_settings_survive_save(tmp_path)`** ([código](../tests/test_qt_settings.py#L344))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GeneralSettings`, `JsonSettingsRepository`, `SettingsService`, `json.dumps`, `json.loads`, `path.read_text`, `path.write_text`, `service.apply_category`.

- **`test_settings_footer_shortcuts_focus_and_title_are_contextual()`** ([código](../tests/test_qt_settings.py#L369))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClick`, `QTest.keyClicks`, `application.processEvents`, `create_application`, `inspect.getsource`, `issubclass`, `view.ai_provider.isEnabled`, `view.findChild`, `view.preferred_model.isReadOnly`, `view.preferred_model.setFocus`, `view.preferred_model.text`, `view.set_category`, `window._show_page`, `window.close`, `window.isVisible`, `window.resize`, `window.show`, `window.status_bar.redo_button.isHidden`, `window.status_bar.shortcuts_label.text`, `window.status_bar.undo_button.isHidden`, `window.windowTitle`.

- **`test_restore_all_requires_confirmation_and_preserves_user_state(monkeypatch)`** ([código](../tests/test_qt_settings.py#L400))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppSettings`, `CountingSettingsRepository`, `GeneralSettings`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `monkeypatch.setattr`, `view._reset_all`, `window._show_page`, `window.close`, `window.show`, `window.status_context_label.text`.

- **`test_settings_layout_fits_supported_small_window_without_horizontal_scroll()`** ([código](../tests/test_qt_settings.py#L430))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `maximum`, `page.horizontalScrollBar`, `page.viewport`, `page.widget`, `view.findChild`, `view.set_category`, `width`, `window._show_page`, `window.close`, `window.resize`, `window.show`.

- **`test_settings_ascii_checks_and_grid_steps_have_no_native_indicators()`** ([código](../tests/test_qt_settings.py#L447))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `click`, `control.isCheckable`, `control.isChecked`, `control.property`, `control.text`, `create_application`, `isinstance`, `startswith`, `text`, `view.findChild`, `view.zone_default.buttonSymbols`, `view.zone_default.value`, `view.zone_maximum.buttonSymbols`, `window._show_page`, `window.close`, `window.show`.

- **`test_warning_settings_apply_cancel_restore_and_reload()`** ([código](../tests/test_qt_settings.py#L474))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CountingSettingsRepository`, `MainWindow`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `neural.cpu_warning.isHidden`, `neural.fidelity_warning.isHidden`, `reopened.close`, `reopened.neural_edge_view.cpu_warning.isHidden`, `reopened.neural_edge_view.fidelity_warning.isHidden`, `reopened.settings_view._apply`, `reopened.settings_view._restore_draft`, `view._apply`, `view._cancel`, `view.hide_cpu_warning.isChecked`, `view.hide_cpu_warning.setChecked`, `view.hide_fidelity_warning.setChecked`, `window.close`.

- **`test_saved_thread_count_survives_on_smaller_machine(monkeypatch)`** ([código](../tests/test_qt_settings.py#L505))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppSettings`, `CountingSettingsRepository`, `MainWindow`, `PerformanceSettings`, `SettingsService`, `ThemeManager`, `application.processEvents`, `create_application`, `monkeypatch.setattr`, `view._apply`, `view.ai_threads.currentData`, `view.remember_folders.setChecked`, `window.close`.

<a id="archivo-tests-test-qt-shell-py"></a>

## `tests/test_qt_shell.py`

[Archivo](../tests/test_qt_shell.py) · import: `tests.test_qt_shell`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`, `kernelft.ui.qt.visual_system`, `kernelft.ui.qt.widgets`, `kernelft.ui.themes`.

- **`test_visual_system_primitives_do_not_use_qframe_as_their_base()`** ([código](../tests/test_qt_shell.py#L31))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `inspect.getsource`, `issubclass`.

- **`test_qt_shell_contains_approved_shell_and_phase_2_preview_surface()`** ([código](../tests/test_qt_shell.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `all`, `application.processEvents`, `bottom`, `button.height`, `button.property`, `button.text`, `button.width`, `buttons.append`, `contentsMargins`, `create_application`, `inspector.body.layout`, `inspector.geometry`, `isinstance`, `layout`, `len`, `objectName`, `panels.values`, `property`, `selector.count`, `selector.currentData`, `selector.maxVisibleItems`, `selector.property`, `selector.view`, `splitter.childrenCollapsible`, `splitter.count`, `startswith`, `text`, `top`, `window.centralWidget`, `window.clock_label.text`, `window.close`, `window.editor_preview.open_button.isEnabled`, `window.findChild`, `window.navigation_panel.width`, `window.show`, `window.status_bar.status_label.text`, `workspace.body.layout`, `workspace.geometry`.

- **`test_theme_popup_and_inspector_tabs_keep_the_ascii_component_contract()`** ([código](../tests/test_qt_shell.py#L126))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `load_stylesheet`, `window.close`, `window.show`.

- **`test_inspector_mode_selector_fits_without_horizontal_overflow()`** ([código](../tests/test_qt_shell.py#L140))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `np.zeros`, `range`, `right`, `selector.count`, `selector.geometry`, `selector.height`, `selector.itemData`, `selector.setCurrentIndex`, `window._present_document`, `window.close`, `window.editor_inspector.width`, `window.inspector_panel.width`, `window.resize`, `window.show`.

- **`test_qt_shell_remains_aligned_at_its_minimum_supported_size()`** ([código](../tests/test_qt_shell.py#L171))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `bottom`, `create_application`, `inspector.geometry`, `inspector.width`, `startswith`, `text`, `top`, `window.close`, `window.findChild`, `window.resize`, `window.show`, `workspace.geometry`, `workspace.width`.

- **`test_kernel_parameters_and_navigation_fit_the_inspector_at_minimum_size()`** ([código](../tests/test_qt_shell.py#L188))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `findChild`, `np.zeros`, `pane.width`, `pane.zone_button.height`, `pane.zone_button.width`, `width`, `window._present_document`, `window.close`, `window.editor_inspector.kernel_scroll.viewport`, `window.editor_inspector.set_mode`, `window.editor_inspector.zone_editor.kernel_button.height`, `window.resize`, `window.show`.

- **`test_qt_shell_qss_uses_semantic_palette_roles_without_decorative_styles()`** ([código](../tests/test_qt_shell.py#L211))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `load_stylesheet`, `stylesheet.count`, `stylesheet.lower`.

- **`test_every_combo_uses_the_theme_selector_visual_contract()`** ([código](../tests/test_qt_shell.py#L226))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `SaveGalleryDialog`, `all`, `application.processEvents`, `combo.objectName`, `combo.property`, `combo.view`, `create_application`, `dialog.close`, `dialog.format_selector.view`, `isinstance`, `objectName`, `property`, `window.close`, `window.findChildren`, `window.show`.

- **`test_monochrome_combo_popup_uses_a_legible_light_palette()`** ([código](../tests/test_qt_shell.py#L260))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.applicationDisplayName`, `application.processEvents`, `create_application`, `palette.panel_alt.upper`, `palette.text.upper`, `selector.hidePopup`, `selector.showPopup`, `selector.view`, `styleSheet`, `upper`, `window._preview_theme`, `window.close`, `window.show`.

<a id="archivo-tests-test-qt-shortcuts-py"></a>

## `tests/test_qt_shortcuts.py`

[Archivo](../tests/test_qt_shortcuts.py) · import: `tests.test_qt_shortcuts`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.main_window`.

- **`test_contextual_help_and_neural_apply_keys()`** ([código](../tests/test_qt_shortcuts.py#L10))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QSignalSpy`, `QTest.keyClick`, `app.processEvents`, `button.setEnabled`, `button.setFocus`, `create_application`, `received.count`, `window._show_page`, `window.activateWindow`, `window.apply_action.trigger`, `window.close`, `window.show`, `window.status_bar.shortcuts_label.text`, `window.status_bar.undo_button.isHidden`.

- **`test_navigation_letters_remain_text_in_gallery_search()`** ([código](../tests/test_qt_shortcuts.py#L41))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClicks`, `app.processEvents`, `create_application`, `edit.setFocus`, `edit.text`, `window._show_page`, `window.activateWindow`, `window.close`, `window.isVisible`, `window.show`.

- **`test_settings_apply_from_focused_spinbox()`** ([código](../tests/test_qt_shortcuts.py#L60))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClick`, `app.processEvents`, `create_application`, `view.set_category`, `view.zone_default.setFocus`, `view.zone_default.setValue`, `window._show_page`, `window.activateWindow`, `window.close`, `window.show`.

<a id="archivo-tests-test-qt-themes-shortcuts-py"></a>

## `tests/test_qt_themes_shortcuts.py`

[Archivo](../tests/test_qt_themes_shortcuts.py) · import: `tests.test_qt_themes_shortcuts`.

Dependencias internas: `kernelft.domain.models`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views`, `kernelft.ui.themes`.

- **`test_theme_selector_reuses_shared_palette_and_persists_choice(tmp_path)`** ([código](../tests/test_qt_themes_shortcuts.py#L23))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `JsonSettingsRepository`, `MainWindow`, `ThemeManager`, `application.processEvents`, `create_application`, `load`, `window._select_recent_theme`, `window.close`, `window.show`, `window.styleSheet`.

- **`test_navigation_shortcuts_respect_text_entry_focus()`** ([código](../tests/test_qt_themes_shortcuts.py#L37))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClick`, `QTest.keyClicks`, `application.processEvents`, `create_application`, `search.clearFocus`, `search.setFocus`, `search.text`, `window._show_page`, `window.close`, `window.isVisible`, `window.setFocus`, `window.show`.

- **`test_escape_back_action_returns_from_docs_and_kernel_mode()`** ([código](../tests/test_qt_themes_shortcuts.py#L65))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `QTest.keyClick`, `application.focusWidget`, `application.processEvents`, `create_application`, `window._show_page`, `window.close`, `window.show`.

- **`test_every_shared_theme_renders_complete_qss()`** ([código](../tests/test_qt_themes_shortcuts.py#L79))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `THEMES.items`, `load_stylesheet`.

- **`test_cached_theme_application_skips_an_identical_window_repolish()`** ([código](../tests/test_qt_themes_shortcuts.py#L88))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `SaveGalleryDialog`, `application.processEvents`, `application.property`, `apply_stylesheet`, `color`, `create_application`, `dialog.close`, `dialog.palette`, `dialog.show`, `name`, `upper`, `window.close`, `window.show`, `window.styleSheet`.

- **`test_theme_preview_coalesces_updates_to_the_latest_choice()`** ([código](../tests/test_qt_themes_shortcuts.py#L108))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `application.processEvents`, `create_application`, `window._preview_theme`, `window.close`.

- **`test_theme_change_preserves_document_history_and_pixels(tmp_path)`** ([código](../tests/test_qt_themes_shortcuts.py#L123))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FilterOperation`, `JsonSettingsRepository`, `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `ThemeManager`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `document.commit`, `document.current.copy`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `window._present_document`, `window._select_recent_theme`, `window.close`, `window.show`, `window.status_context_label.text`.

#### Clase `_FailingSettingsRepository`

Base(s): `object`. [Código](../tests/test_qt_themes_shortcuts.py#L148).

- **`_FailingSettingsRepository.load(self)`** ([código](../tests/test_qt_themes_shortcuts.py#L149))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `AppSettings`, `AppearanceSettings`.

- **`_FailingSettingsRepository.save(self, _settings)`** ([código](../tests/test_qt_themes_shortcuts.py#L152))
  Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_failed_theme_persistence_rolls_back_manager_selector_and_qss()`** ([código](../tests/test_qt_themes_shortcuts.py#L156))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `ThemeManager`, `_FailingSettingsRepository`, `application.processEvents`, `application.styleSheet`, `create_application`, `window._select_recent_theme`, `window.close`, `window.settings_view.appearance_theme.currentData`, `window.show`, `window.status_context_label.text`, `window.status_label.text`, `window.styleSheet`.

- **`test_save_and_apply_shortcuts_are_global_but_do_not_steal_editor_input(monkeypatch)`** ([código](../tests/test_qt_themes_shortcuts.py#L177))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QTest.keyClick`, `QtDocumentController`, `application.focusWidget`, `application.processEvents`, `cell.clearFocus`, `cell.setFocus`, `controller.accept_loaded`, `create_application`, `monkeypatch.setattr`, `np.full`, `window._mode_changed`, `window._present_document`, `window.close`, `window.setFocus`, `window.show`.

<a id="archivo-tests-test-qt-undo-redo-py"></a>

## `tests/test_qt_undo_redo.py`

[Archivo](../tests/test_qt_undo_redo.py) · import: `tests.test_qt_undo_redo`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.widgets`.

- **`_wait(application, spy, timeout=1.5)`** ([código](../tests/test_qt_undo_redo.py#L19))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`_history(application, window, action)`** ([código](../tests/test_qt_undo_redo.py#L28))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait`, `action`.

- **`_window()`** ([código](../tests/test_qt_undo_redo.py#L34))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `application.processEvents`, `controller.accept_loaded`, `create_application`, `integers`, `np.random.default_rng`, `window._present_document`, `window.show`.

- **`_commit_filter(application, window, name)`** ([código](../tests/test_qt_undo_redo.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_wait`, `inspector.apply_filter_button.click`, `inspector.filter_controls.selector.count`, `inspector.filter_controls.selector.currentIndex`, `inspector.filter_controls.selector.findData`, `inspector.filter_controls.selector.setCurrentIndex`.

- **`_displayed_image(window)`** ([código](../tests/test_qt_undo_redo.py#L63))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `convertToFormat`, `toImage`, `window.preview_view.pixmap_item.pixmap`.

- **`test_qt_history_actions_reflect_document_and_restore_exact_frames()`** ([código](../tests/test_qt_undo_redo.py#L69))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_commit_filter`, `_history`, `_window`, `application.processEvents`, `document.current.copy`, `np.array_equal`, `window.close`, `window.redo_action.isEnabled`, `window.status_context_label.text`, `window.undo_action.isEnabled`.

- **`test_qt_shortcuts_use_one_history_and_new_commit_discards_redo()`** ([código](../tests/test_qt_undo_redo.py#L98))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_commit_filter`, `_history`, `_window`, `application.processEvents`, `controller.document.current.copy`, `np.array_equal`, `window.close`, `window.redo_action.isEnabled`.

- **`test_ctrl_z_in_matrix_editor_keeps_native_field_undo_with_document_history()`** ([código](../tests/test_qt_undo_redo.py#L118))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QTest.keyClick`, `QTest.keyClicks`, `_commit_filter`, `_window`, `application.processEvents`, `cell.selectAll`, `cell.setFocus`, `cell.text`, `window.close`, `window.editor_inspector.set_mode`.

- **`test_undo_redo_cancel_pending_preview_and_show_exact_history_frame()`** ([código](../tests/test_qt_undo_redo.py#L136))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `QTest.qWait`, `_commit_filter`, `_displayed_image`, `_history`, `_window`, `application.processEvents`, `bgr_to_qimage`, `controller.document.current.copy`, `np.array_equal`, `previewed.count`, `selector.findData`, `selector.setCurrentIndex`, `window.close`, `window.editor_preview.fit_label.text`.

- **`test_history_actions_are_locked_during_commit()`** ([código](../tests/test_qt_undo_redo.py#L166))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_commit_filter`, `_wait`, `_window`, `controller.filter_operation`, `window._undo`, `window.close`, `window.edit_coordinator.request_commit`, `window.redo_action.isEnabled`, `window.status_bar.redo_button.isEnabled`, `window.status_bar.undo_button.isEnabled`, `window.undo_action.isEnabled`.

- **`test_filter_tone_kernel_and_zone_share_exact_history_replay()`** ([código](../tests/test_qt_undo_redo.py#L188))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QSignalSpy`, `_commit_filter`, `_history`, `_wait`, `_window`, `application.processEvents`, `controller.document.current.copy`, `controller.zone_cells`, `frames.append`, `frozenset`, `inspector.apply_tone_button.click`, `inspector.set_mode`, `inspector.zone_editor.apply_button.click`, `kernel.apply_button.click`, `kernel.preset_selector.findData`, `kernel.preset_selector.setCurrentIndex`, `np.array_equal`, `reversed`, `set`, `source.copy`, `spin.setValue`, `window._zone_pointer_event`, `window.close`.

- **`test_footer_history_actions_keep_full_labels_when_context_grows()`** ([código](../tests/test_qt_undo_redo.py#L244))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_window`, `application.processEvents`, `bottom`, `button.geometry`, `button.height`, `button.sizeHint`, `button.width`, `height`, `right`, `row.geometry`, `row.rect`, `row.width`, `shortcuts.geometry`, `top`, `type`, `width`, `window.close`, `window.status_bar.findChild`, `window.status_bar.height`, `window.status_bar.minimumSizeHint`, `window.status_bar.undo_button.parentWidget`, `window.status_context_label.setText`.

<a id="archivo-tests-test-qt-updates-py"></a>

## `tests/test_qt_updates.py`

[Archivo](../tests/test_qt_updates.py) · import: `tests.test_qt_updates`.

Dependencias internas: `kernelft.ui.qt.app`, `kernelft.ui.qt.main_window`, `kernelft.ui.qt.views.updates_dialog`.

- **`test_changelog_below_neural_and_no_automatic_network(monkeypatch)`** ([código](../tests/test_qt_updates.py#L9))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `UpdatesDialog`, `app.processEvents`, `bottomLeft`, `click`, `create_application`, `dialog.check_updates.text`, `dialog.notes.toPlainText`, `dialog.reject`, `dialog.status.text`, `hasattr`, `list`, `monkeypatch.setattr`, `property`, `topLeft`, `window.changelog_button.mapTo`, `window.changelog_button.rect`, `window.close`, `window.neural_edge_navigation_button.mapTo`, `window.neural_edge_navigation_button.rect`, `window.show`, `y`.

- **`test_changelog_below_neural_and_no_automatic_network.<local>.forbidden(*args, **kwargs)`** ([código](../tests/test_qt_updates.py#L11))
  Puede lanzar explícitamente: `AssertionError`. Colabora mediante: `AssertionError`.

- **`test_check_updates_hands_authentication_to_the_browser(monkeypatch)`** ([código](../tests/test_qt_updates.py#L48))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `UpdatesDialog`, `app.processEvents`, `create_application`, `dialog.check_updates.click`, `dialog.reject`, `dialog.status.text`, `monkeypatch.setattr`.

<a id="archivo-tests-test-qt-wrapping-layout-py"></a>

## `tests/test_qt_wrapping_layout.py`

[Archivo](../tests/test_qt_wrapping_layout.py) · import: `tests.test_qt_wrapping_layout`.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.views.editor_inspector`, `kernelft.ui.qt.views.editor_preview`, `kernelft.ui.qt.views.gallery_view`, `kernelft.ui.qt.views.neural_edge_view`, `kernelft.ui.qt.widgets.wrapping_layout`.

- **`test_toolbar_wraps_and_expands_without_overlap()`** ([código](../tests/test_qt_wrapping_layout.py#L19))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QPushButton`, `QRect`, `QWidget`, `WrappingLayout`, `app.processEvents`, `button.geometry`, `button.setMinimumWidth`, `contains`, `create_application`, `enumerate`, `hide`, `host.close`, `host.show`, `intersects`, `layout.addWidget`, `layout.heightForWidth`, `layout.setContentsMargins`, `layout.setGeometry`, `other.geometry`, `y`.

- **`test_page_toolbars_keep_items_inside_rows(scale)`** ([código](../tests/test_qt_wrapping_layout.py#L46)) · decoradores: `pytest.mark.parametrize('scale', [1, 2])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryView`, `NeuralEdgeView`, `app.processEvents`, `app.setStyleSheet`, `app.styleSheet`, `create_application`, `enumerate`, `gallery.close`, `gallery.hide`, `intersects`, `isEmpty`, `item.geometry`, `layout.count`, `layout.geometry`, `layout.itemAt`, `layout.objectName`, `load_stylesheet`, `neural.close`, `other.geometry`, `pytest.mark.parametrize`, `range`, `re.sub`, `rect.contains`, `view.findChildren`, `view.resize`, `view.show`.

- **`test_editor_toolbars_wrap_without_overlapping(scale)`** ([código](../tests/test_qt_wrapping_layout.py#L71)) · decoradores: `pytest.mark.parametrize('scale', [1, 2])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `EditorInspectorPane`, `EditorPreviewPane`, `OpenCVImageProcessor`, `QtDocumentController`, `abs`, `app.processEvents`, `app.setStyleSheet`, `app.styleSheet`, `button.geometry`, `center`, `create_application`, `edges.center`, `enumerate`, `inspector.apply_tone_button.geometry`, `inspector.apply_tone_button.parentWidget`, `inspector.apply_tone_button.y`, `inspector.discard_tone_button.geometry`, `inspector.discard_tone_button.y`, `inspector.mode_selector.itemText`, `inspector.mode_selector.width`, `inspector.width`, `intersects`, `isEmpty`, `isVisible`, `item.geometry`, `item.widget`, `layout.count`, `layout.geometry`, `layout.itemAt`, `layout.parentWidget`, `load_stylesheet`, `objectName`, `other.geometry`, `pane.close`, `pane.findChildren`, `pane.resize`, `pane.show`, `pytest.mark.parametrize`, `range`, `re.sub`, `rect.contains`, `row.rect`, `united`, `x`.

<a id="archivo-tests-test-qt-zone-selection-py"></a>

## `tests/test_qt_zone_selection.py`

[Archivo](../tests/test_qt_zone_selection.py) · import: `tests.test_qt_zone_selection`.

Dependencias internas: `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

- **`_wait(application, spy, timeout=1.5)`** ([código](../tests/test_qt_zone_selection.py#L19))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `application.processEvents`, `spy.count`, `time.perf_counter`, `time.sleep`.

- **`_source() -> np.ndarray`** ([código](../tests/test_qt_zone_selection.py#L28))
  Devuelve `np.ndarray`. Colabora mediante: `astype`, `np.indices`, `np.stack`.

- **`test_zone_controller_preserves_modes_drafts_and_existing_operations()`** ([código](../tests/test_qt_zone_selection.py#L33))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `_source`, `controller._zone_size`, `controller.accept_loaded`, `controller.handle_zone_pointer`, `controller.invert_zone_selection`, `controller.select_all_zones`, `controller.set_active_mode`, `controller.set_custom_grid_size`, `controller.set_zone_mode`, `controller.zone_cells`, `controller.zone_operation`, `controller.zone_selection_count`, `frozenset`, `isinstance`, `pixel_operation.mask.to_array`, `pytest.raises`, `set`, `sum`.

- **`test_zone_preview_overlay_and_commit_use_image_coordinates(tmp_path, monkeypatch)`** ([código](../tests/test_qt_zone_selection.py#L69))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QSignalSpy`, `QtDocumentController`, `_source`, `_wait`, `application.processEvents`, `apply`, `center`, `center.x`, `center.y`, `controller.accept_loaded`, `controller.zone_cells`, `controller.zone_operation`, `create_application`, `isinstance`, `len`, `monkeypatch.setattr`, `np.array_equal`, `previewed.at`, `rect`, `view.image_point_at`, `view.overlay_item.isVisible`, `view.viewport`, `window._present_document`, `window._zone_pointer_event`, `window.close`, `window.editor_inspector.set_mode`, `window.editor_inspector.zone_editor.apply_button.click`, `window.resize`, `window.show`.

- **`test_zone_preview_overlay_and_commit_use_image_coordinates.<local>.record_overlay()`** ([código](../tests/test_qt_zone_selection.py#L93))
  Colabora mediante: `overlay_updates.append`, `update_overlay`.

- **`test_zone_mode_actions_match_textual_clear_all_invert()`** ([código](../tests/test_qt_zone_selection.py#L118))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `_source`, `application.processEvents`, `controller.accept_loaded`, `controller.zone_selection_count`, `create_application`, `pane.all_button.click`, `pane.clear_button.click`, `pane.invert_button.click`, `window._present_document`, `window.close`, `window.editor_inspector.set_mode`.

- **`test_zone_grid_modes_preserve_drafts_and_drag_can_erase()`** ([código](../tests/test_qt_zone_selection.py#L139))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `_source`, `controller.accept_loaded`, `controller.handle_zone_pointer`, `controller.set_active_mode`, `controller.set_zone_mode`, `controller.zone_cells`, `controller.zone_operation`, `controller.zone_selection_count`, `frozenset`, `int`, `isinstance`, `len`, `set`, `snapshots.items`.

- **`test_zone_controls_match_editor_palette_and_real_viewport_pointer()`** ([código](../tests/test_qt_zone_selection.py#L185))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QPoint`, `QSignalSpy`, `QTest.mouseClick`, `QtDocumentController`, `_source`, `_wait`, `application.processEvents`, `click`, `color`, `controller.accept_loaded`, `controller.zone_cells`, `create_application`, `dict`, `direction.combo.findData`, `direction.combo.setCurrentIndex`, `display.height`, `display.left`, `display.top`, `display.width`, `editor_slider.backgroundRole`, `editor_slider.palette`, `frozenset`, `int`, `isinstance`, `iter`, `name`, `next`, `np.array_equal`, `operation.apply`, `pane.custom_grid.maximum`, `pane.custom_grid.setValue`, `pane.filter_controls.parameter_controls.values`, `pane.filter_controls.selector.findData`, `pane.filter_controls.selector.setCurrentIndex`, `pane.set_custom_button.click`, `pane.width`, `previewed.at`, `property`, `set`, `width`, `window._present_document`, `window.close`, `window.editor_inspector.set_mode`, `window.editor_inspector.zone_scroll.viewport`, `window.preview_view.display_rect`, `window.preview_view.viewport`, `window.resize`, `window.show`, `zone_slider.backgroundRole`, `zone_slider.palette`.

- **`test_zone_rectangle_selects_and_erases_grid_cells_and_pixels()`** ([código](../tests/test_qt_zone_selection.py#L255))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `_source`, `controller.accept_loaded`, `controller.handle_zone_rectangle`, `controller.set_active_mode`, `controller.set_zone_mode`, `controller.zone_cells`, `controller.zone_selection_count`, `range`, `set`.

- **`test_zone_grid_toggle_and_right_drag_rectangle_use_the_native_view()`** ([código](../tests/test_qt_zone_selection.py#L278))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `MainWindow`, `OpenCVImageProcessor`, `Path`, `QPoint`, `QTest.mouseMove`, `QTest.mousePress`, `QTest.mouseRelease`, `QtDocumentController`, `_source`, `application.processEvents`, `click`, `controller.accept_loaded`, `controller.zone_cells`, `create_application`, `display.height`, `display.left`, `display.top`, `display.width`, `int`, `pane.grid_button.click`, `view.display_rect`, `view.overlay_item.isVisible`, `view.viewport`, `window._present_document`, `window.close`, `window.editor_inspector.set_mode`, `window.resize`, `window.show`.

<a id="archivo-tests-test-reconstruction-candidate-guard-py"></a>

## `tests/test_reconstruction_candidate_guard.py`

[Archivo](../tests/test_reconstruction_candidate_guard.py) · import: `tests.test_reconstruction_candidate_guard`.

Failures here would allow an unwanted image edit to run unattended.

- **`plan(actions, *, scope='whole', scale=1, status='ready')`** ([código](../tests/test_reconstruction_candidate_guard.py#L5))
  Devuelve un resultado calculado o una decisión de salida.

- **`test_ordered_restoration_can_run()`** ([código](../tests/test_reconstruction_candidate_guard.py#L9))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_preserving_size_does_not_cancel_color_enhancement()`** ([código](../tests/test_reconstruction_candidate_guard.py#L17))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_action_with_indirect_second_clause_can_run()`** ([código](../tests/test_reconstruction_candidate_guard.py#L25))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_wrong_second_action_is_blocked()`** ([código](../tests/test_reconstruction_candidate_guard.py#L33))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_preserved_defect_cannot_be_edited()`** ([código](../tests/test_reconstruction_candidate_guard.py#L41))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_region_waits_for_mask_even_if_model_says_ready()`** ([código](../tests/test_reconstruction_candidate_guard.py#L49))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_x2_does_not_imply_color_enhancement()`** ([código](../tests/test_reconstruction_candidate_guard.py#L56))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_vague_resolution_is_not_an_executable_noop()`** ([código](../tests/test_reconstruction_candidate_guard.py#L64))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_named_size_needs_dimensions()`** ([código](../tests/test_reconstruction_candidate_guard.py#L72))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

- **`test_object_removal_is_outside_restoration()`** ([código](../tests/test_reconstruction_candidate_guard.py#L77))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan`, `review_candidate`.

<a id="archivo-tests-test-reconstruction-gain-preview-py"></a>

## `tests/test_reconstruction_gain_preview.py`

[Archivo](../tests/test_reconstruction_gain_preview.py) · import: `tests.test_reconstruction_gain_preview`.

Dependencias internas: `kernelft.application.reconstruction_gain_preview`.

- **`test_one_inference_can_supply_distinct_manual_gain_previews_without_mutation()`** ([código](../tests/test_reconstruction_gain_preview.py#L11))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `compose_photometric_preview`, `denoised.copy`, `np.array`, `np.array_equal`, `original.copy`.

- **`test_keep_is_bit_exact_and_brighten_preserves_noise_source()`** ([código](../tests/test_reconstruction_gain_preview.py#L24))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `compose_photometric_preview`, `np.array`, `np.array_equal`, `np.shares_memory`, `np.zeros`.

- **`test_invalid_manual_gain_rejected(ev)`** ([código](../tests/test_reconstruction_gain_preview.py#L34)) · decoradores: `pytest.mark.parametrize('ev', [-0.01, 2.11, float('nan'), float('inf'), True])`
  Colabora mediante: `float`, `gain_from_ev`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_invalid_model_output_rejected()`** ([código](../tests/test_reconstruction_gain_preview.py#L39))
  Colabora mediante: `compose_photometric_preview`, `np.full`, `np.zeros`, `pytest.raises`.

<a id="archivo-tests-test-reconstruction-gain-preview-qt-py"></a>

## `tests/test_reconstruction_gain_preview_qt.py`

[Archivo](../tests/test_reconstruction_gain_preview_qt.py) · import: `tests.test_reconstruction_gain_preview_qt`.

Exercise actual Qt callbacks: QVariant serializes str Enums as strings.

- **`test_preview_accepts_result_and_task_slider_changes(tmp_path, monkeypatch)`** ([código](../tests/test_reconstruction_gain_preview_qt.py#L8))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `QApplication`, `QApplication.instance`, `hashlib.sha256`, `hexdigest`, `json.dumps`, `model.read_bytes`, `model.write_bytes`, `monkeypatch.setattr`, `monkeypatch.setenv`, `show_preview`, `write_text`.

- **`test_preview_accepts_result_and_task_slider_changes.<local>.exercise(_app)`** ([código](../tests/test_reconstruction_gain_preview_qt.py#L20))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.topLevelWidgets`, `hasattr`, `next`, `np.all`, `np.array_equal`, `np.full`, `window.accept_result`, `window.close`, `window.gain_slider.setValue`, `window.save_button.isEnabled`, `window.task.setCurrentIndex`.

<a id="archivo-tests-test-reconstruction-instructions-py"></a>

## `tests/test_reconstruction_instructions.py`

[Archivo](../tests/test_reconstruction_instructions.py) · import: `tests.test_reconstruction_instructions`.

Critical intent regressions; not an independent natural-language benchmark.

Dependencias internas: `kernelft.application.reconstruction_instructions`, `kernelft.domain.neural_reconstruction`.

- **`test_supported_simple_intents(prompt, task)`** ([código](../tests/test_reconstruction_instructions.py#L32)) · decoradores: `pytest.mark.parametrize('prompt,task', [('quita ruido', Task.DENOISE), ('Elimina el ruido.', Task.DENOISE), ('por favor, reduce el grano', Task.DENOISE), ('denoise', Task.DENOISE)…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_negation_and_preservation_never_become_positive_actions(prompt)`** ([código](../tests/test_reconstruction_instructions.py#L45)) · decoradores: `pytest.mark.parametrize('prompt', ['no quites ruido', 'no elimines el ruido', 'nunca reduzcas ruido', 'do not remove noise', "don't denoise", 'never remove blur', 'conserva el rui…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_opposite_requests_have_distinct_constraints(prompt, action, keep)`** ([código](../tests/test_reconstruction_instructions.py#L59)) · decoradores: `pytest.mark.parametrize('prompt,action,keep', [('quita ruido pero conserva desenfoque', Task.DENOISE, Task.DEBLUR), ('quita desenfoque pero conserva ruido', Task.DEBLUR, Task.DENO…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `INSTRUCTIR_SINGLE_TASK.incompatibility`, `MIRAGE_AUTOMATIC.incompatibility`, `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_ambiguity_is_not_executable(prompt)`** ([código](../tests/test_reconstruction_instructions.py#L79)) · decoradores: `pytest.mark.parametrize('prompt', ['', ' ', 'no no quites ruido', "don't keep noise", 'quita ruido y conserva ruido', 'remove noise, do not remove noise', 'noise', 'make it nicer'…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_out_of_scope_input_is_rejected(prompt)`** ([código](../tests/test_reconstruction_instructions.py#L91)) · decoradores: `pytest.mark.parametrize('prompt', ['mejora resolución', 'upscale 4x', 'elimina esa persona', 'remove object', 'brighten the face', 'quita ruido en el fondo', 'remove noise from ht…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_explicit_selection_cannot_fall_back_to_whole_image(prompt)`** ([código](../tests/test_reconstruction_instructions.py#L101)) · decoradores: `pytest.mark.parametrize('prompt', ['aclara solo esta selección', 'quita ruido en esta selección', 'remove noise in this selection', 'deblur selection only'])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_blend_is_explicit(prompt, expected)`** ([código](../tests/test_reconstruction_instructions.py#L115)) · decoradores: `pytest.mark.parametrize('prompt,expected', [('remove noise at 20%', 0.2), ('quita ruido al 0%', 0), ('deblur at 100%', 1), ('remove noise at 12.5%', 0.125), ('quita ruido suavemen…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `interpret_reconstruction`, `pytest.mark.parametrize`.

- **`test_multiple_tasks_are_parsed_but_not_granted_to_unvalidated_backends()`** ([código](../tests/test_reconstruction_instructions.py#L121))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `INSTRUCTIR_SINGLE_TASK.incompatibility`, `interpret_reconstruction`.

- **`test_mirage_automatic_cannot_claim_instruction_conditioning()`** ([código](../tests/test_reconstruction_instructions.py#L129))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `INSTRUCTIR_SINGLE_TASK.incompatibility`, `MIRAGE_AUTOMATIC.incompatibility`, `Request`.

- **`test_spanish_and_english_map_to_the_same_original_encoder_prompt()`** ([código](../tests/test_reconstruction_instructions.py#L136))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `instructir_prompt`, `interpret_reconstruction`.

- **`test_prompt_mapping_does_not_discard_unsupported_constraints(intent)`** ([código](../tests/test_reconstruction_instructions.py#L146)) · decoradores: `pytest.mark.parametrize('intent', [Request((Task.AUTO,)), Request((Task.DENOISE, Task.DEBLUR)), Request((Task.DENOISE,), preserve=(Task.DEBLUR,))])`
  Colabora mediante: `Request`, `instructir_prompt`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_invalid_contract_is_not_constructible(kwargs)`** ([código](../tests/test_reconstruction_instructions.py#L161)) · decoradores: `pytest.mark.parametrize('kwargs', [{'tasks': ()}, {'tasks': ('denoise',)}, {'tasks': (Task.DENOISE, Task.DENOISE)}, {'tasks': (Task.DENOISE,), 'preserve': (Task.DENOISE,)}, {'task…`
  Colabora mediante: `Request`, `float`, `pytest.mark.parametrize`, `pytest.raises`.

<a id="archivo-tests-test-reconstruction-phase0-planner-py"></a>

## `tests/test_reconstruction_phase0_planner.py`

[Archivo](../tests/test_reconstruction_phase0_planner.py) · import: `tests.test_reconstruction_phase0_planner`.

Research planner contracts; authored examples are not an independent benchmark.

- **`test_plan_contract(prompt, status, tasks, scale)`** ([código](../tests/test_reconstruction_phase0_planner.py#L64)) · decoradores: `pytest.mark.parametrize('prompt,status,tasks,scale', [('remove noise', 'ready', ('denoise',), 1), ('remove the noise from this photo', 'ready', ('denoise',), 1), ('denoise this im…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `plan_instruction`, `pytest.mark.parametrize`, `tuple`.

#### Clase `_FakeRuntime`

Base(s): `object`. [Código](../tests/test_reconstruction_phase0_planner.py#L71).

- **`_FakeRuntime.__init__(self)`** ([código](../tests/test_reconstruction_phase0_planner.py#L72))
  Actualiza estado: `self.calls`.

- **`_FakeRuntime.restore(self, image, prompt, *, cancel=None)`** ([código](../tests/test_reconstruction_phase0_planner.py#L75))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `image.astype`, `np.clip`, `self.calls.append`.

- **`test_ordered_execution_preserves_input_and_uses_one_runtime()`** ([código](../tests/test_reconstruction_phase0_planner.py#L80))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_FakeRuntime`, `execute_plan`, `len`, `np.all`, `np.full`, `plan_instruction`.

- **`test_x2_execution_increases_pixels_then_refines()`** ([código](../tests/test_reconstruction_phase0_planner.py#L90))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_FakeRuntime`, `execute_plan`, `np.all`, `np.full`, `plan_instruction`.

- **`test_region_preserves_every_pixel_outside_selection()`** ([código](../tests/test_reconstruction_phase0_planner.py#L99))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_FakeRuntime`, `execute_plan`, `np.all`, `np.array_equal`, `np.full`, `np.zeros`, `plan_instruction`.

- **`test_ambiguous_or_cancelled_plan_never_returns_partial_result()`** ([código](../tests/test_reconstruction_phase0_planner.py#L109))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Event`, `_FakeRuntime`, `cancel.set`, `execute_plan`, `np.all`, `np.full`, `plan_instruction`, `pytest.raises`.

<a id="archivo-tests-test-reconstruction-preview-py"></a>

## `tests/test_reconstruction_preview.py`

[Archivo](../tests/test_reconstruction_preview.py) · import: `tests.test_reconstruction_preview`.

Dependencias internas: `kernelft.application.reconstruction_instructions`, `kernelft.application.reconstruction_preview`, `kernelft.domain.neural_reconstruction`.

- **`test_region_exterior_is_bit_exact_and_inputs_are_immutable()`** ([código](../tests/test_reconstruction_preview.py#L9))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.any`, `np.arange`, `np.array_equal`, `np.full`, `np.shares_memory`, `np.zeros`, `original.copy`, `reshape`, `restored.copy`, `selection.copy`.

- **`test_blending_clamps_model_output_before_mix(strength, expected)`** ([código](../tests/test_reconstruction_preview.py#L26)) · decoradores: `pytest.mark.parametrize('strength,expected', [(0, [10, 20, 30]), (50, [132, 10, 79]), (100, [255, 0, 128])])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.array`, `pytest.mark.parametrize`, `result.tolist`.

- **`test_unexecutable_requests_cannot_be_composed(prompt)`** ([código](../tests/test_reconstruction_preview.py#L39)) · decoradores: `pytest.mark.parametrize('prompt', ['no quites ruido', 'remove noise maybe', 'remove object', 'remove noise in this selection', 'remove noise, keep blur', 'remove noise and remove …`
  Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.ones`, `np.zeros`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_model_capability_is_checked_before_composition()`** ([código](../tests/test_reconstruction_preview.py#L45))
  Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.ones`, `np.zeros`, `pytest.raises`.

- **`test_selection_cannot_be_silently_ignored_on_whole_image_request()`** ([código](../tests/test_reconstruction_preview.py#L51))
  Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.ones`, `np.zeros`, `pytest.raises`.

- **`test_invalid_or_empty_selections_do_not_expand_scope(selection)`** ([código](../tests/test_reconstruction_preview.py#L59)) · decoradores: `pytest.mark.parametrize('selection', [None, np.ones((2, 2), np.uint8), np.ones((3, 2), bool), np.zeros((2, 2), bool)])`
  Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.ones`, `np.zeros`, `pytest.mark.parametrize`, `pytest.raises`.

- **`test_invalid_model_output_is_rejected(restored)`** ([código](../tests/test_reconstruction_preview.py#L70)) · decoradores: `pytest.mark.parametrize('restored', [np.ones((2, 2, 3), np.uint8), np.ones((1, 2, 3), np.float32), np.full((2, 2, 3), np.nan), np.full((2, 2, 3), np.inf)])`
  Colabora mediante: `compose_reconstruction_preview`, `interpret_reconstruction`, `np.full`, `np.ones`, `np.zeros`, `pytest.mark.parametrize`, `pytest.raises`.

<a id="archivo-tests-test-reconstruction-qwen-pipeline-py"></a>

## `tests/test_reconstruction_qwen_pipeline.py`

[Archivo](../tests/test_reconstruction_qwen_pipeline.py) · import: `tests.test_reconstruction_qwen_pipeline`.

The local planner must never bypass review or mutate the document on failure.

Dependencias internas: `kernelft.application.reconstruction_pipeline`, `kernelft.application.reconstruction_plan_guard`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

#### Clase `FakeVisual`

Base(s): `object`. [Código](../tests/test_reconstruction_qwen_pipeline.py#L18).

- **`FakeVisual.__init__(self)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L19))
  Actualiza estado: `self.prompts`.

- **`FakeVisual.restore(self, image, prompt, *, cancel=None, token_limit=200)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L22))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `image.astype`, `np.minimum`, `self.prompts.append`.

- **`test_persistent_planner_protocol_matches_evaluated_system_prompt()`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L29))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `lab.is_file`, `lab.read_text`, `strip`.

- **`test_rejected_plan_never_calls_visual_model()`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L36))
  Colabora mediante: `QwenPlanner.__new__`, `planner.plan`, `pytest.raises`.

- **`test_ordered_passes_use_each_previous_output()`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeVisual`, `execute_plan`, `len`, `np.full`, `np.full_like`, `np.testing.assert_array_equal`.

- **`test_x2_preview_has_real_dimensions_and_is_not_applied(tmp_path)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L59))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakePlanner`, `FakeVisual`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `app.processEvents`, `controller.accept_loaded`, `coordinator.request`, `create_application`, `np.full`, `np.testing.assert_array_equal`, `time.perf_counter`, `time.sleep`, `window._present_document`, `window._show_page`, `window.close`, `window.reconstruction_view.apply_button.isEnabled`, `window.reconstruction_view.set_model_status`.

#### Clase `test_x2_preview_has_real_dimensions_and_is_not_applied.<local>.FakePlanner`

Base(s): `object`. [Código](../tests/test_reconstruction_qwen_pipeline.py#L70).

- **`test_x2_preview_has_real_dimensions_and_is_not_applied.<local>.FakePlanner.plan(self, request, *, cancel=None)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L71))
  Devuelve un resultado calculado o una decisión de salida.

- **`test_x2_preview_has_real_dimensions_and_is_not_applied.<local>.FakePlanner.close(self)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L75))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

- **`test_guard_checks_scale_against_request()`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L99))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `review_candidate`.

- **`test_stop_planner_discards_pending_change(tmp_path)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L109))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakeVisual`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `WaitingPlanner`, `app.processEvents`, `controller.accept_loaded`, `coordinator.cancel`, `coordinator.request`, `create_application`, `np.full`, `time.perf_counter`, `time.sleep`, `window._present_document`, `window.close`, `window.reconstruction_view.model_selector.currentIndex`.

#### Clase `test_stop_planner_discards_pending_change.<local>.WaitingPlanner`

Base(s): `object`. [Código](../tests/test_reconstruction_qwen_pipeline.py#L118).

- **`test_stop_planner_discards_pending_change.<local>.WaitingPlanner.plan(self, request, *, cancel=None)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L121))
  Puede lanzar explícitamente: `ReconstructionCancelled`. Colabora mediante: `ReconstructionCancelled`, `cancel.is_set`, `time.sleep`.

- **`test_stop_planner_discards_pending_change.<local>.WaitingPlanner.close(self)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L126))
  Actualiza estado: `self.closed`.

- **`test_stop_and_off_unload_idle_models_without_reloading(tmp_path)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L150))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakePlanner`, `FakeVisual`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `app.processEvents`, `controller.accept_loaded`, `coordinator.cancel`, `coordinator.select_model`, `create_application`, `np.full`, `window._present_document`, `window.close`, `window.reconstruction_view.cancel_button.isEnabled`, `window.reconstruction_view.model_selector.currentIndex`, `window.reconstruction_view.model_selector.setCurrentIndex`, `window.reconstruction_view.set_model_status`.

#### Clase `test_stop_and_off_unload_idle_models_without_reloading.<local>.FakePlanner`

Base(s): `object`. [Código](../tests/test_reconstruction_qwen_pipeline.py#L159).

- **`test_stop_and_off_unload_idle_models_without_reloading.<local>.FakePlanner.close(self)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L162))
  Actualiza estado: `self.closed`.

- **`test_run_preview_corrects_enhace_before_either_text_path(tmp_path)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L193))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `FakePlanner`, `FakeVisual`, `MainWindow`, `OpenCVImageProcessor`, `QtDocumentController`, `app.processEvents`, `controller.accept_loaded`, `create_application`, `np.full`, `np.testing.assert_array_equal`, `time.perf_counter`, `time.sleep`, `view.compare.currentText`, `view.message.text`, `view.model_selector.setCurrentIndex`, `view.preview_button.click`, `view.preview_button.isEnabled`, `view.prompt.setPlainText`, `view.set_model_status`, `window._present_document`, `window._show_page`, `window.close`.

#### Clase `test_run_preview_corrects_enhace_before_either_text_path.<local>.FakePlanner`

Base(s): `object`. [Código](../tests/test_reconstruction_qwen_pipeline.py#L224).

- **`test_run_preview_corrects_enhace_before_either_text_path.<local>.FakePlanner.plan(self, request, *, cancel=None)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L227))
  Actualiza estado: `self.request`. Devuelve un resultado calculado o una decisión de salida.

- **`test_run_preview_corrects_enhace_before_either_text_path.<local>.FakePlanner.close(self)`** ([código](../tests/test_reconstruction_qwen_pipeline.py#L232))
  Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.

<a id="archivo-tests-test-reconstruction-request-policy-py"></a>

## `tests/test_reconstruction_request_policy.py`

[Archivo](../tests/test_reconstruction_request_policy.py) · import: `tests.test_reconstruction_request_policy`.

Dependencias internas: `kernelft.application.reconstruction_request_policy`.

- **`test_frozen_ambiguous_and_unsupported_cases_are_not_sent_to_visual_model()`** ([código](../tests/test_reconstruction_request_policy.py#L6))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`, `corpus`.

- **`test_supported_restorations_are_not_blocked()`** ([código](../tests/test_reconstruction_request_policy.py#L12))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_common_enhance_typo_is_corrected_before_preflight_and_inference()`** ([código](../tests/test_reconstruction_request_policy.py#L22))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`, `normalize_restoration_prompt`.

- **`test_unlisted_object_removal_is_not_treated_as_restoration()`** ([código](../tests/test_reconstruction_request_policy.py#L29))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_region_needs_selection_without_confusing_person_with_object_removal()`** ([código](../tests/test_reconstruction_request_policy.py#L41))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_named_size_and_vague_quality_need_detail()`** ([código](../tests/test_reconstruction_request_policy.py#L46))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_explicit_no_change_is_noop()`** ([código](../tests/test_reconstruction_request_policy.py#L52))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_external_instruction_is_not_an_image_edit()`** ([código](../tests/test_reconstruction_request_policy.py#L57))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_restoration_words_are_not_mistaken_for_object_or_pose_edits()`** ([código](../tests/test_reconstruction_request_policy.py#L61))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_scene_motion_and_viewpoint_are_outside_restoration()`** ([código](../tests/test_reconstruction_request_policy.py#L73))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_restorative_phrase_does_not_hide_separate_object_or_pose_edit()`** ([código](../tests/test_reconstruction_request_policy.py#L83))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `check_request`.

- **`test_resolution_intent_is_distinct_from_sharpening_alone()`** ([código](../tests/test_reconstruction_request_policy.py#L92))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `requests_resolution`.

<a id="archivo-tests-test-release-15-py"></a>

## `tests/test_release_15.py`

[Archivo](../tests/test_release_15.py) · import: `tests.test_release_15`.

Release regressions for migration, failed writes and protected PNG exports.

Dependencias internas: `kernelft.domain.models`, `kernelft.infrastructure.paths`, `kernelft.infrastructure.settings`, `kernelft.ui.qt.app`, `kernelft.ui.qt.views.neural_edge_view`, `kernelft.ui.qt.views.reconstruction_view`.

- **`test_bootstrap_imports_legacy_gallery_before_presenting_it(tmp_path, monkeypatch)`** ([código](../tests/test_release_15.py#L18))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AppPaths`, `AppSettings`, `GalleryQuery`, `JsonSettingsRepository`, `_build_runtime_services`, `cv2.imwrite`, `exists`, `gallery.page`, `gallery.repository.engine.dispose`, `legacy.mkdir`, `monkeypatch.setattr`, `np.full`, `paths.config_dir.mkdir`, `save`, `str`.

- **`test_failed_legacy_registration_cleans_copies_and_retries(tmp_path, monkeypatch)`** ([código](../tests/test_release_15.py#L34))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `cv2.imwrite`, `legacy.mkdir`, `list`, `monkeypatch.setattr`, `np.full`, `range`, `repository.engine.dispose`, `service.gallery_dir.iterdir`, `service.import_legacy`, `service.settings_repository.load`, `service_for`, `source.read_bytes`, `str`.

- **`test_failed_legacy_registration_cleans_copies_and_retries.<local>.fail(_item)`** ([código](../tests/test_release_15.py#L42))
  Puede lanzar explícitamente: `OSError`. Colabora mediante: `OSError`.

- **`test_neural_exports_preserve_source_and_gallery(tmp_path, monkeypatch, view_type, method, destination_kind)`** ([código](../tests/test_release_15.py#L57)) · decoradores: `pytest.mark.parametrize('view_type,method', [(NeuralEdgeView, '_export_png'), (ReconstructionView, '_export')]), pytest.mark.parametrize('destination_kind', ['source', 'gallery', 'external'])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `app.processEvents`, `create_application`, `cv2.imread`, `gallery.mkdir`, `getattr`, `managed.read_bytes`, `managed.write_bytes`, `monkeypatch.setattr`, `np.full`, `np.testing.assert_array_equal`, `pytest.mark.parametrize`, `source.read_bytes`, `source.write_bytes`, `str`, `view.close`, `view.set_document`, `view.show_preview`, `view_type`.

<a id="archivo-tests-test-release-updates-py"></a>

## `tests/test_release_updates.py`

[Archivo](../tests/test_release_updates.py) · import: `tests.test_release_updates`.

Contract for manually distributed releases; no authenticated updater.

Dependencias internas: `kernelft`.

- **`test_release_distribution_is_manual_and_changelog_is_bundled()`** ([código](../tests/test_release_updates.py#L8))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `json.loads`, `read_text`.

- **`test_installer_upgrade_keeps_program_identity_and_never_deletes_user_data()`** ([código](../tests/test_release_updates.py#L17))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `read_text`.

<a id="archivo-tests-test-scharr-regression-py"></a>

## `tests/test_scharr_regression.py`

[Archivo](../tests/test_scharr_regression.py) · import: `tests.test_scharr_regression`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.domain.selections`.

- **`test_scharr_matches_frozen_legacy_on_readonly_strided_and_small_inputs(direction)`** ([código](../tests/test_scharr_regression.py#L14)) · decoradores: `pytest.mark.parametrize('direction', ['X', 'Y', 'Magnitude'])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CandidateScharrProcessor`, `LegacyScharrProcessor`, `after.apply_filter`, `before.apply_filter`, `dict`, `image.transpose`, `integers`, `np.full_like`, `np.random.default_rng`, `np.shares_memory`, `np.testing.assert_array_equal`, `np.zeros_like`, `product`, `pytest.mark.parametrize`, `source.copy`, `source.setflags`.

- **`test_scharr_tone_zone_kernel_history_preserves_frames_under_eviction(budget_frames)`** ([código](../tests/test_scharr_regression.py#L34)) · decoradores: `pytest.mark.parametrize('budget_frames', [0, 2])`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `CandidateScharrProcessor`, `FilterOperation`, `ImageDocument`, `KernelOperation`, `LegacyScharrProcessor`, `MaskFilterOperation`, `PackedMask.from_array`, `ToneOperation`, `commit`, `getattr`, `integers`, `np.random.default_rng`, `np.testing.assert_array_equal`, `np.zeros`, `pytest.mark.parametrize`.

<a id="archivo-tests-test-security-hardening-py"></a>

## `tests/test_security_hardening.py`

[Archivo](../tests/test_security_hardening.py) · import: `tests.test_security_hardening`.

Regressions for the 1.6 security review: each test pins one verified finding.

Datos/constantes del módulo: `ROOT`.

Dependencias internas: `kernelft.application.gallery_service`, `kernelft.domain.models`, `kernelft.infrastructure.image_processor`, `kernelft.infrastructure.neural_edge`, `kernelft.infrastructure.reconstruction_planner`, `kernelft.infrastructure.settings`.

- **`_png(width: int, height: int) -> bytes`** ([código](../tests/test_security_hardening.py#L19))
  Devuelve `bytes`. Colabora mediante: `chunk`, `join`, `range`, `struct.pack`, `zlib.compress`.

- **`_png.<local>.chunk(kind: bytes, content: bytes) -> bytes`** ([código](../tests/test_security_hardening.py#L22))
  Devuelve `bytes`. Colabora mediante: `len`, `struct.pack`, `zlib.crc32`.

- **`test_images_open_from_non_ascii_paths(tmp_path, name)`** ([código](../tests/test_security_hardening.py#L30)) · decoradores: `pytest.mark.parametrize('name', ['año_ñandú.png', 'фото.png', '写真.png', 'emoji🙂.png'])`
  cv2.imread failed for any non-ASCII path on Windows (e.g. a Windows user named José). Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `astype`, `cv2.imencode`, `np.array_equal`, `np.random.default_rng`, `path.write_bytes`, `pytest.mark.parametrize`, `random`, `read`, `tobytes`.

- **`test_gallery_converts_and_imports_from_non_ascii_folders(tmp_path)`** ([código](../tests/test_security_hardening.py#L39))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GalleryService`, `JsonSettingsRepository`, `Repo`, `SaveGalleryRequest`, `astimezone`, `converted.file_path.exists`, `datetime.now`, `np.full`, `service.convert_format`, `service.save`.

#### Clase `test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo`

Base(s): `object`. [Código](../tests/test_security_hardening.py#L45).

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.__init__(self)`** ([código](../tests/test_security_hardening.py#L46))
  Actualiza estado: `self.items`.

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.add(self, item)`** ([código](../tests/test_security_hardening.py#L49))
  Devuelve un resultado calculado o una decisión de salida.

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.get(self, item_id)`** ([código](../tests/test_security_hardening.py#L53))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `self.items.get`.

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.is_trashed(self, _)`** ([código](../tests/test_security_hardening.py#L56))
  Devuelve un resultado calculado o una decisión de salida.

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.update_metadata(self, item_id, **fields)`** ([código](../tests/test_security_hardening.py#L59))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `replace`.

- **`test_gallery_converts_and_imports_from_non_ascii_folders.<local>.Repo.find_by_checksum(self, _)`** ([código](../tests/test_security_hardening.py#L64))
  Devuelve un resultado calculado o una decisión de salida.

- **`test_decompression_bomb_is_refused_before_allocation(tmp_path)`** ([código](../tests/test_security_hardening.py#L75))
  A ~1 MB PNG declaring 400 MP decoded into 1.1 GB. KernelFT now caps decoding at 120 MP. Runs in a fresh interpreter because the cap must be set before OpenCV loads. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `_png`, `bomb.write_bytes`, `os.environ.items`, `result.stdout.strip`, `str`, `subprocess.run`.

- **`test_planner_request_cannot_open_new_chat_turns()`** ([código](../tests/test_security_hardening.py#L89))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `len`, `user_turn`.

- **`test_malformed_contract_is_a_controlled_error(field, value)`** ([código](../tests/test_security_hardening.py#L100)) · decoradores: `pytest.mark.parametrize('field,value', [('defaults', None), ('format_version', None), ('support_threshold', ''), ('range', 3), ('presets', {'balanced': 'x'}), ('presets', {'balanc…`
  Colabora mediante: `NeuralEdgeModelContract.from_mapping`, `json.loads`, `pytest.mark.parametrize`, `pytest.raises`, `read_text`.

- **`test_release_preparation_checks_model_hash_without_assert()`** ([código](../tests/test_security_hardening.py#L108))
  packaging/prepare.py used 'assert' for the model checksum; -O builds drop asserts. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `read_text`.

- **`test_pillow_is_not_a_runtime_dependency()`** ([código](../tests/test_security_hardening.py#L114))
  Pillow is unused by the product and carried 42 advisories; it stays a test-only tool. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `lower`, `path.read_text`, `pyproject.split`, `read_text`, `rglob`.

<a id="archivo-tests-test-shell-status-py"></a>

## `tests/test_shell_status.py`

[Archivo](../tests/test_shell_status.py) · import: `tests.test_shell_status`.

Footer wording is pure formatting, so it is tested without creating a window.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.shell.export`, `kernelft.ui.qt.shell.status`.

- **`document()`** ([código](../tests/test_shell_status.py#L16)) · decoradores: `pytest.fixture`
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `FilterOperation`, `ImageDocument`, `OpenCVImageProcessor`, `Path`, `document.commit`, `np.full`.

- **`test_history_context_without_document()`** ([código](../tests/test_shell_status.py#L24))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `history_context`.

- **`test_history_context_reports_mode_size_and_cursor(document)`** ([código](../tests/test_shell_status.py#L29))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `document.undo`, `history_context`.

- **`test_neural_edge_context(document)`** ([código](../tests/test_shell_status.py#L37))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `neural_edge_context`.

- **`test_page_context(page, detail, expected)`** ([código](../tests/test_shell_status.py#L54)) · decoradores: `pytest.mark.parametrize(('page', 'detail', 'expected'), [('gallery', None, '| MODE GALLERY | HISTORY --'), ('docs', 'x', '| MODE DOCS | TOPIC KERNELS | x | HISTORY --'), ('setting…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `page_context`, `pytest.mark.parametrize`.

- **`test_export_path_adds_extension_from_filter(typed, selected, expected)`** ([código](../tests/test_shell_status.py#L67)) · decoradores: `pytest.mark.parametrize(('typed', 'selected', 'expected'), [('out', 'PNG (*.png)', 'out.png'), ('out', 'JPEG (*.jpg *.jpeg)', 'out.jpg'), ('out', 'WebP (*.webp)', 'out.webp'), ('o…`
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Path`, `export_path`, `pytest.mark.parametrize`.

<a id="archivo-tests-test-ui-logic-py"></a>

## `tests/test_ui_logic.py`

[Archivo](../tests/test_ui_logic.py) · import: `tests.test_ui_logic`.

Dependencias internas: `kernelft.ui.themes`.

- **`test_theme_catalog_keeps_existing_palettes_and_settings_additions()`** ([código](../tests/test_ui_logic.py#L8))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `set`.

- **`test_brand_assets_are_packaged_and_keep_expected_geometry()`** ([código](../tests/test_ui_logic.py#L17))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Image.open`, `asset_root.joinpath`, `joinpath`, `resources.as_file`, `resources.files`.

<a id="archivo-tests-test-zone-kernel-py"></a>

## `tests/test_zone_kernel.py`

[Archivo](../tests/test_zone_kernel.py) · import: `tests.test_zone_kernel`.

Dependencias internas: `kernelft.application.document`, `kernelft.domain.kernels`, `kernelft.domain.operations`, `kernelft.domain.selections`, `kernelft.infrastructure.image_processor`, `kernelft.ui.editor_logic`.

- **`patterned_image(height=17, width=19)`** ([código](../tests/test_zone_kernel.py#L16))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `np.arange`, `reshape`.

- **`test_packed_mask_round_trip_and_exact_composition()`** ([código](../tests/test_zone_kernel.py#L21))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `PackedMask.from_array`, `len`, `np.array_equal`, `np.testing.assert_array_equal`, `np.zeros`, `packed.to_array`, `patterned_image`, `processor.apply_filter_to_mask`.

- **`test_grid_selection_has_hard_edges_on_non_divisible_dimensions()`** ([código](../tests/test_zone_kernel.py#L37))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `OpenCVImageProcessor`, `frozenset`, `np.array_equal`, `np.testing.assert_array_equal`, `np.zeros`, `patterned_image`, `processor.apply_filter_to_cells`, `round`.

- **`test_pixel_mask_history_replays_and_new_edit_replaces_redo_branch()`** ([código](../tests/test_zone_kernel.py#L50))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `ImageDocument`, `KernelOperation`, `MaskFilterOperation`, `OpenCVImageProcessor`, `PackedMask.from_array`, `ZoneFilterOperation`, `document.commit`, `document.current.copy`, `document.redo`, `document.undo`, `frozenset`, `np.testing.assert_array_equal`, `np.zeros`, `patterned_image`.

- **`test_identity_kernels_support_every_editor_size(size)`** ([código](../tests/test_zone_kernel.py#L73)) · decoradores: `pytest.mark.parametrize('size', (3, 5, 7))`
  Colabora mediante: `KernelOperation`, `OpenCVImageProcessor`, `np.testing.assert_array_equal`, `operation.apply`, `patterned_image`, `pytest.mark.parametrize`, `range`, `tuple`.

- **`test_kernel_presets_include_exact_scharr_pair_and_reject_non_finite_values()`** ([código](../tests/test_zone_kernel.py#L82))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `KernelOperation`, `float`, `pytest.raises`, `range`, `tuple`.

- **`test_line_interpolation_and_toroidal_navigation()`** ([código](../tests/test_zone_kernel.py#L96))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `abs`, `all`, `line_points`, `list`, `max`, `toroidal_target`, `zip`.

- **`test_zone_and_kernel_drafts_are_independent_per_mode_and_size()`** ([código](../tests/test_zone_kernel.py#L108))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `KernelDrafts`, `ZoneDrafts`, `add`, `kernels.matrix`, `zones.cells`, `zones.reset`.

<a id="archivo-tools-export-pidi-edge-model-py"></a>

## `tools/export_pidi_edge_model.py`

[Archivo](../tools/export_pidi_edge_model.py) · import: `tools.export_pidi_edge_model`.

Export a released PiDi-Edge checkpoint as KernelFT's bundled Neural Edge model. Runs in an environment with torch + onnx and a checkout of github.com/nguille0307/pidi-edge with the v1.0 release weights in ''weights/'': python tools/export_pidi_edge_model.py --pidi-edge <checkout> Writes kernelft/bundled_model/{model.onnx, contract.json} after checking the checkpoint against the repository's published SHA-256 and the ONNX graph against PyTorch.

Datos/constantes del módulo: `ROOT`, `CHECKPOINT`, `PRESETS`.

- **`main() -> None`** ([código](../tools/export_pidi_edge_model.py#L28))
  Puede lanzar explícitamente: `SystemExit`. Colabora mediante: `Export`, `SystemExit`, `argparse.ArgumentParser`, `build_pidi_edge`, `checkpoint.read_bytes`, `eval`, `float`, `hashlib.sha256`, `hexdigest`, `json.dumps`, `json.loads`, `manual_seed`, `max`, `model`, `model.eval`, `model.load_state_dict`, `model.parameters`, `np.abs`, `numpy`, `onnx_path.read_bytes`, `ort.InferenceSession`, `p.numel`, `parser.add_argument`, `parser.parse_args`, `pidi_edge.resolve`, `print`, `probe.numpy`, `read_text`, `reparameterize`, `session.run`, `str`, `sum`, `sys.path.insert`, `torch.Generator`, `torch.inference_mode`, `torch.load`, `torch.onnx.export`, `torch.rand`, `write_text`.

#### Clase `main.<local>.Export`

Base(s): `torch.nn.Module`. [Código](../tools/export_pidi_edge_model.py#L47).

- **`main.<local>.Export.__init__(self, inner)`** ([código](../tools/export_pidi_edge_model.py#L48))
  Actualiza estado: `self.inner`. Colabora mediante: `__init__`, `super`.

- **`main.<local>.Export.forward(self, rgb)`** ([código](../tools/export_pidi_edge_model.py#L52))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `self.inner.forward_export`.

<a id="archivo-tools-generate-architecture-reference-py"></a>

## `tools/generate_architecture_reference.py`

[Archivo](../tools/generate_architecture_reference.py) · import: `tools.generate_architecture_reference`.

Generate the 1.5 symbol reference by static AST inspection, without importing product code.

Datos/constantes del módulo: `ROOT`, `OUTPUT`, `EXTRA`, `PUBLISHED_TOOLS`.

- **`selected_sources(root: Path=ROOT) -> list[str]`** ([código](../tools/generate_architecture_reference.py#L22))
  Use versioned product/tests plus the explicit new release files; exclude private labs. Devuelve `list[str]`. Colabora mediante: `Path`, `is_file`, `name.endswith`, `name.startswith`, `names.extend`, `sorted`, `splitlines`, `str`, `subprocess.check_output`.

- **`dotted(node: ast.AST) -> str`** ([código](../tools/generate_architecture_reference.py#L34))
  Render only readable names for a call target; omit arbitrary expression contents. Devuelve `str`. Colabora mediante: `dotted`, `isinstance`.

- **`short(value: str, limit: int=180) -> str`** ([código](../tools/generate_architecture_reference.py#L44))
  Keep signatures readable without dumping large defaults or model prompts. Devuelve `str`. Colabora mediante: `join`, `len`, `replace`, `value.split`.

- **`local_nodes(node: ast.AST)`** ([código](../tools/generate_architecture_reference.py#L50))
  Visit a function body without attributing nested callback bodies to its effects. Produce elementos de forma incremental. Colabora mediante: `ast.iter_child_nodes`, `isinstance`, `local_nodes`.

- **`describe_function(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str`** ([código](../tools/generate_architecture_reference.py#L59))
  Describe source-visible effects, returns and calls without inventing runtime guarantees. Devuelve `str`. Colabora mediante: `any`, `ast.get_docstring`, `ast.unparse`, `dotted`, `isinstance`, `join`, `list`, `local_nodes`, `parts.append`, `short`, `sorted`, `startswith`.

- **`module_name(name: str) -> str`** ([código](../tools/generate_architecture_reference.py#L89))
  Convert a repository source path into its import name. Devuelve `str`. Colabora mediante: `name.removesuffix`, `removesuffix`, `replace`.

- **`imports_for(tree: ast.Module, name: str) -> set[str]`** ([código](../tools/generate_architecture_reference.py#L94))
  Resolve internal import edges, including imports made inside functions. Devuelve `set[str]`. Colabora mediante: `alias.name.startswith`, `ast.walk`, `edges.add`, `edges.update`, `isinstance`, `join`, `len`, `module_name`, `name.endswith`, `set`, `split`, `target.startswith`.

- **`write_symbols(lines: list[str], nodes: list[ast.stmt], name: str, prefix: str='') -> tuple[int, int]`** ([código](../tools/generate_architecture_reference.py#L114))
  Document every named class/function, including callbacks nested inside functions. Devuelve `tuple[int, int]`. Colabora mediante: `ast.get_docstring`, `ast.unparse`, `describe_function`, `getattr`, `isinstance`, `join`, `lines.extend`, `short`, `write_symbols`.

- **`generate(root: Path=ROOT, output: Path=OUTPUT) -> tuple[int, int, int]`** ([código](../tools/generate_architecture_reference.py#L157))
  Write deterministic source-relative Markdown and report complete symbol counts. Puede lanzar explícitamente: `RuntimeError`. Devuelve `tuple[int, int, int]`. Colabora mediante: `RuntimeError`, `add`, `ast.get_docstring`, `ast.parse`, `ast.walk`, `defaultdict`, `edges.items`, `imports_for`, `isinstance`, `join`, `len`, `lines.append`, `lines.extend`, `lines.insert`, `module_name`, `name.replace`, `output.parent.mkdir`, `output.write_text`, `read_text`, `replace`, `rstrip`, `selected_sources`, `short`, `sorted`, `sum`, `trees.items`, `trees.values`, `write_symbols`.

<a id="archivo-tools-generate-doc-examples-py"></a>

## `tools/generate_doc_examples.py`

[Archivo](../tools/generate_doc_examples.py) · import: `tools.generate_doc_examples`.

Generate deterministic documentation images through KernelFT's real engine.

Datos/constantes del módulo: `PROJECT_ROOT`, `DEFAULT_OUTPUT`.

Dependencias internas: `kernelft.domain.kernels`, `kernelft.domain.operations`, `kernelft.infrastructure.image_processor`.

- **`synthetic_reference() -> np.ndarray`** ([código](../tools/generate_doc_examples.py#L22))
  Return a fixed BGR image with gradients, edges, texture and fine text. Devuelve `np.ndarray`. Colabora mediante: `astype`, `cv2.circle`, `cv2.line`, `cv2.putText`, `cv2.rectangle`, `image.astype`, `integers`, `np.clip`, `np.indices`, `np.random.default_rng`, `np.stack`, `range`.

- **`_wide_kernel(size: int) -> tuple[tuple[float, ...], ...]`** ([código](../tools/generate_doc_examples.py#L43))
  Devuelve `tuple[tuple[float, ...], ...]`. Colabora mediante: `enumerate`, `float`, `np.zeros`, `sum`, `tuple`.

- **`generate(output: Path) -> dict[str, object]`** ([código](../tools/generate_doc_examples.py#L56))
  Puede lanzar explícitamente: `OSError`. Devuelve `dict[str, object]`. Colabora mediante: `FilterOperation`, `KernelOperation`, `OSError`, `OpenCVImageProcessor`, `_wide_kernel`, `cv2.imwrite`, `destination.read_bytes`, `filters.items`, `freeze_filter_parameters`, `hashlib.sha256`, `hexdigest`, `int`, `json.dumps`, `kernels.items`, `operation.apply`, `output.mkdir`, `processor.apply_filter`, `processor.apply_filter_to_cells`, `results.items`, `str`, `synthetic_reference`, `write_text`.

- **`main() -> int`** ([código](../tools/generate_doc_examples.py#L132))
  Devuelve `int`. Colabora mediante: `argparse.ArgumentParser`, `args.output.resolve`, `generate`, `len`, `parser.add_argument`, `parser.parse_args`, `print`.

<a id="archivo-tools-neural-edge-refinement-study-py"></a>

## `tools/neural_edge_refinement_study.py`

[Archivo](../tools/neural_edge_refinement_study.py) · import: `tools.neural_edge_refinement_study`.

Reproducible, experimental postprocessing study; does not modify model/UI.

Dependencias internas: `kernelft.infrastructure.neural_edge`.

- **`positions(n, tile, overlap=64)`** ([código](../tools/neural_edge_refinement_study.py#L18))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `list`, `max`, `range`, `set`, `sorted`.

- **`infer(session, features, tile)`** ([código](../tools/neural_edge_refinement_study.py#L22))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `max`, `np.ascontiguousarray`, `np.hanning`, `np.maximum`, `np.outer`, `np.pad`, `np.zeros`, `np.zeros_like`, `positions`, `session.run`.

- **`thin_response(image, probability)`** ([código](../tools/neural_edge_refinement_study.py#L41))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `cv2.GaussianBlur`, `cv2.Sobel`, `cv2.remap`, `image.astype`, `np.arctan2`, `np.cos`, `np.indices`, `np.sin`, `np.where`, `sum`.

- **`mask_from(nms, high, low_ratio=0.5, min_length=8)`** ([código](../tools/neural_edge_refinement_study.py#L54))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `astype`, `cv2.connectedComponentsWithStats`, `np.unique`, `np.zeros`.

- **`score(mask, target, tolerance=2)`** ([código](../tools/neural_edge_refinement_study.py#L65))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `cv2.dilate`, `cv2.getStructuringElement`, `float`, `mask.astype`, `mask.sum`, `max`, `sum`, `target.astype`, `target.sum`.

- **`fixture(seed)`** ([código](../tools/neural_edge_refinement_study.py#L74))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `cv2.circle`, `int`, `np.random.default_rng`, `np.zeros`, `np.zeros_like`, `range`, `rng.integers`, `tuple`.

- **`main()`** ([código](../tools/neural_edge_refinement_study.py#L89))
  Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `Image.fromarray`, `Image.new`, `ImageDraw.Draw`, `append`, `argparse.ArgumentParser`, `args.model.read_bytes`, `astype`, `build_rgb_guidance`, `calibration.items`, `canvas.paste`, `canvas.save`, `crop.astype`, `cv2.cvtColor`, `cv2.dilate`, `cv2.getStructuringElement`, `cv2.imread`, `cv2.warpAffine`, `draw.text`, `enumerate`, `fixture`, `float`, `hashlib.sha256`, `hexdigest`, `holdout.append`, `im.thumbnail`, `infer`, `int`, `json.dumps`, `mask.astype`, `mask.mean`, `mask_from`, `max`, `mean`, `np.abs`, `np.clip`, `np.float32`, `np.mean`, `np.ones`, `np.random.default_rng`, `np.save`, `original.mean`, `ort.InferenceSession`, `ort.SessionOptions`, `out.mkdir`, `panels.append`, `parser.add_argument`, `parser.parse_args`, `print`, `range`, `rng.normal`, `save`, `score`, `str`, `sum`, `thin_response`, `time.time`, `variants.items`, `write_text`.

- **`main.<local>.save(name, mask)`** ([código](../tools/neural_edge_refinement_study.py#L124))
  Devuelve un resultado calculado o una decisión de salida. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `any`, `cv2.cvtColor`, `cv2.imwrite`, `mask.astype`, `np.array_equal`, `np.zeros_like`, `str`.

<a id="archivo-tools-neural-reconstruction-gain-preview-py"></a>

## `tools/neural_reconstruction_gain_preview.py`

[Archivo](../tools/neural_reconstruction_gain_preview.py) · import: `tools.neural_reconstruction_gain_preview`.

Standalone CPU preview for the research photometric MIRAGE checkpoint. Export with the Python 3.12 research environment, then run the preview with the Kernelft Python environment. This is not registered in the product UI.

Dependencias internas: `kernelft.application.reconstruction_gain_preview`, `kernelft.ui.qt.widgets.raster_image_view`.

- **`_digest(path: Path) -> str`** ([código](../tools/neural_reconstruction_gain_preview.py#L15))
  Devuelve `str`. Colabora mediante: `digest.hexdigest`, `digest.update`, `hashlib.sha256`, `iter`, `path.open`.

- **`export_split_model(root: Path, threads: int) -> Path`** ([código](../tools/neural_reconstruction_gain_preview.py#L23))
  Export denoised RGB and estimated gain as separate ONNX outputs. Puede lanzar explícitamente: `FileNotFoundError`, `RuntimeError`. Devuelve `Path`. Colabora mediante: `FileNotFoundError`, `PhotometricMirage`, `RuntimeError`, `SplitOutputs`, `_digest`, `checkpoint_path.is_file`, `checks.append`, `eval`, `expected_denoised.numpy`, `expected_gain.numpy`, `float`, `image.numpy`, `json.dumps`, `load_reference_model`, `model.denoiser.conditioner.load_state_dict`, `model.eval`, `model.exposure.load_state_dict`, `np.abs`, `np.load`, `np.max`, `onnx.checker.check_model`, `onnx.load`, `ort.InferenceSession`, `ort.SessionOptions`, `root.resolve`, `session.run`, `split`, `str`, `sys.path.insert`, `torch.from_numpy`, `torch.load`, `torch.no_grad`, `torch.onnx.export`, `torch.set_num_threads`, `write_text`.

#### Clase `export_split_model.<local>.SplitOutputs`

Base(s): `nn.Module`. [Código](../tools/neural_reconstruction_gain_preview.py#L47).

- **`export_split_model.<local>.SplitOutputs.__init__(self, network)`** ([código](../tools/neural_reconstruction_gain_preview.py#L48))
  Actualiza estado: `self.network`. Colabora mediante: `__init__`, `super`.

- **`export_split_model.<local>.SplitOutputs.forward(self, image)`** ([código](../tools/neural_reconstruction_gain_preview.py#L52))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `clamp`, `self.network.denoise`, `self.network.gain`.

- **`show_preview(model_path: Path, initial_image: Path | None, threads: int) -> int`** ([código](../tools/neural_reconstruction_gain_preview.py#L95))
  Puede lanzar explícitamente: `FileNotFoundError`, `ValueError`. Devuelve `int`. Colabora mediante: `FileNotFoundError`, `PreviewWindow`, `QApplication`, `QApplication.instance`, `ValueError`, `_digest`, `app.exec`, `json.loads`, `metadata_path.is_file`, `metadata_path.read_text`, `model_path.is_file`, `model_path.resolve`, `model_path.with_name`, `window.load_image`, `window.show`.

#### Clase `show_preview.<local>.Inference`

Base(s): `QThread`. [Código](../tools/neural_reconstruction_gain_preview.py#L120).

- **`show_preview.<local>.Inference.__init__(self, rgb: np.ndarray)`** ([código](../tools/neural_reconstruction_gain_preview.py#L124))
  Actualiza estado: `self.rgb`. Colabora mediante: `__init__`, `rgb.copy`, `super`.

- **`show_preview.<local>.Inference.run(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L128))
  Puede lanzar explícitamente: `ValueError`. Colabora mediante: `ValueError`, `all`, `astype`, `float`, `gain_from_ev`, `np.ascontiguousarray`, `np.isfinite`, `ort.InferenceSession`, `ort.SessionOptions`, `self.failed.emit`, `self.ready.emit`, `self.rgb.transpose`, `session.run`, `str`, `transpose`.

#### Clase `show_preview.<local>.PreviewWindow`

Base(s): `QMainWindow`. [Código](../tools/neural_reconstruction_gain_preview.py#L147).

- **`show_preview.<local>.PreviewWindow.__init__(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L148))
  Actualiza estado: `self.denoised`, `self.gain_label`, `self.gain_slider`, `self.open_button`, `self.original`, `self.original_view`, `self.result`, `self.result_view`, `self.run_button`, `self.save_button`, `self.source_path`, `self.status`, `self.suggested_ev`, `self.suggestion_button`, `self.suggestion_label`, `self.task`, `self.worker`. Colabora mediante: `QComboBox`, `QHBoxLayout`, `QLabel`, `QPushButton`, `QSlider`, `QVBoxLayout`, `QWidget`, `RasterImageView`, `__init__`, `column.addWidget`, `controls.addWidget`, `layout.addLayout`, `layout.addWidget`, `layout.setSpacing`, `self.gain_slider.setRange`, `self.gain_slider.valueChanged.connect`, `self.open_button.clicked.connect`, `self.resize`, `self.run_button.clicked.connect`, `self.run_button.setEnabled`, `self.save_button.clicked.connect`, `self.save_button.setEnabled`, `self.setCentralWidget`, `self.setStyleSheet`, `self.setWindowTitle`, `self.suggestion_button.clicked.connect`, `self.suggestion_button.setEnabled`, `self.task.addItem`, `self.task.currentIndexChanged.connect`, `self.task.setCurrentIndex`, `super`, `title.setStyleSheet`, `toolbar.addStretch`, `toolbar.addWidget`, `view.setDragMode`, `views.addLayout`.

- **`show_preview.<local>.PreviewWindow.open_image(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L223))
  Colabora mediante: `Path`, `QFileDialog.getOpenFileName`, `self.load_image`.

- **`show_preview.<local>.PreviewWindow.load_image(self, path: Path)`** ([código](../tools/neural_reconstruction_gain_preview.py#L230))
  Actualiza estado: `self.denoised`, `self.original`, `self.result`, `self.source_path`, `self.suggested_ev`. Puede lanzar explícitamente: `ValueError`. Colabora mediante: `Image.open`, `ImageOps.exif_transpose`, `QMessageBox.warning`, `ValueError`, `convert`, `copy`, `np.array`, `path.resolve`, `self.gain_slider.setValue`, `self.original_view.set_image`, `self.result_view.set_image`, `self.run_button.setEnabled`, `self.save_button.setEnabled`, `self.status.setText`, `self.suggestion_button.setEnabled`, `self.suggestion_label.setText`, `str`.

- **`show_preview.<local>.PreviewWindow.infer(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L254))
  Actualiza estado: `self.worker`. Colabora mediante: `Inference`, `self.open_button.setEnabled`, `self.run_button.setEnabled`, `self.save_button.setEnabled`, `self.status.setText`, `self.suggestion_button.setEnabled`, `self.worker.failed.connect`, `self.worker.finished.connect`, `self.worker.isRunning`, `self.worker.ready.connect`, `self.worker.start`.

- **`show_preview.<local>.PreviewWindow.accept_result(self, denoised, gain)`** ([código](../tools/neural_reconstruction_gain_preview.py#L268))
  Actualiza estado: `self.denoised`, `self.suggested_ev`. Colabora mediante: `float`, `np.log2`, `self.compose`, `self.status.setText`, `self.suggestion_button.setEnabled`, `self.suggestion_label.setText`.

- **`show_preview.<local>.PreviewWindow.show_failure(self, error)`** ([código](../tools/neural_reconstruction_gain_preview.py#L278))
  Colabora mediante: `QMessageBox.warning`, `self.status.setText`.

- **`show_preview.<local>.PreviewWindow.finish_inference(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L282))
  Actualiza estado: `self.worker`. Colabora mediante: `self.open_button.setEnabled`, `self.run_button.setEnabled`.

- **`show_preview.<local>.PreviewWindow.use_suggestion(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L287))
  Colabora mediante: `round`, `self.gain_slider.setValue`.

- **`show_preview.<local>.PreviewWindow.compose(self, *_)`** ([código](../tools/neural_reconstruction_gain_preview.py#L291))
  Actualiza estado: `self.result`. Colabora mediante: `PhotometricTask`, `compose_photometric_preview`, `copy`, `gain_from_ev`, `self.gain_label.setText`, `self.gain_slider.value`, `self.result_view.set_image`, `self.save_button.setEnabled`, `self.task.currentData`.

- **`show_preview.<local>.PreviewWindow.save_image(self)`** ([código](../tools/neural_reconstruction_gain_preview.py#L302))
  Colabora mediante: `Image.fromarray`, `Path`, `QFileDialog.getSaveFileName`, `QMessageBox.warning`, `resolve`, `save`, `self.status.setText`, `str`, `with_suffix`.

- **`show_preview.<local>.PreviewWindow.closeEvent(self, event: QCloseEvent)`** ([código](../tools/neural_reconstruction_gain_preview.py#L319))
  Colabora mediante: `closeEvent`, `event.ignore`, `self.status.setText`, `self.worker.isRunning`, `super`.

- **`main() -> int`** ([código](../tools/neural_reconstruction_gain_preview.py#L334))
  Devuelve `int`. Colabora mediante: `Path`, `argparse.ArgumentParser`, `args.root.resolve`, `export_split_model`, `parser.add_argument`, `parser.error`, `parser.parse_args`, `print`, `resolve`, `show_preview`.

<a id="archivo-tools-reconstruction-candidate-guard-py"></a>

## `tools/reconstruction_candidate_guard.py`

[Archivo](../tools/reconstruction_candidate_guard.py) · import: `tools.reconstruction_candidate_guard`.

Compatibility import for the Phase-0 research probes.

Datos/constantes del módulo: `__all__`.

Dependencias internas: `kernelft.application.reconstruction_plan_guard`.

Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.

<a id="archivo-tools-reconstruction-phase0-eval-cases-py"></a>

## `tools/reconstruction_phase0_eval_cases.py`

[Archivo](../tools/reconstruction_phase0_eval_cases.py) · import: `tools.reconstruction_phase0_eval_cases`.

Frozen authored Phase-0 language stress set, created before the 8B run. These are synthetic human-authored instructions, not an independent user study. No case is a training example in system4.txt. Keep labels fixed when evaluating later planners; use a separate development set for prompt changes.

Datos/constantes del módulo: `GROUPS`.

- **`_case(text: str, actions: str='', scope: str='whole', scale: int=1, status: str='ready') -> dict`** ([código](../tools/reconstruction_phase0_eval_cases.py#L11))
  Devuelve `dict`. Colabora mediante: `actions.split`.

- **`corpus() -> list[dict]`** ([código](../tools/reconstruction_phase0_eval_cases.py#L143))
  Devuelve `list[dict]`. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `GROUPS.items`, `casefold`, `enumerate`, `len`, `rows.append`.

<a id="archivo-tools-reconstruction-phase0-execute-py"></a>

## `tools/reconstruction_phase0_execute.py`

[Archivo](../tools/reconstruction_phase0_execute.py) · import: `tools.reconstruction_phase0_execute`.

Offline executor for a reviewed Phase-0 plan; not used by the application.

- **`execute_plan(runtime, image_bgr: np.ndarray, plan: Plan, *, selection: np.ndarray | None=None, cancel: Event | None=None) -> tuple[np.ndarray, list[dict]]`** ([código](../tools/reconstruction_phase0_execute.py#L12))
  Run ordered passes with one warm runtime and no mutation of the input. A regional selection applies to restoration steps only. Pixel dimensions change only at the explicit bicubic step, followed by the model's learned super-resolution refinement. All intermediate results stay local until the complete plan succeeds. Puede lanzar explícitamente: `RuntimeError`, `ValueError`. Devuelve `tuple[np.ndarray, list[dict]]`. Colabora mediante: `RuntimeError`, `ValueError`, `before.copy`, `cancel.is_set`, `cv2.resize`, `enumerate`, `float`, `image_bgr.copy`, `records.append`, `runtime.restore`, `selection.any`.

<a id="archivo-tools-reconstruction-phase0-planner-py"></a>

## `tools/reconstruction_phase0_planner.py`

[Archivo](../tools/reconstruction_phase0_planner.py) · import: `tools.reconstruction_phase0_planner`.

Research-only, conservative ES/EN planner for InstructIR's existing weights. This is an inspectable grammar, not a general text encoder. It never silently turns an unknown clause into an image operation. It is not imported by KernelFT.

Datos/constantes del módulo: `MODEL_PROMPTS`, `_VERB_REMOVE`, `_OBJECT`, `_DIRECT`, `_LIGHT`, `_RESOLUTION`, `_SCALE`, `_UNCLEAR_SIZE`, `_SCOPE`, `_UNSUPPORTED`, `_EXTERNAL`, `_NEGATION`, `_FILLERS`, `_JOIN`.

#### Clase `Step`

Base(s): `object`. [Código](../tools/reconstruction_phase0_planner.py#L14).

Campos/contrato: `task: str`, `model_prompt: str`.

#### Clase `Plan`

Base(s): `object`. [Código](../tools/reconstruction_phase0_planner.py#L20).

Campos/contrato: `status: str`, `reason: str`, `steps: tuple[Step, ...]`, `scope: str`, `output_scale: int`, `scale_proposed: bool`.

- **`_normalize(prompt: str) -> str`** ([código](../tools/reconstruction_phase0_planner.py#L82))
  Devuelve `str`. Colabora mediante: `casefold`, `join`, `re.sub`, `replace`, `strip`, `unicodedata.combining`, `unicodedata.normalize`.

- **`_parse_clause(clause: str, carry_verb: str | None) -> tuple[str | None, str | None]`** ([código](../tools/reconstruction_phase0_planner.py#L88))
  Full-clause task match, with verb carry for 'remove noise and blur'. Devuelve `tuple[str | None, str | None]`. Colabora mediante: `_DIRECT.items`, `_FILLERS.sub`, `_OBJECT.items`, `clause.strip`, `hit.end`, `hit.group`, `re.fullmatch`, `re.match`, `re.sub`, `rest.strip`.

- **`plan_instruction(prompt: str, *, has_selection: bool=False) -> Plan`** ([código](../tools/reconstruction_phase0_planner.py#L116))
  Devuelve `Plan`. Colabora mediante: `Plan`, `Step`, `_EXTERNAL.search`, `_JOIN.split`, `_NEGATION.search`, `_RESOLUTION.search`, `_RESOLUTION.sub`, `_SCALE.finditer`, `_SCALE.sub`, `_SCOPE.findall`, `_SCOPE.sub`, `_UNCLEAR_SIZE.search`, `_UNSUPPORTED.search`, `_normalize`, `_parse_clause`, `actions.append`, `any`, `bool`, `clause.strip`, `int`, `isinstance`, `join`, `len`, `match.group`, `prompt.strip`, `re.search`, `re.sub`, `set`, `strip`, `tuple`, `unicodedata.category`.

<a id="archivo-tools-reconstruction-qwen-qt-smoke-py"></a>

## `tools/reconstruction_qwen_qt_smoke.py`

[Archivo](../tools/reconstruction_qwen_qt_smoke.py) · import: `tools.reconstruction_qwen_qt_smoke`.

Exercise both real preview paths, model switching, Stop and undo history.

Dependencias internas: `kernelft.infrastructure.image_processor`, `kernelft.ui.qt.app`, `kernelft.ui.qt.controllers`, `kernelft.ui.qt.main_window`.

- **`wait(app, predicate, seconds=120)`** ([código](../tools/reconstruction_qwen_qt_smoke.py#L18))
  Puede lanzar explícitamente: `TimeoutError`. Colabora mediante: `TimeoutError`, `app.processEvents`, `predicate`, `time.monotonic`, `time.sleep`.

- **`main() -> None`** ([código](../tools/reconstruction_qwen_qt_smoke.py#L28))
  Puede lanzar explícitamente: `AssertionError`. Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción. Colabora mediante: `AssertionError`, `MainWindow`, `OpenCVImageProcessor`, `Path`, `QtDocumentController`, `all`, `astype`, `controller.accept_loaded`, `coordinator.close`, `coordinator.planner.process.poll`, `coordinator.request`, `coordinator.select_model`, `create_application`, `document.redo`, `document.undo`, `float`, `mean`, `np.abs`, `np.clip`, `np.linspace`, `np.random.default_rng`, `np.subtract`, `np.testing.assert_array_equal`, `original_results.append`, `planner.process.poll`, `planner_process.poll`, `print`, `qwen_plans.append`, `qwen_results.append`, `rng.normal`, `second_planner_process.poll`, `wait`, `window._present_document`, `window._show_page`, `window.close`, `window.reconstruction_view._result.copy`, `window.reconstruction_view.cancel_button.click`, `window.reconstruction_view.message.text`, `window.reconstruction_view.model_selector.currentIndex`, `window.reconstruction_view.model_selector.setCurrentIndex`, `window.reconstruction_view.prompt.setPlainText`.

<a id="archivo-tools-reconstruction-qwen-smoke-py"></a>

## `tools/reconstruction_qwen_smoke.py`

[Archivo](../tools/reconstruction_qwen_smoke.py) · import: `tools.reconstruction_qwen_smoke`.

Local end-to-end smoke for the optional warm 8B planner and InstructIR.

Dependencias internas: `kernelft.application.reconstruction_pipeline`, `kernelft.infrastructure.instructir`, `kernelft.infrastructure.reconstruction_planner`.

- **`main() -> None`** ([código](../tools/reconstruction_qwen_smoke.py#L11))
  Colabora mediante: `InstructIRFiles.bundled`, `InstructIRRuntime`, `PlannerFiles.bundled`, `QwenPlanner`, `execute_plan`, `float`, `mean`, `np.abs`, `np.full`, `output.astype`, `planner.close`, `planner.plan`, `print`, `round`.

<a id="archivo-tools-scharr-candidate-py"></a>

## `tools/scharr_candidate.py`

[Archivo](../tools/scharr_candidate.py) · import: `tools.scharr_candidate`.

Rejected Scharr8 integration candidate, retained only for experiments.

Dependencias internas: `kernelft.domain.filters`, `kernelft.infrastructure.image_processor`.

#### Clase `CandidateScharrProcessor`

Base(s): `OpenCVImageProcessor`. [Código](../tools/scharr_candidate.py#L8).

- **`CandidateScharrProcessor.apply_filter(self, image, name, parameters=None)`** ([código](../tools/scharr_candidate.py#L9))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `apply_filter`, `cv2.Scharr`, `cv2.magnitude`, `float`, `int`, `normalize_filter_parameters`, `self._bgr`, `self._gray`, `self._threshold_gradient`, `super`.

<a id="archivo-tools-scharr-reference-py"></a>

## `tools/scharr_reference.py`

[Archivo](../tools/scharr_reference.py) · import: `tools.scharr_reference`.

Frozen pre-optimization Scharr for independent tests/benchmarks, not app code.

Dependencias internas: `kernelft.domain.filters`, `kernelft.infrastructure.image_processor`.

#### Clase `LegacyScharrProcessor`

Base(s): `OpenCVImageProcessor`. [Código](../tools/scharr_reference.py#L8).

- **`LegacyScharrProcessor.apply_filter(self, image, name, parameters=None)`** ([código](../tools/scharr_reference.py#L9))
  Devuelve un resultado calculado o una decisión de salida. Colabora mediante: `apply_filter`, `copy`, `cv2.Scharr`, `cv2.convertScaleAbs`, `cv2.cvtColor`, `cv2.magnitude`, `cv2.threshold`, `float`, `int`, `normalize_filter_parameters`, `self._bgr`, `self._gray`, `super`.

<a id="archivo-tools-stage-reconstruction-planner-py"></a>

## `tools/stage_reconstruction_planner.py`

[Archivo](../tools/stage_reconstruction_planner.py) · import: `tools.stage_reconstruction_planner`.

Stage verified local Qwen3-8B and llama.cpp assets for development/builds.

Datos/constantes del módulo: `RUNTIME_ZIP_SHA256`, `ROOT`, `DESTINATION`.

Dependencias internas: `kernelft.infrastructure.reconstruction_planner`.

- **`_hash(path: Path) -> str`** ([código](../tools/stage_reconstruction_planner.py#L20))
  Devuelve `str`. Colabora mediante: `digest.hexdigest`, `digest.update`, `hashlib.sha256`, `iter`, `path.open`.

- **`stage(model: Path, runtime_zip: Path, *, link_model: bool=False) -> Path`** ([código](../tools/stage_reconstruction_planner.py#L28))
  Puede lanzar explícitamente: `ValueError`. Devuelve `Path`. Colabora mediante: `DESTINATION.mkdir`, `Path`, `ValueError`, `_hash`, `archive.infolist`, `archive.read`, `encode`, `hashlib.sha256`, `hexdigest`, `is_file`, `json.dumps`, `model.resolve`, `model.stat`, `name.endswith`, `os.link`, `runtime_zip.resolve`, `shutil.copyfile`, `target_model.exists`, `write_bytes`, `zipfile.ZipFile`.
