"""Windowed release entry point with a bounded local startup error log."""
import sys


def launch():
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        from kernelft.infrastructure.release_diagnostics import self_test
        return self_test(sys.argv[2])
    try:
        from kernelft.ui.qt.app import main
        return main()
    except Exception:
        import logging
        from logging.handlers import RotatingFileHandler
        from kernelft.infrastructure.paths import AppPaths
        root = AppPaths.create().cache_dir / 'logs'
        root.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger('kernelft.startup')
        logger.addHandler(RotatingFileHandler(root / 'startup.log', maxBytes=1_000_000, backupCount=2, encoding='utf-8'))
        logger.exception('KernelFT could not start')
        import ctypes
        ctypes.windll.user32.MessageBoxW(0,
            'KernelFT could not start. A local diagnostic was written to AppData/Local/KernelFT/Cache/logs. No report was uploaded.',
            'KernelFT', 0x10)
        return 1


if __name__ == '__main__':
    raise SystemExit(launch())
