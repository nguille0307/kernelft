# KernelFT changelog

## 1.7.0 — Neural Edge runs on PiDi-Edge · 2026-12-30

- Neural Edge now uses **PiDi-Edge Small** instead of the Union 512 ResU-Net. On 40 human-annotated photos, through KernelFT's own pipeline, Balanced goes from F1 0.718 to 0.802 and it wins on all 40. It draws clean contours where the old model filled hair, fur and wood with texture.
- About 7 times faster (a 1280 × 720 photo: 9.0 s → 1.2 s on a 6-core laptop CPU), with less memory (660 → 376 MB) and a model file 25 times smaller (20.4 → 0.8 MB).
- Interpretations are recalibrated for the new model: Structural 0.70, Balanced 0.60, Texture 0.40. It keeps less fur, hair and fabric than before; use Texture or raise the sensitivity if you want them.
- If you used a model bundled with an earlier version you are moved to PiDi-Edge automatically. A model you installed yourself stays selected, and old models stay installed so existing history replays exactly.
- A simpler Neural Edge panel: shorter notes, and the progress bar and STOP INFERENCE appear only while something is running.
- Settings can load RGB-only models (three input channels) as well as guided ones (six).

Neural Edge remains experimental and for non-commercial research. On 29 photos from other datasets it also scored higher in Balanced and Texture, but it misses more faint edges than Union 512 and Structural was not a clear improvement there.

## 1.6.0 — Neural Edge Union 512, security review and a new guide · 2026-11-25

- Neural Edge now ships **Union 512**: one ResU-Net that reads RGB plus Sobel, Scharr and Laplacian guides with fixed normalization, trained and tiled at 512 px. Through KernelFT's own pipeline on human-annotated BIPED images it beats the previous model in every interpretation (validation, thin lines, 2 px F1: Structural 0.637→0.694, Balanced 0.679→0.706, Texture 0.659→0.693; the same gains hold on the test images), at the same speed.
- Interpretations are now calibrated per model: Union 512 uses Structural 0.90, Balanced 0.85 and Texture 0.70; installed models without their own table keep the previous calibration.
- Users of the previous bundled model are moved to Union 512 automatically. A model you installed yourself stays selected, and the old model stays installed so existing history replays exactly.
- The guide is rebuilt: chapters, one topic per page with Previous/Next, Open in Window to keep a topic beside your work, and control-by-control reference collapsed until needed. New topics: Neural Reconstruction and Privacy and Safety; Neural Edge and Updates rewritten. The page now opens in ~14 ms instead of ~560 ms and no longer decodes every example image at startup.
- Images and the Gallery now work from folders with accents or non-Latin characters (for example a user folder named José or a folder called Imágenes); previously these paths could not be opened.
- Images above 120 megapixels are refused when opened. A ~1 MB crafted PNG previously expanded to more than 1 GB of memory.
- A malformed Neural Edge model contract now produces a clear error instead of an unexpected exception, and the optional Qwen planner removes chat-control markers from typed requests so they cannot inject instructions.
- The installer now asks what to install: Recommended (editor + Neural Edge + Neural Reconstruction), Full (adds the Qwen3-8B planner), Editor only (no AI models) or Custom. Without a model its workspace explains how to add it. Re-running Setup with fewer models removes the unticked model files, and uninstalling asks before deleting your Gallery and settings (default: keep).
- Pillow is no longer bundled: the app never used it and the shipped version had 42 published advisories. Release preparation verifies the model checksum explicitly.
- Internal: one shared file-hashing implementation (previously copied in four modules), shared Gallery writes and image decoding; unused imports and variables removed; property-based fuzzing suite added (tests/fuzz).

Neural Edge and Neural Reconstruction remain experimental. Union 512 was validated on 40 + 50 human-annotated photos with one training seed; small or heavily compressed images still produce more texture edges than the photos it learned from.

## 1.5.0 — Neural Reconstruction · 2026-10-19

- Added an InstructIR-7D workspace with a free-text instruction field, full-frame preview, PNG export, and application to the shared editor history. Gallery images can open directly in Reconstruction.
- Included the four local inference artifacts (visual ONNX, BGE-micro-v2 ONNX, tokenizer and trained language projection) as one selectable model. All four are checked against pinned SHA-256 values; inference needs no download or external model folder.
- Added an instruction token limit in Settings (200 by default; 100, 300 and 400 available). Tokens include the encoder's special tokens, and longer prompts are rejected before inference.
- Added Stop Inference controls to Neural Edge and Reconstruction. CPU inference runs in workers, preserves the source image and rejects cancelled or stale results. A matching Reconstruction preview is reused when applied.
- Reconstruction now shows a live used/limit token count, a measurable Original/Preview difference and an amplified Difference view. Near-identical results are identified as such.
- Kept the ONNX sessions resident across prompts while preventing the CPU memory arena from retaining large image buffers. Repeating an unchanged preview reuses its result; applying again to the modified image runs a new inference.
- Added Reconstruction Undo/Redo and an Application History comparison of the input and output of the latest application. Applied results remain replayable after the model is turned off without keeping old ONNX sessions alive.
- Added an experimental local Qwen3-8B planner option. It reviews free-text instructions as ordered restoration steps, runs each step with the existing InstructIR model, and shows the accepted plan. Unsupported or unclear requests stop before visual inference. Explicit 2× output can be previewed and exported, while Apply remains limited to original-size results until the shared history supports changing dimensions. The 8B binary assets must be staged for a desktop build; no model is downloaded by the app.
- Corrected the common `enhace` typo before request validation and both inference paths, so Run Preview can execute the intended enhancement instead of remaining on Original; the interpreted instruction is shown in the preview.

- Restored legacy gallery import at startup. Temporary failures remain retryable, copied files are cleaned up when registration fails, and existing originals are preserved.
- Protected both neural PNG exports from replacing the source image or files inside the managed gallery, preserving its database metadata and checksums.
- Added comprehensive Spanish architecture documentation and a generated reference of product classes, functions, dependencies and effects.
- Synchronized the application, Python package, Windows resources and installer at 1.5.0. The installer uses numbered data files to include the optional 8B model; download the setup executable and every matching `.bin` into the same folder.

Neural Reconstruction and Neural Edge remain experimental features in this release. Free-text planning can abstain or misinterpret unseen instructions; the guard is conservative and does not prove general language understanding. Full-frame InstructIR is limited to 2,073,600 pixels, regional restoration is unavailable, and 2× results are preview/export only. Qwen needs about 5.03 GB of model storage and substantial CPU/RAM. No image-quality superiority or general Spanish-language accuracy is claimed. MIRAGE, training, NPU execution and laboratory experiments are not part of 1.5.

## 1.4.0 — Filter visibility and compact controls

- Choose which filters appear in Editor and Zones, and which presets appear in Kernel. The three lists are independent, with optional group and all-mode changes.
- Hide parameter panels separately in Editor, Zones and Kernel without resetting saved values. Gabor is omitted while its required controls are hidden.
- Filter and preset choices persist after restarting. Apply, Cancel and Restore act on a settings draft; a failed save leaves the current runtime selection intact.
- Empty filter lists show a clear state instead of an unusable selector. Custom kernel editing and existing image history remain available.

This release changes filter presentation and settings; it does not change the underlying filter algorithms. Neural Edge remains experimental.

## 1.3.0 — Three Neural Edge interpretations

- **Structural** produces fewer, cleaner and more continuous edges.
- **Balanced** preserves the exact Thin v2 result from the previous version.
- **Texture** retains more surface information and fine detail.
- All three modes reuse one cached ONNX inference; changing the interpretation does not run the network again.
- The selected preset and its parameters are recorded in the operation and exported metadata.

Neural Edge remains experimental and runs on CPU. CPU + NPU tests with the real model did not outperform CPU, so that path is not included in this release.

## 1.2.0 — Clearer editing and desktop workflows

- New Inspector mode selector separating Editor, Zones and Kernel.
- Multi-selection in Gallery and Trash, batch restore, and permanent deletion from Trash.
- PNG, JPEG and WebP export from Editor and Gallery, also available through `Alt+E`.
- Direct access to the three most recently used appearances from the main navigation.
- Local changelog without embedded tokens; private update access is authenticated by GitHub in the user's browser.
- Heavy work moved away from the UI thread, bounded caches, and ordered read/write queues.
- Fixed the 7x7 kernel editor so the matrix, scrollbar and parameter values remain visible.

## 1.1.0 — First Windows x64 release

- Editor with 16 filters, RGB/tone controls and Undo/Redo history.
- Regional editing with zones and custom 3x3, 5x5 and 7x7 kernels.
- Persistent Gallery with metadata, filtering and recoverable Trash.
- Experimental CPU Neural Edge with the validated ONNX model and Thin v2 rendering.
- Settings, themes and an illustrated guide bundled with the executable.
- Per-user installation in a selectable folder with an optional desktop shortcut.

User data is stored outside the program directory in `%LOCALAPPDATA%\\KernelFT`. Installing a newer version or uninstalling KernelFT preserves the Gallery, database, settings and managed models.
