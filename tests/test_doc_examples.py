import json
from pathlib import Path

import cv2

from tools.generate_doc_examples import generate


def test_doc_examples_are_generated_by_the_real_engine(tmp_path):
    manifest = generate(tmp_path)

    assert manifest["engine"].endswith("OpenCVImageProcessor")
    assert set(manifest["files"]) == {
        "reference.png", "blur.png", "sobel.png", "scharr.png", "sharpen.png",
        "threshold.png", "kernel-3.png", "kernel-5.png", "kernel-7.png",
        "gabor.png", "grayscale.png", "morphology.png", "zone.png",
    }
    persisted = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert persisted["seed"] == 20260830
    for filename, metadata in persisted["files"].items():
        image = cv2.imread(str(tmp_path / filename), cv2.IMREAD_COLOR)
        assert image is not None
        assert image.shape == (200, 320, 3)
        assert len(metadata["sha256"]) == 64


def test_packaged_doc_manifest_matches_expected_dimensions():
    root = Path(__file__).resolve().parents[1] / "kernelft" / "ui" / "assets" / "docs"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    assert all(item["width"] == 320 for item in manifest["files"].values())
    assert all(item["height"] == 200 for item in manifest["files"].values())
