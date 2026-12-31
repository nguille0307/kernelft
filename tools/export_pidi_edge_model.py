"""Export a released PiDi-Edge checkpoint as KernelFT's bundled Neural Edge model.

Runs in an environment with torch + onnx and a checkout of github.com/nguille0307/pidi-edge
with the v1.0 release weights in ``weights/``:

    python tools/export_pidi_edge_model.py --pidi-edge <checkout>

Writes kernelft/bundled_model/{model.onnx, contract.json} after checking the checkpoint
against the repository's published SHA-256 and the ONNX graph against PyTorch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT = "biped_small_s0"
# Same rule as Union 512, measured through KernelFT on the 40 BIPEDv2 validation images:
# balanced = argmax F1; structural/texture = highest/lowest threshold within 1.5 points of it.
PRESETS = {"structural": [0.70, 0.5], "balanced": [0.60, 0.5], "texture": [0.40, 0.5]}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pidi-edge", type=Path, required=True)
    repo = parser.parse_args().pidi_edge.resolve()
    manifest = json.loads((repo / "experiments/neural_edge_pidi/test/weights.json").read_text(encoding="utf-8"))
    checkpoint = repo / "weights" / f"{CHECKPOINT}.pt"
    checkpoint_sha256 = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    if checkpoint_sha256 != manifest[CHECKPOINT]["sha256"]:
        raise SystemExit(f"{checkpoint.name} does not match the published weights")
    sys.path.insert(0, str(repo / "src"))
    import onnxruntime as ort
    import torch
    from pidiedge.pidi_edge import build_pidi_edge, reparameterize

    state = torch.load(checkpoint, map_location="cpu", weights_only=True)
    model = build_pidi_edge(state["variant"], **state["overrides"])
    model.load_state_dict(state["model"])
    model = reparameterize(model.eval()).eval()     # pixel differences become plain convolutions

    class Export(torch.nn.Module):
        def __init__(self, inner):
            super().__init__()
            self.inner = inner

        def forward(self, rgb):                     # stride-aligned input, as KernelFT tiles it
            return self.inner.forward_export(rgb)

    out = ROOT / "kernelft" / "bundled_model"
    onnx_path = out / "model.onnx"
    axes = {0: "batch", 2: "height", 3: "width"}
    worst = 0.0
    with torch.inference_mode():
        torch.onnx.export(Export(model).eval(), (torch.rand(1, 3, 512, 512),), str(onnx_path),
                          input_names=["input_rgb"], output_names=["edge_probability"],
                          dynamic_axes={"input_rgb": axes, "edge_probability": axes},
                          opset_version=18, dynamo=False)
        session = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
        for shape in ((1, 3, 512, 512), (1, 3, 320, 320), (2, 3, 320, 448)):
            probe = torch.rand(*shape, generator=torch.Generator().manual_seed(sum(shape)))
            got = session.run(None, {"input_rgb": probe.numpy()})[0]
            worst = max(worst, float(np.abs(got - model(probe).numpy()).max()))
    if worst > 1e-4:
        raise SystemExit(f"ONNX parity failed: {worst}")
    digest = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    train = json.loads((repo / "experiments/neural_edge_pidi/splits/biped2/SUMMARY.json").read_text(encoding="utf-8"))
    contract = {
        "format_version": 1, "profile": "neural_edge",
        "model_id": "pidi-edge-small-biped", "version": "1.0.0",
        "model_sha256": digest, "parameters": sum(p.numel() for p in model.parameters()),
        "input_name": "input_rgb", "output_name": "edge_probability",
        "input_channels": ["R", "G", "B"],
        "color": "RGB", "layout": "NCHW", "range": [0.0, 1.0],
        "stride": 8, "training_patch": 320, "recommended_tile": 512, "overlap": 128,
        "preprocessing_id": "pidi-edge-rgb-v1",
        "postprocessing_id": "neural-edge-binary-rgb-v1",
        "support_threshold": 0.0,
        "defaults": {"detail": 0.5, "threshold": PRESETS["balanced"][0], "width": 1},
        "presets": PRESETS,
        "license_scope": "private-noncommercial-research",
        "training_manifest_sha256": train["train"]["sha256"],
        "source_checkpoint_sha256": checkpoint_sha256,
    }
    (out / "contract.json").write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"exported {CHECKPOINT} sha256={digest} parity={worst:.2e}")


if __name__ == "__main__":
    main()
