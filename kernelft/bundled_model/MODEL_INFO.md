# Bundled Neural Edge model

Model: pidi-edge-small-biped, version 1.0.0 (PiDi-Edge Small, BIPED recipe, seed 0).
Source: https://github.com/nguille0307/pidi-edge

SHA-256: 169fc3a1e0fbd2ac4dd8bda5867b16874e422e6a0ea81c03bdbff284601f9055

Input: RGB in [0, 1] (contract pidi-edge-rgb-v1). PiDiNet-Small architecture with its
pixel-difference convolutions folded into plain ones, 189,043 parameters, tiled at 512 px
with 128 px overlap.

Validation through KernelFT (40 human BIPEDv2 images, 2 px boundary F1, thin lines): 0.802.
Interpretations: Structural t=0.70, Balanced t=0.60, Texture t=0.40.

Artifact license scope: private-noncommercial-research

Experimental colored-edge processing. Not a clinical or general-domain quality guarantee.
The package contains only ONNX inference weights and their contract; no datasets, images,
training checkpoints or manifests. Models from earlier releases stay installed so history
entries that reference them can be replayed.
