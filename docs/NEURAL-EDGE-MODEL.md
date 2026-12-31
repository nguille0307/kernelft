# Neural Edge — model card

`pidi-edge-small-biped` · version `1.0.0` · ONNX FP32 · bundled since KernelFT 1.7
SHA-256 `169fc3a1e0fbd2ac4dd8bda5867b16874e422e6a0ea81c03bdbff284601f9055`

A 189 K-parameter network that predicts a per-pixel **edge probability** for colour images.
KernelFT turns that probability into a deterministic rendering: selected pixels keep their
exact source RGB and every other pixel becomes black. The network never generates or alters
colour.

It is the **Small** model, BIPED recipe, first seed, from
[PiDi-Edge](https://github.com/nguille0307/pidi-edge)
([paper](https://doi.org/10.5281/zenodo.25703664)). KernelFT 1.7 replaced its own ResU-Net
(Union 512) with it.

## Architecture

| | |
|---|---|
| Type | PiDiNet-Small: pixel-difference convolutions, 4 stages (30 / 60 / 120 / 120 channels), one side output per stage, fused |
| In the ONNX file | Pixel differences are folded into plain convolutions; same output, no custom operators |
| Parameters | 189,043 (0.8 MB) |
| Input | `N×3×H×W` NCHW: R, G, B in [0, 1] (`pidi-edge-rgb-v1`). No Sobel, Scharr or Laplacian guides |
| Output | `N×1×H×W` edge probability; H and W any multiple of 8 |

The architecture is PiDiNet's (Su et al., ICCV 2021). What PiDi-Edge changes is the training.

## Training

| | |
|---|---|
| Data | BIPEDv2, 160 human-annotated training photos |
| Crops / batch | 320 × 320 / 8 |
| Steps | 40,000, trained from scratch |
| Loss | RCF weighted BCE on the side and fused maps + 0.3 Tanimoto |
| Optimiser | AdamW, LR 0.002 with warm-up and cosine decay, weight decay 1e-4 |

## Integration in KernelFT

- Export: `tools/export_pidi_edge_model.py`, ONNX opset 18, FP32, dynamic H/W. It checks the
  checkpoint against the published SHA-256; largest difference from PyTorch 1.7e-5.
- Inference: 512 px tiles, 128 px overlap, Hann blending, reflect padding to stride 8.
- Post-processing (thin-v2): colour-vector orientation → non-maximum suppression →
  hysteresis (weak ratio 0.5) → width 1/3/5 px. There is no classical support gate.
- Interpretations are calibrated **for this model** and stored in its contract. Balanced is
  the validation F1 maximum; Structural and Texture are the highest and lowest thresholds
  (steps of 0.05) whose F1 stays within 1.5 points of it:

  | Preset | Threshold / weak ratio | Intent |
  |---|---|---|
  | Structural | 0.70 / 0.50 | main contours |
  | Balanced (default) | 0.60 / 0.50 | best validation F1 |
  | Texture | 0.40 / 0.50 | weaker edges; usually the better choice for small photos |

## Evaluation: Union 512 vs PiDi-Edge Small

Both models run through KernelFT's shipped code (their own input contract, KernelFT tiling,
thin-v2, each model's own presets) on the same images. Metric: mean per-image boundary F1 at
2 px tolerance, a project metric that is **not** comparable with the official ODS/OIS.
Differences are F1 points with paired-bootstrap 95% intervals.

**BIPED validation, 40 photos (1280 × 720)**

| Interpretation | BIPEDv2 labels | Δ [95% CI] | Original BIPED labels | Δ [95% CI] |
|---|---|---|---|---|
| Structural | 0.695 → 0.794 | +9.9 [+8.4, +12.0] | 0.694 → 0.774 | +8.0 [+6.3, +10.2] |
| Balanced | 0.718 → 0.802 | +8.4 [+6.9, +10.4] | 0.706 → 0.772 | +6.6 [+5.1, +8.6] |
| Texture | 0.717 → 0.787 | +7.0 [+5.6, +8.7] | 0.693 → 0.748 | +5.4 [+4.1, +7.1] |

PiDi-Edge was trained on BIPEDv2 labels and Union 512 on the original ones, so both are shown;
it wins with either, on 38–40 of the 40 photos.

**UDED, 29 photos from other datasets**

| Interpretation | F1 | Δ [95% CI] | Precision | Recall |
|---|---|---|---|---|
| Structural | 0.704 → 0.731 | +2.7 [−3.9, +9.1] | 0.632 → 0.929 | 0.900 → 0.612 |
| Balanced | 0.702 → 0.771 | +6.8 [+0.9, +12.8] | 0.614 → 0.915 | 0.916 → 0.674 |
| Texture | 0.694 → 0.816 | +12.2 [+7.2, +17.2] | 0.588 → 0.874 | 0.936 → 0.772 |

Here the new model draws far fewer false edges but also misses more real ones, and Structural
is not a clear win.

**Cost**, 1280 × 720 on a 6-core laptop CPU: 9.0 s → 1.2 s; peak process memory 660 → 376 MB;
model file 20.4 → 0.8 MB.

### Why Small

| PiDi-Edge size (BIPED recipe) | Best F1, BIPEDv2 validation | Best F1, UDED |
|---|---|---|
| Nano, 88 K | 0.785 | 0.823 |
| **Small, 189 K** | **0.802** | **0.822** |
| Base, 721 K | 0.828 | 0.816 |

Base takes about twice as long as Small and its gain on BIPED does not carry over to UDED.

## Limitations

- Licence scope is `private-noncommercial-research` because of the training data (BIPED).
  It is not cleared for commercial use.
- The thresholds were chosen on the same 40 validation photos reported above, for both
  models. 25 of the 29 UDED images guided PiDi-Edge's development, so UDED is not a clean
  test. The BIPED test set was not used for this comparison.
- It draws less fur, hair and fabric than Union 512. If you want that texture, raise the
  sensitivity.
- Not validated for any clinical, medical or safety-critical use. CPU only.

## Previous models

Both stay installed for users who upgrade, so history entries that reference them replay
exactly with their own preprocessing:

- `kernelft-neural-edge-union-512` 2.0.0 (KernelFT 1.6, SHA-256 `d2e5ec50…`): ResU-Net,
  5,078,276 parameters, RGB plus three classical guides
  (`neural-edge-specialists-guidance-v2`), presets 0.90 / 0.85 / 0.70.
  [Diagram](neural-edge-resunet-small-v1-architecture.png).
- `kernelft-neural-edge-small` 1.0.2 (KernelFT 1.4–1.5, SHA-256 `cd1bad73…`): same
  architecture on 256 px crops (`neural-edge-rgb-guidance-v1`).

## Reproducing

```bash
python -m pytest tests/test_neural_edge.py tests/test_neural_edge_bundled.py
python tools/export_pidi_edge_model.py --pidi-edge <pidi-edge checkout with the v1.0 weights>
```

PyTorch is needed only for the export, never by the app.
