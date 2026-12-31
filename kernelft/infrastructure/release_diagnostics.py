"""Opt-in installed-runtime smoke diagnostic using synthetic data only."""
from pathlib import Path
import json
import os
import tempfile


def self_test(output_name: str) -> int:
    output = Path(output_name).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    result = {'ok': False}
    try:
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
        import numpy as np
        from datetime import datetime
        from kernelft import __version__
        from kernelft.domain.filters import FILTER_SPECS
        from kernelft.domain.models import SaveGalleryRequest, ImageFormat, GalleryQuery
        from kernelft.domain.neural_edge import NeuralEdgeParameters
        from kernelft.infrastructure.image_processor import OpenCVImageProcessor
        from kernelft.infrastructure.paths import AppPaths
        from kernelft.ui.qt.app import create_application, create_main_window, _build_runtime_services
        with tempfile.TemporaryDirectory(prefix='kernelft-smoke-', dir=output.parent, ignore_cleanup_errors=True) as directory:
            root = Path(directory)
            paths = AppPaths(root, root/'gallery', root/'database', root/'config', root/'cache', root/'models')
            for path in (paths.gallery_dir, paths.database_dir, paths.config_dir, paths.cache_dir, paths.models_dir):
                path.mkdir()
            app = create_application(['KernelFT diagnostics'])
            gallery, theme, settings, manager, runtime = _build_runtime_services(paths, legacy_dir=root/'legacy')
            image = np.random.default_rng(11).integers(0, 256, (64, 96, 3), dtype=np.uint8)
            processor = OpenCVImageProcessor()
            for spec in FILTER_SPECS:
                filtered = processor.apply_filter(image, spec.name)
                if filtered.shape != image.shape:
                    raise RuntimeError(f'Unexpected output dimensions: {spec.name}')
            gallery.save(image, SaveGalleryRequest('Diagnostic image', ImageFormat.PNG, datetime.now().astimezone()))
            if gallery.page(GalleryQuery()).total_items != 1:
                raise RuntimeError('Gallery persistence failed')
            ready, message = runtime.prepare(settings.current.ai.model_sha256, threads=1, tile_size=512)
            if not ready:
                raise RuntimeError(message)
            neural = runtime.process(image, NeuralEdgeParameters.refined())
            if neural.shape != image.shape:
                raise RuntimeError('Unexpected Neural Edge dimensions')
            from kernelft.infrastructure.instructir import InstructIRFiles, InstructIRRuntime
            from kernelft.infrastructure.reconstruction_planner import PlannerFiles, QwenPlanner
            from kernelft.application.reconstruction_pipeline import execute_plan
            reconstruction = InstructIRRuntime(InstructIRFiles.bundled(), threads=2)
            small = image[:32, :32].copy()
            restored, _timing = reconstruction.restore(small, 'Remove noise from this photo.')
            if restored.shape != small.shape or np.array_equal(restored, small):
                raise RuntimeError('Packaged InstructIR preview failed')
            from kernelft.infrastructure import reconstruction_planner
            planner_staged = (reconstruction_planner.BUNDLED_DIR / 'llama-server.exe').is_file()
            if not planner_staged and os.environ.get('KERNELFT_REQUIRE_PLANNER') == '1':
                raise RuntimeError('The release requires the staged Qwen3-8B planner')
            result['planner'] = 'checked' if planner_staged else 'not staged (optional component)'
            planner = QwenPlanner(PlannerFiles.bundled(), threads=2) if planner_staged else None
            try:
                if planner is not None:
                    plan, _seconds = planner.plan('Remove noise and increase the lighting.')
                    planned, steps = execute_plan(reconstruction, small, plan)
                    if planned.shape != small.shape or not steps:
                        raise RuntimeError('Packaged Qwen reconstruction failed')
                    x2_plan, _seconds = planner.plan('Remove noise and upscale this picture by 2x.')
                    enlarged, _steps = execute_plan(reconstruction, small, x2_plan)
                    if enlarged.shape != (64, 64, 3):
                        raise RuntimeError('Packaged 2x export dimensions failed')
            finally:
                if planner is not None:
                    planner.close()
            window = create_main_window(processor=processor, gallery_service=gallery,
                theme_manager=theme, settings_service=settings,
                neural_edge_runtime=runtime, neural_edge_model_manager=manager)
            window.show()
            for page in ('editor', 'gallery', 'docs', 'settings', 'neural_edge', 'reconstruction'):
                window._show_page(page)
                app.processEvents()
            from kernelft.ui.qt.views.updates_dialog import UpdatesDialog
            dialog = UpdatesDialog(window)
            if set(dialog.version_buttons) != {'1.1.0', '1.2.0', '1.3.0', '1.4.0', '1.5.0', '1.6.0', '1.7.0'}:
                raise RuntimeError('Versioned changelog is incomplete')
            if __version__ not in dialog.notes.toPlainText():
                raise RuntimeError('Current release notes are not selected')
            if not dialog.check_updates.isEnabled():
                raise RuntimeError('GitHub Releases handoff is unavailable')
            dialog.close()
            window.close()
            app.processEvents()
            # Dispose pooled SQLite handles before removing the diagnostic directory.
            gallery.repository.engine.dispose()
            result.update(ok=True, version=__version__, filters=len(FILTER_SPECS),
                          model_sha256=manager.managed_default_sha256(),
                          pages=6, neural_shape=list(neural.shape), gallery=True,
                          reconstruction_shape=list(restored.shape),
                          qwen_actions=plan['actions'] if planner_staged else None,
                          x2_shape=list(enlarged.shape) if planner_staged else None)
    except Exception:
        import traceback
        result['error'] = traceback.format_exc()
    output.write_text(json.dumps(result, indent=2), encoding='utf-8')
    return 0 if result['ok'] else 1
