"""Validated ONNX runtime and deterministic RGB edge composition."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from threading import Event, RLock
from typing import Callable, Protocol

import cv2
import numpy as np

from kernelft.domain.neural_edge import NeuralEdgeParameters
from kernelft.domain.protocols import ImageArray
from kernelft.infrastructure.files import sha256_file
from kernelft.infrastructure.resource_budget import inference_threads


PREPROCESSING_ID = "neural-edge-rgb-guidance-v1"          # bundled 1.x model (per-image percentile)
PREPROCESSING_V2_ID = "neural-edge-specialists-guidance-v2"  # Unión 512: fixed unit-step normalization
PREPROCESSING_RGB_ID = "pidi-edge-rgb-v1"            # PiDi-Edge: plain RGB, no classical guides
_GUIDED_CHANNELS = ("R", "G", "B", "sobel_rgb", "scharr_rgb", "laplacian_rgb")
# Input channels each preprocessing contract produces; the ONNX input must match.
INPUT_CHANNELS = {
    PREPROCESSING_ID: _GUIDED_CHANNELS,
    PREPROCESSING_V2_ID: _GUIDED_CHANNELS,
    PREPROCESSING_RGB_ID: ("R", "G", "B"),
}
# Shown when no model is selected, e.g. after an "editor only" installation.
NO_MODEL_MESSAGE = "NOT INSTALLED: RUN THE KERNELFT INSTALLER AGAIN AND ADD NEURAL EDGE, OR LOAD A MODEL IN SETTINGS > AI & MODELS"
POSTPROCESSING_ID = "neural-edge-binary-rgb-v1"


class NeuralEdgeError(RuntimeError):
    """Controlled product-facing inference or artifact error."""


class NeuralEdgeCancelled(NeuralEdgeError):
    pass


@dataclass(frozen=True, slots=True)
class NeuralEdgeModelContract:
    format_version: int
    model_id: str
    version: str
    profile: str
    model_sha256: str
    input_name: str
    output_name: str
    input_channels: tuple[str, ...]
    color: str
    layout: str
    value_range: tuple[float, float]
    stride: int
    training_patch: int
    recommended_tile: int
    overlap: int
    preprocessing_id: str
    postprocessing_id: str
    default_detail: float
    default_threshold: float
    default_width: int
    support_threshold: float
    parameters: int = 0
    # Optional per-model interpretation table: ((preset_id, threshold, weak_ratio), ...).
    # Thresholds are model-specific; models without one keep the 1.x calibration.
    presets: tuple[tuple[str, float, float], ...] = ()

    @classmethod
    def from_mapping(cls, payload: dict[str, object]) -> "NeuralEdgeModelContract":
        # A contract comes from a user-chosen file: any malformed field must surface as
        # the controlled NeuralEdgeError, never as a raw TypeError/ValueError (found by fuzzing).
        try:
            return cls._from_mapping(payload)
        except NeuralEdgeError:
            raise
        except (TypeError, ValueError, AttributeError, OverflowError) as exc:
            raise NeuralEdgeError(f"Invalid Neural Edge contract: {exc}") from exc

    @classmethod
    def _from_mapping(cls, payload: dict[str, object]) -> "NeuralEdgeModelContract":
        if not isinstance(payload, dict):
            raise NeuralEdgeError("Invalid Neural Edge contract: expected a JSON object")
        defaults = payload.get("defaults", {})
        if not isinstance(defaults, dict):
            raise NeuralEdgeError("Invalid Neural Edge contract: defaults must be an object")
        contract = cls(
            format_version=int(payload.get("format_version", 0)),
            model_id=str(payload.get("model_id", "")).strip(),
            version=str(payload.get("version", "")).strip(),
            profile=str(payload.get("profile", "")).strip(),
            model_sha256=str(payload.get("model_sha256", "")).strip().lower(),
            input_name=str(payload.get("input_name", "input_rgb_guidance")),
            output_name=str(payload.get("output_name", "edge_probability")),
            input_channels=tuple(str(value) for value in payload.get("input_channels", ())),
            color=str(payload.get("color", "")),
            layout=str(payload.get("layout", "")),
            value_range=tuple(float(value) for value in payload.get("range", ())),  # type: ignore[arg-type]
            stride=int(payload.get("stride", 0)),
            training_patch=int(payload.get("training_patch", 0)),
            recommended_tile=int(payload.get("recommended_tile", 0)),
            overlap=int(payload.get("overlap", 0)),
            preprocessing_id=str(payload.get("preprocessing_id", "")),
            postprocessing_id=str(payload.get("postprocessing_id", "")),
            default_detail=float(defaults.get("detail", 0.5)),
            default_threshold=float(defaults.get("threshold", 0.5)),
            default_width=int(defaults.get("width", 1)),
            support_threshold=float(payload.get("support_threshold", 0.03)),
            parameters=int(payload.get("parameters", 0)),
            presets=_parse_presets(payload.get("presets")),
        )
        contract.validate()
        return contract

    @classmethod
    def read(cls, path: Path) -> "NeuralEdgeModelContract":
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError) as exc:
            raise NeuralEdgeError(f"Invalid Neural Edge contract: {exc}") from exc
        if not isinstance(payload, dict):
            raise NeuralEdgeError("Invalid Neural Edge contract: expected a JSON object")
        return cls.from_mapping(payload)

    def validate(self) -> None:
        if self.format_version != 1 or self.profile != "neural_edge":
            raise NeuralEdgeError("Unsupported Neural Edge contract or profile")
        if not self.model_id or not self.version:
            raise NeuralEdgeError("The model contract needs model_id and version")
        if self.model_sha256 and (
            len(self.model_sha256) != 64
            or any(value not in "0123456789abcdef" for value in self.model_sha256)
        ):
            raise NeuralEdgeError("model_sha256 must be a lowercase SHA-256 digest")
        if self.preprocessing_id not in PREPROCESSORS:
            raise NeuralEdgeError("Unsupported Neural Edge preprocessing contract")
        expected = INPUT_CHANNELS[self.preprocessing_id]
        if self.input_channels != expected:
            raise NeuralEdgeError(f"Expected input channels {expected}")
        if self.color != "RGB" or self.layout != "NCHW" or self.value_range != (0.0, 1.0):
            raise NeuralEdgeError("Only RGB/NCHW/[0,1] Neural Edge models are supported")
        if self.stride < 1 or self.stride & (self.stride - 1):
            raise NeuralEdgeError("Model stride must be a positive power of two")
        if self.training_patch < self.stride or self.training_patch % self.stride:
            raise NeuralEdgeError("training_patch must be divisible by stride")
        if self.recommended_tile < self.training_patch or self.recommended_tile % self.stride:
            raise NeuralEdgeError("recommended_tile must be divisible by stride")
        if not 0 <= self.overlap < self.recommended_tile:
            raise NeuralEdgeError("overlap must be smaller than the tile")
        if self.postprocessing_id != POSTPROCESSING_ID:
            raise NeuralEdgeError("Unsupported Neural Edge postprocessing contract")
        NeuralEdgeParameters(
            self.default_detail, self.default_threshold, self.default_width
        )
        if not 0.0 <= self.support_threshold <= 1.0:
            raise NeuralEdgeError("support_threshold must be from 0 to 1")
        if self.preprocessing_id == PREPROCESSING_RGB_ID and self.support_threshold != 0.0:
            # There is no classical support without guides: a gate would erase every edge.
            raise NeuralEdgeError("RGB-only models need support_threshold 0")
        for preset_id, threshold, weak_ratio in self.presets:
            NeuralEdgeParameters.refined(threshold, preset_id=preset_id, weak_ratio=weak_ratio)

    @property
    def preset_table(self) -> dict[str, tuple[float, float]] | None:
        return {pid: (t, w) for pid, t, w in self.presets} or None

    def to_mapping(self) -> dict[str, object]:
        payload = asdict(self)
        payload["range"] = payload.pop("value_range")
        payload["defaults"] = {
            "detail": payload.pop("default_detail"),
            "threshold": payload.pop("default_threshold"),
            "width": payload.pop("default_width"),
        }
        payload["presets"] = {pid: [t, w] for pid, t, w in self.presets}
        if not payload["presets"]:
            del payload["presets"]
        return payload


def _parse_presets(value: object) -> tuple[tuple[str, float, float], ...]:
    if value is None:
        return ()
    if not isinstance(value, dict):
        raise NeuralEdgeError("Invalid Neural Edge contract: presets must be an object")
    parsed = []
    for preset_id, pair in sorted(value.items()):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise NeuralEdgeError("Each preset needs [threshold, weak_ratio]")
        parsed.append((str(preset_id), float(pair[0]), float(pair[1])))
    return tuple(parsed)


@dataclass(frozen=True, slots=True)
class InstalledNeuralEdgeModel:
    directory: Path
    model_path: Path
    contract_path: Path
    sha256: str
    contract: NeuralEdgeModelContract




class NeuralEdgeModelManager:
    """Install artifacts atomically and address them by immutable content hash."""

    def __init__(
        self,
        root: Path,
        *,
        maximum_bytes: int = 1_000_000_000,
        validate_onnx: bool = True,
    ) -> None:
        self.root = root
        self.maximum_bytes = maximum_bytes
        self.validate_onnx = validate_onnx

    @staticmethod
    def _validate_onnx_graph(
        model_path: Path,
        contract: NeuralEdgeModelContract,
    ) -> None:
        try:
            import onnx  # type: ignore[import-not-found]
        except ImportError as exc:
            raise NeuralEdgeError(
                "ONNX validation is unavailable; install KernelFT with the ai extra"
            ) from exc
        try:
            graph = onnx.load(str(model_path), load_external_data=False)
            onnx.checker.check_model(str(model_path))
        except Exception as exc:
            raise NeuralEdgeError(f"The ONNX graph is invalid: {exc}") from exc
        versions = {value.domain: value.version for value in graph.opset_import}
        if versions.get("") != 18:
            raise NeuralEdgeError("Neural Edge models must use ONNX opset 18")
        if any(node.domain not in {"", "ai.onnx"} for node in graph.graph.node):
            raise NeuralEdgeError("Custom ONNX operator domains are not supported")
        if any(
            initializer.data_location == onnx.TensorProto.EXTERNAL
            for initializer in graph.graph.initializer
        ):
            raise NeuralEdgeError("External ONNX tensor data is not supported")
        if len(graph.graph.input) != 1 or graph.graph.input[0].name != contract.input_name:
            raise NeuralEdgeError("The ONNX input signature does not match the contract")
        if len(graph.graph.output) != 1 or graph.graph.output[0].name != contract.output_name:
            raise NeuralEdgeError("The ONNX output signature does not match the contract")
        input_type = graph.graph.input[0].type.tensor_type
        output_type = graph.graph.output[0].type.tensor_type
        if (
            input_type.elem_type != onnx.TensorProto.FLOAT
            or output_type.elem_type != onnx.TensorProto.FLOAT
        ):
            raise NeuralEdgeError("Neural Edge input and output must be FP32")
        input_dims = input_type.shape.dim
        output_dims = output_type.shape.dim
        channels = len(contract.input_channels)
        if len(input_dims) != 4 or input_dims[1].dim_value != channels:
            raise NeuralEdgeError(f"Neural Edge ONNX input must be N×{channels}×H×W")
        if len(output_dims) != 4 or output_dims[1].dim_value != 1:
            raise NeuralEdgeError("Neural Edge ONNX output must be N×1×H×W")

    def install(self, model_path: Path, contract_path: Path | None = None) -> InstalledNeuralEdgeModel:
        model_path = model_path.resolve()
        if model_path.suffix.lower() != ".onnx" or not model_path.is_file():
            raise NeuralEdgeError("Choose an existing .onnx Neural Edge model")
        if model_path.stat().st_size <= 0 or model_path.stat().st_size > self.maximum_bytes:
            raise NeuralEdgeError("The ONNX model is empty or exceeds the 1 GB safety limit")
        candidate_contract = contract_path or model_path.with_suffix(".json")
        if not candidate_contract.is_file():
            sibling = model_path.parent / "contract.json"
            candidate_contract = sibling if sibling.is_file() else candidate_contract
        contract = NeuralEdgeModelContract.read(candidate_contract)
        digest = sha256_file(model_path)
        if contract.model_sha256 and contract.model_sha256 != digest:
            raise NeuralEdgeError("The ONNX checksum does not match its contract")
        if self.validate_onnx:
            self._validate_onnx_graph(model_path, contract)
        destination = self.root / digest
        installed_model = destination / "model.onnx"
        installed_contract = destination / "contract.json"
        if destination.exists():
            return self.resolve(digest)
        self.root.mkdir(parents=True, exist_ok=True)
        temporary = Path(tempfile.mkdtemp(prefix="neural-edge-", dir=self.root))
        try:
            shutil.copy2(model_path, temporary / "model.onnx")
            normalized = contract.to_mapping()
            normalized["model_sha256"] = digest
            (temporary / "contract.json").write_text(
                json.dumps(normalized, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            os.replace(temporary, destination)
        except Exception:
            shutil.rmtree(temporary, ignore_errors=True)
            raise
        return InstalledNeuralEdgeModel(
            destination, installed_model, installed_contract, digest,
            NeuralEdgeModelContract.read(installed_contract),
        )

    def resolve(self, digest: str) -> InstalledNeuralEdgeModel:
        normalized = digest.strip().lower()
        if len(normalized) != 64 or any(value not in "0123456789abcdef" for value in normalized):
            raise NeuralEdgeError("Invalid Neural Edge model identifier")
        directory = self.root / normalized
        model_path = directory / "model.onnx"
        contract_path = directory / "contract.json"
        if not model_path.is_file() or not contract_path.is_file():
            raise NeuralEdgeError("The selected Neural Edge model is missing; reinstall or replace it")
        actual = sha256_file(model_path)
        if actual != normalized:
            raise NeuralEdgeError("The installed Neural Edge model failed checksum validation")
        contract = NeuralEdgeModelContract.read(contract_path)
        if contract.model_sha256 != normalized:
            raise NeuralEdgeError("The installed contract and model checksum differ")
        return InstalledNeuralEdgeModel(directory, model_path, contract_path, normalized, contract)

    def managed_default_sha256(self) -> str | None:
        marker = self.root / "default.json"
        if not marker.is_file():
            return None
        try:
            payload = json.loads(marker.read_text(encoding="utf-8"))
            digest = str(payload["model_sha256"])
            self.resolve(digest)
        except (OSError, ValueError, TypeError, KeyError, NeuralEdgeError):
            return None
        return digest

    def set_managed_default(self, digest: str) -> InstalledNeuralEdgeModel:
        installed = self.resolve(digest)
        self.root.mkdir(parents=True, exist_ok=True)
        temporary = self.root / "default.json.tmp"
        temporary.write_text(
            json.dumps({"model_sha256": digest}, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, self.root / "default.json")
        return installed


def _normalized(response: np.ndarray) -> np.ndarray:
    response = np.asarray(response, dtype=np.float32)
    scale = max(float(np.percentile(response, 99.5)), 1e-3)
    return np.clip(response / scale, 0.0, 1.0).astype(np.float32)


def build_rgb_guidance(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]:
    """Return six-channel RGB/guidance input and the fused classical support base."""
    if image_bgr.ndim != 3 or image_bgr.shape[2] != 3 or image_bgr.dtype != np.uint8:
        raise NeuralEdgeError("Neural Edge expects a uint8 BGR image with three channels")
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0

    def vector_gradient(operator: Callable[..., np.ndarray], kernel: int | None = None) -> np.ndarray:
        values: list[np.ndarray] = []
        for channel in cv2.split(rgb):
            kwargs = {"ksize": kernel} if kernel is not None else {}
            x = operator(channel, cv2.CV_32F, 1, 0, borderType=cv2.BORDER_REFLECT_101, **kwargs)
            y = operator(channel, cv2.CV_32F, 0, 1, borderType=cv2.BORDER_REFLECT_101, **kwargs)
            values.append(x * x + y * y)
        return np.sqrt(np.maximum(np.sum(values, axis=0), 0.0))

    sobel = _normalized(vector_gradient(cv2.Sobel, 3))
    scharr = _normalized(vector_gradient(cv2.Scharr))
    laplacian_channels = [
        cv2.Laplacian(channel, cv2.CV_32F, ksize=3, borderType=cv2.BORDER_REFLECT_101)
        for channel in cv2.split(rgb)
    ]
    laplacian = _normalized(np.sqrt(np.sum(np.square(laplacian_channels), axis=0)))
    guidance = np.stack((sobel, scharr, laplacian), axis=2)
    features = np.concatenate((rgb, guidance), axis=2).transpose(2, 0, 1)[None]
    return np.ascontiguousarray(features, dtype=np.float32), guidance.max(axis=2)


# (operator, Gaussian sigma, Gaussian kernel, derivative kernel, derivative scale) of the
# guidance the Unión 512 model was trained with. Identical to
# kernelft_model_lab.specialist_preprocessing (contract neural-edge-specialists-guidance-v2).
_V2_GUIDES = (("sobel", 0.6, 5, 3, 1 / 4), ("scharr", 0.8, 7, -1, 1 / 16), ("laplacian", 1.2, 9, 3, 1 / 8))


def _v2_response(rgb: np.ndarray, operator: str, sigma: float, size: int, ksize: int, scale: float) -> np.ndarray:
    value = cv2.GaussianBlur(rgb, (size, size), sigma, sigmaY=sigma, borderType=cv2.BORDER_REFLECT_101)
    if operator == "laplacian":
        lap = cv2.Laplacian(value, cv2.CV_32F, ksize=ksize, scale=scale, delta=0, borderType=cv2.BORDER_REFLECT_101)
        return np.sqrt(np.maximum(np.square(lap).mean(axis=2), 0))
    derivative = cv2.Scharr if operator == "scharr" else cv2.Sobel
    extra = {} if operator == "scharr" else {"ksize": ksize}
    dx = derivative(value, cv2.CV_32F, 1, 0, scale=scale, delta=0, borderType=cv2.BORDER_REFLECT_101, **extra)
    dy = derivative(value, cv2.CV_32F, 0, 1, scale=scale, delta=0, borderType=cv2.BORDER_REFLECT_101, **extra)
    return np.sqrt(np.maximum((dx * dx + dy * dy).mean(axis=2), 0))


def _v2_gains() -> tuple[float, ...]:
    """Fixed unit-step normalization, never estimated from the user's image."""
    step = np.zeros((64, 128, 3), np.float32)
    step[:, 64:] = 1.0
    return tuple(max(float(_v2_response(step, *guide).max()), 1e-6) for guide in _V2_GUIDES)


_V2_GAINS: tuple[float, ...] | None = None


def build_rgb_guidance_v2(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]:
    """Six-channel input of the Unión 512 model and its max-guide support base."""
    global _V2_GAINS
    if image_bgr.ndim != 3 or image_bgr.shape[2] != 3 or image_bgr.dtype != np.uint8:
        raise NeuralEdgeError("Neural Edge expects a uint8 BGR image with three channels")
    if _V2_GAINS is None:
        _V2_GAINS = _v2_gains()
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    guidance = np.stack([np.clip(_v2_response(rgb, *guide) / gain, 0, 1)
                         for guide, gain in zip(_V2_GUIDES, _V2_GAINS)], axis=2)
    features = np.concatenate((rgb, guidance), axis=2).transpose(2, 0, 1)[None]
    return np.ascontiguousarray(features, dtype=np.float32), guidance.max(axis=2).astype(np.float32)


def build_rgb(image_bgr: ImageArray) -> tuple[np.ndarray, np.ndarray]:
    """Three-channel PiDi-Edge input; without guides the classical support is empty."""
    if image_bgr.ndim != 3 or image_bgr.shape[2] != 3 or image_bgr.dtype != np.uint8:
        raise NeuralEdgeError("Neural Edge expects a uint8 BGR image with three channels")
    rgb = image_bgr[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0
    return np.ascontiguousarray(rgb), np.zeros(image_bgr.shape[:2], np.float32)


PREPROCESSORS = {
    PREPROCESSING_ID: build_rgb_guidance,
    PREPROCESSING_V2_ID: build_rgb_guidance_v2,
    PREPROCESSING_RGB_ID: build_rgb,
}


def compose_rgb_edges(
    image_bgr: ImageArray,
    probability: np.ndarray,
    support_base: np.ndarray,
    parameters: NeuralEdgeParameters,
    *,
    support_threshold: float,
) -> ImageArray:
    if probability.shape != image_bgr.shape[:2] or support_base.shape != probability.shape:
        raise NeuralEdgeError("Neural Edge output shape does not match the source image")
    if not np.isfinite(probability).all():
        raise NeuralEdgeError("Neural Edge produced non-finite probabilities")
    probability = np.clip(probability.astype(np.float32), 0.0, 1.0)
    base = np.clip(support_base.astype(np.float32), 0.0, 1.0)
    support = base >= support_threshold
    support = cv2.dilate(support.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
    if parameters.refinement == "thin-v2":
        mask = refined_edge_mask(image_bgr, probability, support, parameters)
        result = np.zeros_like(image_bgr)
        result[mask] = image_bgr[mask]
        return result
    fused = 1.0 - (1.0 - probability) * (1.0 - parameters.detail * base)
    mask = support & (fused >= parameters.threshold)
    if parameters.width > 1:
        mask = cv2.dilate(
            mask.astype(np.uint8), np.ones((3, 3), np.uint8),
            iterations=parameters.width - 1,
        ) > 0
        mask &= cv2.dilate(support.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=parameters.width - 1) > 0
    result = np.zeros_like(image_bgr)
    result[mask] = image_bgr[mask]
    return result


def refined_edge_mask(image: ImageArray, probability: np.ndarray,
                      support: np.ndarray, parameters: NeuralEdgeParameters) -> np.ndarray:
    """Frozen calibrated v2: colour-vector NMS, hysteresis, no component pruning."""
    x = cv2.GaussianBlur(image.astype(np.float32) / 255, (0, 0), .8)
    dx = cv2.Sobel(x, cv2.CV_32F, 1, 0)
    dy = cv2.Sobel(x, cv2.CV_32F, 0, 1)
    theta = .5 * np.arctan2(2 * (dx * dy).sum(2), (dx * dx - dy * dy).sum(2))
    yy, xx = np.indices(probability.shape, dtype=np.float32)
    ux, uy = np.cos(theta), np.sin(theta)
    a = cv2.remap(probability, xx + ux, yy + uy, cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_REFLECT_101)
    b = cv2.remap(probability, xx - ux, yy - uy, cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_REFLECT_101)
    nms = np.where((probability >= a) & (probability > b) & support, probability, 0)
    weak = (nms > 0) & (nms >= parameters.threshold * parameters.weak_ratio)
    count, labels = cv2.connectedComponents(weak.astype(np.uint8), connectivity=8)
    keep = np.zeros(count, bool)
    keep[np.unique(labels[(nms > 0) & (nms >= parameters.threshold)])] = True
    keep[0] = False
    mask = keep[labels]
    if parameters.width > 1:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (parameters.width,) * 2)
        mask = cv2.dilate(mask.astype(np.uint8), kernel) > 0
    return mask


class _InferenceSession(Protocol):
    def run(self, output_names: list[str], feeds: dict[str, np.ndarray]) -> list[np.ndarray]: ...


ProgressCallback = Callable[[int, int], None]


class OnnxNeuralEdgeRuntime:
    """Lazy CPU ONNX inference with deterministic tiling and probability caching."""

    def __init__(
        self,
        manager: NeuralEdgeModelManager,
        *,
        model_sha256: str | None = None,
        threads: int = 0,
        tile_size: int = 0,
        session_factory: Callable[[Path, int], _InferenceSession] | None = None,
        cache_entries: int = 3,
        cache_bytes: int = 128 * 1024 * 1024,
        session_entries: int = 2,
    ) -> None:
        self.manager = manager
        self._active_model_sha256 = model_sha256
        self.threads = max(0, int(threads))
        self.tile_size = int(tile_size) if int(tile_size) in {0, 256, 512} else 0
        self._session_factory = session_factory or self._create_session
        self._sessions: OrderedDict[str, _InferenceSession] = OrderedDict()
        self._session_entries = max(1, int(session_entries))
        self._cache: OrderedDict[str, tuple[np.ndarray, np.ndarray]] = OrderedDict()
        self._cache_entries = max(1, cache_entries)
        self._cache_bytes = max(0, int(cache_bytes))
        self._lock = RLock()
        # Contract facts learned while resolving on a worker; read by the GUI without hashing.
        self._contracts: dict[str, NeuralEdgeModelContract] = {}

    @property
    def active_model_sha256(self) -> str | None:
        return self._active_model_sha256

    def activate(self, digest: str | None) -> None:
        if digest is not None:
            self.manager.resolve(digest)
        self._active_model_sha256 = digest

    def configure(self, *, threads: int, tile_size: int) -> None:
        normalized_threads = max(0, int(threads))
        normalized_tile = int(tile_size) if int(tile_size) in {0, 256, 512} else 0
        with self._lock:
            if normalized_threads != self.threads:
                self.threads = normalized_threads
                self._sessions.clear()
            if normalized_tile != self.tile_size:
                self.tile_size = normalized_tile

    def status(self) -> tuple[bool, str]:
        if not self._active_model_sha256:
            return False, "NO VALIDATED MODEL"
        try:
            model = self.manager.resolve(self._active_model_sha256)
        except NeuralEdgeError as exc:
            return False, str(exc).upper()
        try:
            self._session(model)
        except NeuralEdgeError as exc:
            return False, str(exc).upper()
        return True, f"{model.contract.model_id} {model.contract.version} | CPU FP32"

    def prepare(self, digest: str | None, *, threads: int, tile_size: int) -> tuple[bool, str]:
        """Validate and warm a selected model once; call from a serialized worker.

        UI readiness is cached by its coordinator, never used to bypass the
        model integrity validation performed by probability() before inference.
        """
        self.configure(threads=threads, tile_size=tile_size)
        self._active_model_sha256 = None
        if digest is None:
            return False, NO_MODEL_MESSAGE
        model = self.manager.resolve(digest)
        self._session(model)
        self._contracts[digest] = model.contract
        self._active_model_sha256 = digest
        return True, f"{model.contract.model_id} {model.contract.version} | CPU FP32"

    def preprocessing_id(self, digest: str) -> str:
        contract = self._contracts.get(digest)
        return contract.preprocessing_id if contract is not None else PREPROCESSING_ID

    def preset_table(self, digest: str) -> dict[str, tuple[float, float]] | None:
        contract = self._contracts.get(digest)
        return contract.preset_table if contract is not None else None

    @staticmethod
    def _create_session(model_path: Path, threads: int) -> _InferenceSession:
        try:
            import onnxruntime as ort  # type: ignore[import-not-found]
        except ImportError as exc:
            raise NeuralEdgeError(
                "ONNX Runtime is not installed; install KernelFT with the ai extra"
            ) from exc
        options = ort.SessionOptions()
        effective_threads = inference_threads(threads)
        if effective_threads:
            options.intra_op_num_threads = effective_threads
        try:
            return ort.InferenceSession(
                str(model_path), sess_options=options,
                providers=["CPUExecutionProvider"],
            )
        except Exception as exc:
            raise NeuralEdgeError(f"Could not load the ONNX model: {exc}") from exc

    def _session(self, installed: InstalledNeuralEdgeModel) -> _InferenceSession:
        with self._lock:
            session = self._sessions.get(installed.sha256)
            if session is None:
                session = self._session_factory(installed.model_path, self.threads)
                if hasattr(session, "get_inputs") and hasattr(session, "get_outputs"):
                    inputs = session.get_inputs()  # type: ignore[attr-defined]
                    outputs = session.get_outputs()  # type: ignore[attr-defined]
                    if (
                        len(inputs) != 1
                        or inputs[0].name != installed.contract.input_name
                        or len(outputs) != 1
                        or outputs[0].name != installed.contract.output_name
                    ):
                        raise NeuralEdgeError(
                            "The ONNX Runtime signature does not match the model contract"
                        )
                self._sessions[installed.sha256] = session
                while len(self._sessions) > self._session_entries:
                    self._sessions.popitem(last=False)
            self._sessions.move_to_end(installed.sha256)
            return session

    @staticmethod
    def _positions(length: int, tile: int, overlap: int) -> list[int]:
        if length <= tile:
            return [0]
        step = max(1, tile - overlap)
        values = list(range(0, length - tile + 1, step))
        if values[-1] != length - tile:
            values.append(length - tile)
        return values

    def _infer_probability(
        self,
        features: np.ndarray,
        installed: InstalledNeuralEdgeModel,
        *,
        preview: bool,
        cancel_event: Event | None,
        progress: ProgressCallback | None,
        tile_size: int = 0,
    ) -> np.ndarray:
        contract = installed.contract
        requested_tile = tile_size or self.tile_size or contract.recommended_tile
        tile = max(contract.training_patch, requested_tile)
        tile -= tile % contract.stride
        height, width = features.shape[-2:]
        padded_height = max(tile, ((height + contract.stride - 1) // contract.stride) * contract.stride)
        padded_width = max(tile, ((width + contract.stride - 1) // contract.stride) * contract.stride)
        pad_h, pad_w = padded_height - height, padded_width - width
        mode = "reflect" if height > 1 and width > 1 else "edge"
        padded = np.pad(features, ((0, 0), (0, 0), (0, pad_h), (0, pad_w)), mode=mode)
        ys = self._positions(padded_height, tile, contract.overlap)
        xs = self._positions(padded_width, tile, contract.overlap)
        total = len(ys) * len(xs)
        accumulator = np.zeros((padded_height, padded_width), np.float32)
        weights = np.zeros_like(accumulator)
        axis = np.hanning(tile)
        window = np.maximum(np.outer(axis, axis), 1e-3).astype(np.float32)
        session = self._session(installed)
        run_options = None
        if cancel_event is not None:
            from .inference_stop import InferenceStop
            if isinstance(cancel_event, InferenceStop):
                import onnxruntime as ort
                if isinstance(session, ort.InferenceSession):
                    run_options = cancel_event.run_options()
        completed = 0
        for top in ys:
            for left in xs:
                if cancel_event is not None and cancel_event.is_set():
                    raise NeuralEdgeCancelled("Neural Edge inference was cancelled")
                batch = np.ascontiguousarray(padded[:, :, top:top + tile, left:left + tile])
                try:
                    feeds = {contract.input_name: batch}
                    outputs = (session.run([contract.output_name], feeds, run_options=run_options)
                               if run_options is not None else session.run([contract.output_name], feeds))
                except NeuralEdgeError:
                    raise
                except Exception as exc:
                    if cancel_event is not None and cancel_event.is_set():
                        raise NeuralEdgeCancelled("Neural Edge inference was cancelled") from None
                    raise NeuralEdgeError(f"ONNX inference failed: {exc}") from exc
                if len(outputs) != 1:
                    raise NeuralEdgeError("The ONNX model returned an unexpected output count")
                prediction = np.asarray(outputs[0], dtype=np.float32)
                if prediction.shape == (1, 1, tile, tile):
                    prediction = prediction[0, 0]
                elif prediction.shape == (1, tile, tile):
                    prediction = prediction[0]
                else:
                    raise NeuralEdgeError(
                        f"Expected output 1x1x{tile}x{tile}, received {prediction.shape}"
                    )
                accumulator[top:top + tile, left:left + tile] += prediction * window
                weights[top:top + tile, left:left + tile] += window
                completed += 1
                if progress is not None:
                    progress(completed, total)
        return (accumulator / np.maximum(weights, 1e-6))[:height, :width]

    def probability(
        self,
        image: ImageArray,
        *,
        model_sha256: str | None = None,
        preview: bool = False,
        cancel_event: Event | None = None,
        progress: ProgressCallback | None = None,
        tile_size: int = 0,
    ) -> tuple[np.ndarray, np.ndarray, NeuralEdgeModelContract]:
        digest = model_sha256 or self._active_model_sha256
        if not digest:
            raise NeuralEdgeError("No validated Neural Edge model is selected")
        installed = self.manager.resolve(digest)
        self._contracts[digest] = installed.contract
        image_digest = hashlib.sha256(memoryview(np.ascontiguousarray(image))).hexdigest()
        if cancel_event is not None and cancel_event.is_set():
            raise NeuralEdgeCancelled("Neural Edge inference was cancelled")
        effective_tile = tile_size or self.tile_size or installed.contract.recommended_tile
        preprocessing = installed.contract.preprocessing_id
        key = f"{image.shape}:{image_digest}:{digest}:{effective_tile}:{preprocessing}"
        with self._lock:
            cached = self._cache.get(key)
            if cached is not None:
                self._cache.move_to_end(key)
                probability, support = cached
                return probability.copy(), support.copy(), installed.contract
        features, support = PREPROCESSORS[preprocessing](image)
        probability = self._infer_probability(
            features, installed, preview=preview, cancel_event=cancel_event, progress=progress,
            tile_size=effective_tile,
        )
        with self._lock:
            size = probability.nbytes + support.nbytes
            if size <= self._cache_bytes:
                self._cache.pop(key, None)
                while self._cache and (
                    len(self._cache) >= self._cache_entries
                    or sum(p.nbytes + s.nbytes for p, s in self._cache.values()) + size > self._cache_bytes
                ):
                    self._cache.popitem(last=False)
                self._cache[key] = (probability.copy(), support.copy())
        return probability, support, installed.contract

    def process(
        self,
        image: ImageArray,
        parameters: NeuralEdgeParameters,
        *,
        model_sha256: str | None = None,
        preview: bool = False,
        cancel_event: Event | None = None,
        progress: ProgressCallback | None = None,
    ) -> ImageArray:
        probability, support, contract = self.probability(
                image,
                model_sha256=model_sha256,
                preview=preview,
                cancel_event=cancel_event,
                progress=progress,
                tile_size=512 if parameters.refinement == "thin-v2" else 0,
            )
        result = compose_rgb_edges(
            image, probability, support, parameters,
            support_threshold=contract.support_threshold,
        )
        if cancel_event is not None and cancel_event.is_set():
            raise NeuralEdgeCancelled("Neural Edge inference was cancelled")
        return result


__all__ = [
    "InstalledNeuralEdgeModel", "NeuralEdgeCancelled", "NeuralEdgeError",
    "NeuralEdgeModelContract", "NeuralEdgeModelManager", "OnnxNeuralEdgeRuntime",
    "POSTPROCESSING_ID", "PREPROCESSING_ID", "PREPROCESSING_RGB_ID", "PREPROCESSING_V2_ID", "PREPROCESSORS",
    "build_rgb", "build_rgb_guidance",
    "build_rgb_guidance_v2",
    "compose_rgb_edges", "sha256_file",
]
