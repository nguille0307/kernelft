# Bundled Neural Edge model

Model: kernelft-neural-edge-union-512, version 2.0.0 (Neural Edge v9 "Unión").

SHA-256: d2e5ec50d2d79ecfecf8efd4c83bb84791e76a0b24139d58641dfc8397efda26

Input: RGB + Sobel + Scharr + Laplacian guides (contract neural-edge-specialists-guidance-v2,
fixed unit-step normalization). ResU-Net (32/64/128/256), 5,078,276 parameters, trained on
512 px crops for 10 epochs (FP32) and tiled at 512 px with 128 px overlap.

Validation (40 human BIPED images, 2 px boundary F1): raw 0.740, refined 0.706.
Frozen diagnostic test (50 human images, previously used): raw 0.769, refined 0.738.
Interpretations (refined): Structural t=0.90, Balanced t=0.85, Texture t=0.70.

Artifact license scope: private-noncommercial-research

Experimental colored-edge processing. Not a clinical or general-domain quality guarantee.
The package contains only ONNX inference weights and their contract; no datasets, images,
training checkpoints or manifests. Models from earlier releases stay installed so history
entries that reference them can be replayed.
