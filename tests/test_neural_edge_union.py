"""Neural Edge 1.6: bundled Unión 512 model, guidance v2, per-model presets and upgrade."""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from kernelft.domain.models import AppSettings
from kernelft.domain.neural_edge import LEGACY_PRESETS, NeuralEdgeParameters
from kernelft.infrastructure.files import sha256_file
from kernelft.infrastructure.neural_edge import (
    PREPROCESSING_ID, PREPROCESSING_V2_ID, NeuralEdgeModelContract, NeuralEdgeModelManager,
    OnnxNeuralEdgeRuntime, build_rgb_guidance_v2,
)

ROOT = Path(__file__).resolve().parents[1]
BUNDLED = ROOT / "kernelft" / "bundled_model"


def test_bundled_contract_is_union_512_and_matches_its_weights():
    contract = NeuralEdgeModelContract.read(BUNDLED / "contract.json")
    assert contract.model_id == "kernelft-neural-edge-union-512"
    assert contract.preprocessing_id == PREPROCESSING_V2_ID
    assert contract.model_sha256 == sha256_file(BUNDLED / "model.onnx")
    assert (contract.recommended_tile, contract.overlap, contract.support_threshold) == (512, 128, 0.0)
    assert contract.preset_table == {"balanced": (0.85, 0.5), "structural": (0.9, 0.5), "texture": (0.7, 0.5)}


def test_guidance_v2_uses_fixed_normalization_and_rgb_order():
    image = np.zeros((32, 40, 3), np.uint8)
    image[:, 20:] = (255, 255, 255)                       # a white/black unit step
    features, support = build_rgb_guidance_v2(image)
    assert features.shape == (1, 6, 32, 40) and features.dtype == np.float32
    assert 0 <= features.min() and features.max() <= 1
    # The fixed normalization maps a full achromatic step to 1.0 on every guide.
    assert np.allclose(features[0, 3:].max(axis=(1, 2)), 1.0, atol=1e-5)
    assert np.allclose(support, features[0, 3:].max(axis=0))
    blue = np.zeros((4, 4, 3), np.uint8)
    blue[..., 0] = 255                                   # BGR input: pure blue
    assert features is not None and build_rgb_guidance_v2(blue)[0][0, 2].max() == 1.0


def test_guidance_v2_does_not_depend_on_image_statistics():
    """Unlike v1 (per-image percentile), adding content elsewhere must not rescale a guide."""
    base = np.full((48, 48, 3), 90, np.uint8)
    base[:, 24:] = 140
    louder = base.copy()
    louder[:4, :4] = 255
    a, _ = build_rgb_guidance_v2(base)
    b, _ = build_rgb_guidance_v2(louder)
    assert np.allclose(a[0, 3:, 20:, 20:28], b[0, 3:, 20:, 20:28])


def test_presets_come_from_the_model_or_fall_back_to_legacy():
    union = {"structural": (0.9, 0.5), "balanced": (0.85, 0.5), "texture": (0.7, 0.5)}
    assert NeuralEdgeParameters.preset("balanced", union).threshold == 0.85
    assert NeuralEdgeParameters.preset("balanced").threshold == LEGACY_PRESETS["balanced"][0] == 0.8
    with pytest.raises(ValueError):
        NeuralEdgeParameters.preset("unknown", union)


def test_runtime_runs_the_bundled_model_and_remembers_its_contract(tmp_path):
    pytest.importorskip("onnxruntime")
    manager = NeuralEdgeModelManager(tmp_path / "models")
    installed = manager.install(BUNDLED / "model.onnx", BUNDLED / "contract.json")
    runtime = OnnxNeuralEdgeRuntime(manager, threads=2)
    image = (np.random.default_rng(1).random((70, 90, 3)) * 255).astype(np.uint8)
    probability, support, contract = runtime.probability(image, model_sha256=installed.sha256)
    assert probability.shape == (70, 90) and np.isfinite(probability).all()
    assert 0 <= probability.min() <= probability.max() <= 1
    assert contract.preprocessing_id == PREPROCESSING_V2_ID
    assert runtime.preprocessing_id(installed.sha256) == PREPROCESSING_V2_ID
    assert runtime.preset_table(installed.sha256)["balanced"] == (0.85, 0.5)
    assert runtime.preprocessing_id("f" * 64) == PREPROCESSING_ID          # unknown → legacy default


class _Settings:
    def __init__(self, settings: AppSettings):
        self.value = settings

    def load(self):
        return self.value

    def save(self, settings):
        self.value = settings


@pytest.mark.parametrize("previous,source,expected_new", [
    ("cd1bad739aab75393745b928e4d2cb648961d58b7f184dc5d43d7c8b25ad0722", "managed", True),
    ("a" * 64, "managed", False),         # a model the user installed stays selected
    ("cd1bad739aab75393745b928e4d2cb648961d58b7f184dc5d43d7c8b25ad0722", "custom", False),
])
def test_upgrade_moves_only_users_of_the_previous_bundled_model(tmp_path, previous, source, expected_new):
    from kernelft.infrastructure import bundled_model
    settings = AppSettings()
    settings = replace(settings, ai=replace(settings.ai, model_sha256=previous, model_source=source))
    repository = _Settings(settings)
    manager = NeuralEdgeModelManager(tmp_path / "models", validate_onnx=False)
    bundled_model.seed_model(manager, repository, first_launch=False)
    new = json.loads((BUNDLED / "contract.json").read_text())["model_sha256"]
    assert (repository.value.ai.model_sha256 == new) is expected_new
    assert manager.managed_default_sha256() == new


def test_old_history_model_keeps_replaying_with_its_own_preprocessing(tmp_path):
    """A v1 model installed by an earlier release still resolves and keeps the v1 contract."""
    v1_contract = json.loads((BUNDLED / "contract.json").read_text())
    v1_contract.update(preprocessing_id=PREPROCESSING_ID, support_threshold=0.03, overlap=64)
    v1_contract.pop("presets")
    folder = tmp_path / "v1"
    folder.mkdir()
    shutil.copy(BUNDLED / "model.onnx", folder / "model.onnx")
    (folder / "contract.json").write_text(json.dumps(v1_contract))
    manager = NeuralEdgeModelManager(tmp_path / "models", validate_onnx=False)
    installed = manager.install(folder / "model.onnx", folder / "contract.json")
    assert installed.contract.preprocessing_id == PREPROCESSING_ID
    assert installed.contract.preset_table is None
