from pathlib import Path
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

root = Path(SPECPATH).parent
# Dependency discovery must not pick DLLs from unrelated developer tools.
windows = Path(os.environ.get('SystemRoot', r'C:\Windows'))
os.environ['PATH'] = os.pathsep.join(map(str, [
    Path(sys.executable).parent, Path(sys.base_prefix), windows / 'System32', windows,
]))
datas = collect_data_files('kernelft', includes=[
    'release.json', 'CHANGELOG.md', 'ui/assets/*', 'ui/assets/docs/*',
    'ui/qt/styles/*.qss', 'bundled_model/*', 'bundled_instructir/*',
    'bundled_planner/*',
])
datas += [(str(root / 'packaging' / 'THIRD_PARTY'), 'THIRD_PARTY')]
a = Analysis(
    [str(root / 'packaging' / 'launcher.py')], pathex=[str(root)],
    binaries=collect_dynamic_libs('onnxruntime'), datas=datas,
    hiddenimports=['sqlalchemy.dialects.sqlite', 'onnx', 'onnxruntime'],
    excludes=['torch', 'torchvision', 'tensorflow', 'pytest', 'matplotlib', 'PIL',
              'numpy._core._multiarray_tests', 'numpy.testing', 'onnx.backend.test',
              'scipy', 'IPython', 'tkinter', 'PySide6.QtQml', 'PySide6.QtQuick',
              'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets'],
    noarchive=False, optimize=1,
)
pyz = PYZ(a.pure)
# Windows API/ICU/UCRT binaries belong to the target OS, never to the build PC.
# MSVC app-local runtimes supplied by Python/Qt remain bundled.
a.binaries = [item for item in a.binaries
              if not Path(item[1]).resolve().is_relative_to(windows.resolve())]
for destination, source, kind in a.binaries:
    resolved = Path(source).resolve()
    if not any(resolved.is_relative_to(path.resolve()) for path in (root, Path(sys.prefix), Path(sys.base_prefix))):
        raise RuntimeError(f'Unexpected external dependency: {destination}')
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='KernelFT',
          debug=False, strip=False, upx=False, console=False,
          icon=str(root / 'kernelft/ui/assets/kft_icon.ico'),
          version=str(root / 'packaging/windows-version.txt'))
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='KernelFT')
