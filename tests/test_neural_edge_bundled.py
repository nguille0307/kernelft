"""Bundled PiDi-Edge model, the preprocessing contracts, per-model presets and upgrade."""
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
    PREPROCESSING_ID, PREPROCESSING_RGB_ID, PREPROCESSING_V2_ID, NeuralEdgeError, NeuralEdgeModelContract,
    NeuralEdgeModelManager, OnnxNeuralEdgeRuntime, build_rgb, build_rgb_guidance_v2,
)

ROOT = Path(__file__).resolve().parents[1]
BUNDLED = ROOT / "kernelft" / "bundled_model"
V1_SHA256 = "cd1bad739aab75393745b928e4d2cb648961d58b7f184dc5d43d7c8b25ad0722"
UNION_SHA256 = "d2e5ec50d2d79ecfecf8efd4c83bb84791e76a0b24139d58641dfc8397efda26"
GUIDED = ["R", "G", "B", "sobel_rgb", "scharr_rgb", "laplacian_rgb"]


def _contract(**changes) -> dict:
    return {**json.loads((BUNDLED / "contract.json").read_text(encoding="utf-8")), **changes}


def test_bundled_contract_is_pidi_edge_and_matches_its_weights():
    contract = NeuralEdgeModelContract.read(BUNDLED / "contract.json")
    assert contract.model_id == "pidi-edge-small-biped"
    assert contract.preprocessing_id == PREPROCESSING_RGB_ID and contract.input_channels == ("R", "G", "B")
    assert contract.parameters == 189_043
    assert contract.model_sha256 == sha256_file(BUNDLED / "model.onnx")
    assert (contract.recommended_tile, contract.overlap, contract.support_threshold) == (512, 128, 0.0)
    assert contract.preset_table == {"balanced": (0.6, 0.5), "structural": (0.7, 0.5), "texture": (0.4, 0.5)}


def test_rgb_input_is_the_image_itself_in_rgb_order():
    image = np.zeros((5, 7, 3), np.uint8)
    image[2, 3] = (255, 51, 0)                           # BGR
    features, support = build_rgb(image)
    assert features.shape == (1, 3, 5, 7) and features.dtype == np.float32 and features.flags.c_contiguous
    assert np.allclose(features[0, :, 2, 3], (0.0, 0.2, 1.0))
    assert support.shape == (5, 7) and not support.any()
    with pytest.raises(NeuralEdgeError):
        build_rgb(image.astype(np.float32))


@pytest.mark.parametrize("changes", [
    {"input_channels": GUIDED},                                  # guides declared, RGB prepared
    {"preprocessing_id": PREPROCESSING_V2_ID},                   # RGB declared, guides prepared
    {"support_threshold": 0.03},                                 # would erase every edge
    {"preprocessing_id": "unknown"},
])
def test_contract_rejects_channels_that_do_not_match_the_preprocessing(changes):
    with pytest.raises(NeuralEdgeError):
        NeuralEdgeModelContract.from_mapping(_contract(**changes))


def test_graph_channels_must_match_the_contract(tmp_path):
    pytest.importorskip("onnx")
    guided = tmp_path / "contract.json"
    guided.write_text(json.dumps(_contract(preprocessing_id=PREPROCESSING_V2_ID, input_channels=GUIDED)))
    with pytest.raises(NeuralEdgeError, match="N×6×H×W"):
        NeuralEdgeModelManager(tmp_path / "models").install(BUNDLED / "model.onnx", guided)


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
    assert contract.preprocessing_id == PREPROCESSING_RGB_ID
    assert runtime.preprocessing_id(installed.sha256) == PREPROCESSING_RGB_ID
    assert runtime.preset_table(installed.sha256)["balanced"] == (0.6, 0.5)
    assert runtime.preprocessing_id("f" * 64) == PREPROCESSING_ID          # unknown → legacy default


class _Settings:
    def __init__(self, settings: AppSettings):
        self.value = settings

    def load(self):
        return self.value

    def save(self, settings):
        self.value = settings


@pytest.mark.parametrize("previous,source,expected_new", [
    (V1_SHA256, "managed", True),
    (UNION_SHA256, "managed", True),
    ("a" * 64, "managed", False),         # a model the user installed stays selected
    (UNION_SHA256, "custom", False),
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


@pytest.mark.parametrize("preprocessing,support,presets", [
    (PREPROCESSING_ID, 0.03, None),                                     # 1.4-1.5 (v1)
    (PREPROCESSING_V2_ID, 0.0, {"balanced": [0.85, 0.5]}),              # 1.6 (Union 512)
])
def test_old_history_models_keep_replaying_with_their_own_preprocessing(tmp_path, preprocessing, support, presets):
    """Guided models installed by earlier releases still resolve and receive six channels."""
    changes = {"preprocessing_id": preprocessing, "support_threshold": support,
               "input_channels": GUIDED, "input_name": "input_rgb_guidance"}
    payload = _contract(**changes)
    payload.pop("presets")
    if presets:
        payload["presets"] = presets
    (tmp_path / "contract.json").write_text(json.dumps(payload))
    shutil.copy(BUNDLED / "model.onnx", tmp_path / "model.onnx")
    seen = []

    class Session:
        def run(self, _outputs, feeds):
            value = feeds["input_rgb_guidance"]
            seen.append(value.shape[1])
            return [np.zeros((1, 1, *value.shape[2:]), np.float32)]

    manager = NeuralEdgeModelManager(tmp_path / "models", validate_onnx=False)
    installed = manager.install(tmp_path / "model.onnx", tmp_path / "contract.json")
    runtime = OnnxNeuralEdgeRuntime(manager, session_factory=lambda _path, _threads: Session())
    _p, _s, contract = runtime.probability(np.zeros((40, 40, 3), np.uint8), model_sha256=installed.sha256)
    assert seen == [6] and contract.preprocessing_id == preprocessing
    assert contract.preset_table == ({"balanced": (0.85, 0.5)} if presets else None)
