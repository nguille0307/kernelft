# kernelft

uh, this is kernelft, a desktop app that i've been working on for a few months. it's an
image processing app + CNN. it's a fun and experimental app, not meant for serious work or
whatever.

if you are curious about the neural-edge section, i'd recommend you check back in a few
days (or not): i'll upload another repo with a standalone desktop app about this
architecture in particular.

## app & decisions

everything runs on your machine. no account, nothing gets uploaded, and the AI parts run
on the CPU, so you don't need a GPU. all the screenshots below use a synthetic image and a
throwaway gallery, nothing personal.

### the editor

![editor](docs/screenshots/editor.png)

16 classic filters (blur, sharpen, sobel, scharr, laplacian, bilateral, morphology, gabor...), RGB/tone controls,
a convolution kernel you can edit cell by cell (3×3, 5×5, 7×7), and zones: apply a filter
only inside a grid cell, a painted mask or a rectangle. pixels outside the zone stay
exactly the same.

**why it's built like this:**

- **edits are operations, not pixels.** every change is saved as a small step in a
  history log, and the image gets rebuilt from it, with a checkpoint every 10 steps in a
  cache capped at 256 MB. undo/redo is cheap and the memory has a hard limit, instead of
  keeping a full copy of the image for every step.
- **the UI thread never touches images.** loading, previews, export and inference run in
  background workers that can be cancelled. if you move a slider again, the old preview
  gets cancelled instead of waiting in line.
- **parameters are validated in one place.** each filter declares its rules (ranges,
  odd-only sizes, canny low < high), and the sliders, saved settings and tests all go
  through the same check.

### neural edge

![neural edge](docs/screenshots/neural-edge.png)

classic edge filters turn a photo into a mess of texture. neural edge is my own ResU-Net
(5.08M parameters) that gets the image plus sobel/scharr/laplacian guides and decides
which gradients are real edges. one inference gives you 3 interpretations (structural,
balanced, texture) without running the network again.

you can also see its weak spot in the screenshot: on noisy grass it still draws some
texture. that's a real limitation, i'm not hiding it.

**is it a fine-tuning? yes.** fine-tuning means you keep training a model that already
learned something, instead of starting from random weights. that's what happened here:

1. **v1 was trained from scratch** (random weights, LR 2e-4) on the edge task.
2. **union 512 starts from the v1 weights** and keeps training on the same task, with
   512×512 crops, a 4× lower learning rate (5e-5, AdamW) and only 10 epochs (1,510
   updates). all the layers stay trainable, so it's a *full* fine-tuning, not a frozen
   backbone with a new head.

i tested the guides one by one (sobel only, scharr only, all three, RGB only) at 512 px,
and they all ended up within 0.6 F1 points of each other. the real gain came from the
**resolution**, not from the guide. the scharr-only model also read asphalt as edges, so
the app ships the combined one. inside the app's own pipeline, on the same images, union
512 beats v1 by **+2.7 to +5.8 F1 points**, with 95% confidence intervals above zero on
validation (40 images) and test (50 images). all the numbers, and what they do and don't
prove, are in the [model card](docs/NEURAL-EDGE-MODEL.md).

the app also checks every model before running it: each one ships with a `contract.json`
(input/output names, preprocessing, SHA-256). if the file is corrupted or swapped, it fails
loudly instead of showing you garbage.

### gallery

![gallery](docs/screenshots/gallery.png)

a small SQLite catalogue: search, date filters, pages, trash/restore, format conversion
and batch actions. from any image you can jump to the editor, neural edge or
reconstruction.

**neural reconstruction** *(experimental)* restores images from a text request using
InstructIR. requests it can't really do (like "add a dog") get rejected before running,
instead of giving you a confident wrong image. there's an optional local planner
(Qwen3-8B) to split requests like "remove the noise and brighten it", but it's about 5 GB,
so it's not part of the normal install.

### docs

![docs](docs/screenshots/docs.png)

the guide is built into the app. it used to be one huge page that took 564 ms to open
and was tiring to read. now every topic is its own page (or its own window if you want it
next to your work), and only the page you open gets built: **14 ms**.

### things that went wrong along the way

- **scharr alone wasn't enough.** i expected the scharr-guided model to win. at 512 px it
  tied with the others and read fine texture like asphalt as edges. so i stopped chasing
  the "best filter" and went with the combined model.
- **per-image normalization.** the first guides were normalized with each image's own
  statistics, so the same edge could look different depending on the rest of the photo.
  v2 uses a fixed scale, the same for every image.
- **a new image loader that broke things.** i tried switching every image load to a
  method that handles non-ASCII paths (like folders with accents). a differential A/B over
  32,100 outputs showed it couldn't recover truncated JPEGs the old way did, so now it
  only uses that method when the path really needs it.
- **work on the UI thread.** reading the model's contract happened on the main thread and
  could freeze the window. now the runtime caches it.
- **a 5 GB installer for everyone.** the planner made the setup huge even for people who
  only wanted the editor. now the installer asks: editor only, recommended (editor +
  neural edge + reconstruction) or full.
- **lost accents.** a script saved the installer's spanish texts with the wrong encoding
  ("GalerÃ­a" instead of "Galería"). caught it before release.

### requirements

| | |
|---|---|
| OS | Windows 10 (1809 or later) or Windows 11, x64 |
| GPU | not needed, everything runs on the CPU |
| Disk | ~0.6 GB editor only · ~0.8 GB recommended · ~5.8 GB with the planner |
| RAM | the planner (optional) needs a lot of it; the rest is light |
| From source | Python 3.11+ |

neural edge takes around 13 s on a 1280×720 photo, depending on your CPU.

## run it

installer users: see [docs/INSTALL.md](docs/INSTALL.md). the installer lets you choose
whether to install the AI models, and upgrading or uninstalling keeps your gallery and
settings unless you say otherwise.

from source:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev,ai]"
kernelft                       # or: python app.py
```

tests (they run without opening a window):

```bash
set QT_QPA_PLATFORM=offscreen
python -m pytest -q
```

## how it's organized

```text
kernelft/
  domain/          pure rules: operations, filter specs, kernels, selections, neural params
  application/     use cases: document history, gallery, export, reconstruction pipeline
  infrastructure/  OpenCV, SQLite, ONNX Runtime, settings, caches, diagnostics
  ui/qt/           main window, presenters, views, widgets, background workers
tests/             unit + headless Qt tests
packaging/         PyInstaller spec, Inno Setup installer, release staging and audit
docs/              architecture, model card, install guide
```

`domain` and `application` never import Qt, so the core logic gets tested without a window.
more detail (in spanish): [architecture](docs/ARQUITECTURA-1.5.md) and
[function reference](docs/REFERENCIA-FUNCIONES-1.5.md).

## quality

- **557 tests**: history and undo/redo, gallery, model contracts, and the Qt pages driven
  without a screen.
- **security review for 1.6**: input fuzzing (300,012 cases, 0 failures), the loader A/B
  mentioned above, and limits on image size and file paths.
- **release check**: before anything is published, a script scans the files for local
  paths and anything that looks like a credential.

## limitations

- Windows x64 only, and the installer isn't code-signed yet.
- neural edge is for non-commercial research (because of the training data licences), and
  it still draws texture on busy scenes.
- neural reconstruction is experimental: it can misread free-text requests, and i'm not
  claiming it beats anything.

---

made by **Nelson Guillermo Sánchez** · Santo Domingo, Dominican Republic ·
[github.com/nguille0307](https://github.com/nguille0307)
