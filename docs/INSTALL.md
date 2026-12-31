# Installing KernelFT 1.7.0 (Windows x64)

> End-user installation, data locations and model notes. The project overview is in the [README](../README.md).

Windows 10 (1809 or later) and Windows 11 x64. Python, Qt,
OpenCV and ONNX do not need to be installed separately. Native ARM64 and 32-bit
Windows builds are not included.

KernelFT 1.7.0 replaces the Neural Edge model with PiDi-Edge Small: cleaner lines, faster and
25 times smaller. The installer lets you choose whether to install the local AI models. All
processing stays on the computer.

Detailed Spanish documentation: [architecture and module relationships](ARQUITECTURA-1.5.md),
[every published class and function](REFERENCIA-FUNCIONES-1.5.md),
[release notes](RELEASE-1.5.md), and [build/publication guide](../packaging/README-release.md).

## Download and installation

1. Open the latest KernelFT GitHub Release.
2. Download `KernelFT-1.7.0-windows-x64-setup.exe` and **every matching numbered `.bin` file** from Assets into the same folder. Keep their original names and check `SHA256SUMS-1.7.0.txt`.
3. Run Setup, choose the program folder and the installation type, and optionally add a desktop shortcut.

### What to install

| Type | Includes | Approx. size |
|---|---|---|
| **Recommended** (default) | Editor + Neural Edge (PiDi-Edge Small) + Neural Reconstruction | ~0.8 GB |
| **Full** | Recommended + Qwen3-8B planner | ~5.8 GB |
| **Editor only** | No AI models | ~0.6 GB |
| **Custom** | Tick each model separately | — |

Only the Full type (or Custom with the planner) needs every `.bin` part; the other types read the
parts that contain the editor and the small models, which come first. Without a model, its workspace
still opens and explains how to add it: run Setup again and tick it. ONNX Runtime is always installed,
so you can also load a Neural Edge model from Settings > AI & Models.

The installed editor does not require online activation.

## Data and upgrades

- Program: `%LOCALAPPDATA%\Programs\KernelFT` by default, or the selected folder.
- Gallery: `%LOCALAPPDATA%\KernelFT\gallery`.
- Database: `%LOCALAPPDATA%\KernelFT\database`.
- Settings: `%LOCALAPPDATA%\KernelFT\config`.
- Managed models: `%LOCALAPPDATA%\KernelFT\models\neural-edge`.
- Cache and local logs: `%LOCALAPPDATA%\KernelFT\Cache`.

The uninstaller removes the program and its shortcuts and then asks whether to delete your
Gallery, settings and models in `%LOCALAPPDATA%\KernelFT`; the default answer is No, and a
silent uninstall always keeps them. Re-running Setup with fewer models removes the model files
you unticked from the program folder. KernelFT does not upload images, settings or diagnostics.

## Updates and changelog

Open **CHANGELOG**, below Neural Edge, to browse the bundled 1.1.0 through
1.7.0 notes. **CHECK FOR UPDATES** opens the latest GitHub Release in the
default browser. GitHub handles sign-in; KernelFT does not read or store account
credentials. Close KernelFT and run the newer installer. Setup reuses the previous
program folder and preserves AppData.

## Neural Edge

Neural Edge runs on CPU and provides Structural, Balanced and Texture
interpretations from one cached probability map. The package contains only the
ONNX model and its contract, without datasets, training checkpoints, evaluation
images or personal files. It remains experimental and the contract states
`private-noncommercial-research` use.

## Neural Reconstruction

Select InstructIR-7D for one text-conditioned visual pass, or the optional Qwen3-8B
planner for reviewed, ordered restoration steps. Run Preview, inspect Original/Preview/
Difference, and Apply only when satisfied. Apply is undoable. Stop cancels pending work
and releases the selected models. Model assets are verified locally; no model downloads occur.

Both neural workspaces remain experimental. InstructIR accepts BGR images of at least
16×16 and up to 2,073,600 pixels. The actual text token limit is configurable to
100/200/300/400 (default 200). Explicit 2× results use genuinely larger dimensions within
the model limit and support Preview/Export only. Regional Reconstruction, object/scene
generation, training and NPU inference are unavailable. Free-text plans may abstain or
misinterpret an unfamiliar request; no general language accuracy or image-quality superiority
is claimed. Qwen needs approximately 5.03 GB of model storage and substantial CPU/RAM.

The full installer includes Qwen in numbered data files because release assets have size
limits. A source checkout without staged Qwen binaries still supports the original InstructIR
option. Neural exports protect source images and the managed gallery. Legacy gallery import
preserves originals and retries temporary failures.

Third-party notices are bundled in `_internal/THIRD_PARTY`. The installer is not
Authenticode-signed, so Windows may show an unknown publisher warning; verify the
private source and the attached SHA-256 file.

## Maintainer build

The repository contains release source, approved product tests, required assets and packaging files.
Private laboratories, test outputs and personal data are excluded. Install `packaging/requirements-windows.txt`
in a clean x64 Python environment, build `packaging/kernel.spec`, compile
`packaging/installer.iss` with Inno Setup 6.7.3, run the packaged self-test, and
publish only after the installer and preservation contract pass validation.
