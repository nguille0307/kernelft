# Neural Edge — model card

`kernelft-neural-edge-union-512` · version `2.0.0` · ONNX FP32 · bundled since KernelFT 1.6
SHA-256 `d2e5ec50d2d79ecfecf8efd4c83bb84791e76a0b24139d58641dfc8397efda26`

A 5.1 M-parameter Residual U-Net that predicts a per-pixel **edge probability** for colour
images. KernelFT turns that probability into a deterministic rendering: selected pixels keep
their exact source RGB and every other pixel becomes black. The network never generates or
alters colour.

![Architecture](neural-edge-resunet-small-v1-architecture.png)

## Why one model with three guides ("Union")

Classical gradient operators (Sobel, Scharr, Laplacian) respond to every intensity change,
so photographs come out as dense texture. The network receives those gradients as input and
learns *which* of them are edges. The 1.6 research cycle trained the same recipe with each
guide alone, all three together, and RGB only, at 512 px: on 40 human-annotated validation
images they all landed within 0.6 F1 points of each other, and the Scharr-only model had a
real failure mode on fine texture (asphalt read as edges). KernelFT therefore ships the
combined model; per-filter models live in the separate Neural Edge Studio app.

## Architecture

| | |
|---|---|
| Type | Residual U-Net, 4 stages (32 / 64 / 128 / 256 channels), 2 residual blocks per stage |
| Normalisation / activation | GroupNorm · SiLU; skip connections by concatenation |
| Parameters | 5,078,276 |
| Input | `N×6×H×W` NCHW: R, G, B, Sobel-RGB, Scharr-RGB, Laplacian-RGB in [0, 1] |
| Guide contract | `neural-edge-specialists-guidance-v2`: Gaussian pre-blur (σ 0.6 / 0.8 / 1.2), RGB-RMS magnitude, **fixed** unit-step normalization (no per-image statistics) |
| Output | `N×1×H×W` edge probability (sigmoid); H and W any multiple of 8 |
| Training-only heads | Deep-supervision side heads, removed from the ONNX graph |

## Training

| | |
|---|---|
| Data | 1,211 training records: 160 human (BIPED), 640 DIV2K pseudo-targets, 411 procedural; mix 50 / 35 / 15 |
| Labels | Corrected labels v3, soft targets σ 1 |
| Crops | 512 × 512 |
| Loss | BCE (positive weight 8) + gradient L1 0.2 + colour Charbonnier 0.1 + side BCE 0.4 + Tanimoto 0.3 |
| Optimiser | AdamW, constant LR 5e-5, weight decay 1e-4, gradient clipping 1.0, effective batch 8 (1 × 8 accumulation) |
| Schedule | 10 fixed epochs (1,510 updates), FP32 |
| Initialisation | the approved v1 combined weights |
| Hardware | Kaggle, NVIDIA T4, one seed |

Splits are assigned from the hash of each clean source file, so crops of one photo cannot
land in two splits. The training run, its code and every artifact are hash-sealed.

## Integration in KernelFT

- Export: ONNX opset 18, FP32, dynamic H/W. Parity with PyTorch on 512², 256² and 320×448
  inputs: max |Δ| 2.3e-5. The guide port in KernelFT is bit-identical to the training code.
- Inference: 512 px tiles, 128 px overlap, Hann blending, reflect padding to stride 8.
  Guides are computed once over the whole image.
- Post-processing (thin-v2): colour-vector orientation → non-maximum suppression →
  hysteresis (weak ratio 0.5) → width 1/3/5 px. Union 512 needs no classical support gate
  (`support_threshold` 0), which matches how it was evaluated.
- Interpretations are calibrated **for this model** and stored in its contract. Balanced is
  the validation F1 maximum; Structural and Texture are the highest and lowest thresholds
  whose F1 stays within 1.5 points of it:

  | Preset | Threshold / weak ratio | Intent |
  |---|---|---|
  | Structural | 0.90 / 0.50 | contours, least texture |
  | Balanced (default) | 0.85 / 0.50 | best overall F1 |
  | Texture | 0.70 / 0.50 | keeps more surface detail |

## Evaluation

Metric: mean per-image boundary F1 at 2 px tolerance on human BIPED annotations (custom
diagnostic metric, not the official BSDS ODS/OIS benchmark).

### Research evaluation (lab pipeline)

| Split | Raw output | Thin lines (refined) |
|---|---:|---:|
| Validation (40 images) | 0.740 | 0.706 |
| Test (50 images, previously used in the project) | 0.769 | 0.738 |

### A/B inside KernelFT: previous bundled model vs Union 512

Both models run through KernelFT's shipped code (their own guide contract, KernelFT tiling,
thin-v2, each model's own presets), on the same images, on CPU. Paired differences with
bootstrap 95% confidence intervals:

| Interpretation | Validation (40): v1 → Union | Δ F1 [95% CI] | Test (50): Δ F1 [95% CI] |
|---|---|---|---|
| Structural | 0.637 → 0.694 | +5.8 [+4.1, +7.3] | +5.5 [+4.4, +6.7] |
| Balanced | 0.679 → 0.706 | +2.7 [+2.1, +3.5] | +2.7 [+1.8, +3.5] |
| Texture | 0.659 → 0.693 | +3.4 [+2.6, +4.3] | +3.4 [+2.2, +4.5] |

Union 512 wins on 37–39 of 40 validation images per interpretation and 48 of 50 test
images. Inside KernelFT, Balanced reproduces the lab result (0.7062 vs 0.7064), which
confirms the integration is faithful. Speed is unchanged (about 13 s for a 1280 × 720 photo
on Kaggle's CPU; latency is dominated by the network, about 1.35 s per 512 px tile on a
6-core desktop CPU).

## Limitations

- Licence scope is `private-noncommercial-research` because of the training-data licences
  (BIPED, DIV2K). It is not cleared for commercial use.
- One training seed; the test images had been used earlier in the project.
- Small or heavily compressed photos (for example a 480 × 320 JPEG) produce many more
  texture edges than the 1280 × 720 photos it learned from.
- Not validated for any clinical, medical or safety-critical use. CPU only.

## Previous model (KernelFT 1.4–1.5)

`kernelft-neural-edge-small` 1.0.2 (SHA-256 `cd1bad73…`): same architecture trained on 256 px
crops with per-image percentile guide normalization (`neural-edge-rgb-guidance-v1`), presets
Structural 0.90/0.60, Balanced 0.80/0.50, Texture 0.65/0.50. It stays installed for users
upgrading from 1.5 so history entries that reference it replay exactly.

## Reproducing

Training lives in the separate `Kernelft-model-lab` project (PyTorch is never an app
dependency). Product-side checks:

```bash
python -m pytest tests/test_neural_edge.py tests/test_neural_edge_union.py
python tools/export_union_model.py --lab <Kernelft-model-lab> --checkpoint <checkpoint>
```
