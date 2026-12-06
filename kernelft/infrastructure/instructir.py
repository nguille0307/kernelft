"""Bundled, pinned InstructIR-7D CPU inference; no network or model download."""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from threading import Event
import time

import numpy as np

from kernelft.infrastructure.files import sha256_file
from .instructir_wordpiece import BertWordPiece
from .inference_stop import InferenceStop


ARTIFACTS = {
    "instructir-dynamic.onnx": "d55489f324659e32d30a274491de8a6cd4ed06ad5dff9d4a2662c15c043001a2",
    "bge-micro.onnx": "9f705befe60d00ca3d8d14c9dd61a3ecfca9f1920a39fbc4a5b056c0ccd977d4",
    "bge-tokenizer.json": "cb374d6bc042c22455946f4e09a89d29882a199fdaf8fb25be00dc8b8857a448",
    "instructir-7d-lm-head.npz": "f3f0cdea271a191248eb4548a7033455f2ccfad05cf17f2ced18c8d57ef73dbe",
}
MAX_PIXELS = 2_073_600
TOKEN_LIMITS = frozenset({100, 200, 300, 400})


class ReconstructionCancelled(Exception):
    """The result was discarded after a user cancellation."""


_sha256 = sha256_file  # shared implementation (kernelft.infrastructure.files)
# Absent after an installation without the Neural Reconstruction component.
BUNDLED_DIR = Path(__file__).resolve().parents[1] / "bundled_instructir"


@dataclass(frozen=True, slots=True)
class InstructIRFiles:
    visual: Path
    language: Path
    tokenizer: Path
    head: Path

    @classmethod
    def bundled(cls) -> "InstructIRFiles":
        directory = BUNDLED_DIR
        if not (directory / "bge-tokenizer.json").is_file():
            raise FileNotFoundError("Neural Reconstruction is not installed. Run the KernelFT installer "
                                    "again and select Neural Reconstruction.")
        return cls.from_directory(directory)

    @classmethod
    def from_directory(cls, directory: Path) -> "InstructIRFiles":
        root = directory.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Select a directory containing the InstructIR model files")
        visual = root / "instructir-dynamic.onnx"
        if not visual.is_file():
            # Accept the existing research export layout during 1.5 development.
            visual = root / "dynamic-probe" / "instructir-dynamic.onnx"
        return cls(visual, root / "bge-micro.onnx", root / "bge-tokenizer.json",
                   root / "instructir-7d-lm-head.npz")

    def verify(self) -> None:
        for path in (self.visual, self.language, self.tokenizer, self.head):
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Missing or linked model file: {path.name}")
            if _sha256(path) != ARTIFACTS[path.name]:
                raise ValueError(f"Unrecognized model file: {path.name}")


class InstructIRRuntime:
    """The Space's BGE → trained projection → visual decoder, on CPU FP32."""

    def __init__(self, files: InstructIRFiles, *, threads: int = 6):
        if threads == 0:  # KernelFT's default performance setting is automatic.
            threads = min(6, os.cpu_count() or 6)
        if threads < 1:
            raise ValueError("threads must be positive or automatic")
        threads = min(threads, 16)
        files.verify()
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.inter_op_num_threads = 1
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        options.log_severity_level = 3
        # ORT's CPU arena retains large dynamic-image buffers across runs.
        # Keep the sessions and memory pattern warm without retaining that arena.
        options.enable_cpu_mem_arena = False
        self.language = ort.InferenceSession(str(files.language), options,
                                              providers=["CPUExecutionProvider"])
        self.visual = ort.InferenceSession(str(files.visual), options,
                                            providers=["CPUExecutionProvider"])
        self.tokenizer = BertWordPiece(files.tokenizer)
        with np.load(files.head, allow_pickle=False) as head:
            self.weight = head["weight"].copy()
            self.bias = head["bias"].copy()
        if self.weight.shape != (256, 384) or self.bias.shape != (256,):
            raise ValueError("Invalid trained language projection")
        if {item.name for item in self.visual.get_inputs()} != {"image", "text"}:
            raise ValueError("Unexpected InstructIR visual graph inputs")
        self.files = files

    def token_ids(self, prompt: str, token_limit: int = 200) -> np.ndarray:
        if token_limit not in TOKEN_LIMITS:
            raise ValueError("Instruction token limit must be 100, 200, 300 or 400")
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 4096:
            raise ValueError("Enter an instruction of at most 4096 characters")
        token_ids = self.tokenizer.encode(prompt)
        if len(token_ids) > token_limit:
            raise ValueError(f"Instruction uses more than {token_limit} tokens; shorten it or change Settings")
        return np.asarray([token_ids], dtype=np.int64)

    @staticmethod
    def _run(session, feed: dict, cancel: Event | None):
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        options = cancel.run_options() if isinstance(cancel, InferenceStop) else None
        try:
            return session.run(None, feed, run_options=options) if options is not None else session.run(None, feed)
        except Exception:
            if cancel is not None and cancel.is_set():
                raise ReconstructionCancelled() from None
            raise

    def embed(self, prompt: str, *, token_limit: int = 200,
              cancel: Event | None = None) -> np.ndarray:
        ids = self.token_ids(prompt, token_limit)
        mask = np.ones_like(ids, dtype=np.int64)
        feed = {"input_ids": ids, "attention_mask": mask,
                "token_type_ids": np.zeros_like(ids, dtype=np.int64)}
        tokens = self._run(self.language, {
            item.name: feed[item.name] for item in self.language.get_inputs()
        }, cancel)[0]
        pooled = (tokens * mask[:, :, None]).sum(axis=1) / np.maximum(mask.sum(axis=1, keepdims=True), 1)
        pooled = pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)
        projected = pooled @ self.weight.T + self.bias
        projected = projected / np.maximum(np.linalg.norm(projected, axis=1, keepdims=True), 1e-12)
        return np.ascontiguousarray(projected.astype(np.float32))

    def restore(self, bgr: np.ndarray, prompt: str, *, cancel: Event | None = None,
                token_limit: int = 200
                ) -> tuple[np.ndarray, dict[str, float]]:
        if (bgr.dtype != np.uint8 or bgr.ndim != 3 or bgr.shape[2] != 3
                or min(bgr.shape[:2]) < 16):
            raise ValueError("Input must be a uint8 BGR image of at least 16×16")
        if bgr.shape[0] * bgr.shape[1] > MAX_PIXELS:
            raise ValueError("Image exceeds the current 2 MP full-frame CPU limit")
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        start = time.perf_counter()
        text = self.embed(prompt, token_limit=token_limit, cancel=cancel)
        text_s = time.perf_counter() - start
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        image = np.ascontiguousarray(bgr[:, :, ::-1].transpose(2, 0, 1)[None],
                                     dtype=np.float32) / 255.0
        start = time.perf_counter()
        output = self._run(self.visual, {"image": image, "text": text}, cancel)[0]
        visual_s = time.perf_counter() - start
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        if output.shape != image.shape or not np.isfinite(output).all():
            raise ValueError("InstructIR returned an invalid image")
        rgb = np.rint(np.clip(output[0].transpose(1, 2, 0), 0, 1) * 255).astype(np.uint8)
        return np.ascontiguousarray(rgb[:, :, ::-1]), {
            "text_s": text_s, "visual_s": visual_s, "network_total_s": text_s + visual_s,
        }
