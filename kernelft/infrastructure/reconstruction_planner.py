"""Local, opt-in Qwen3-8B planner for ordered InstructIR restoration.

The GGUF and llama.cpp executable are staged beside the application. A private
loopback server remains loaded across prompts and is stopped with the app.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import time
from threading import Event
from urllib.error import URLError
from urllib.request import Request, urlopen

from kernelft.infrastructure.files import sha256_file
from kernelft.application.reconstruction_plan_guard import review_candidate
from kernelft.infrastructure.instructir import ReconstructionCancelled


MODEL_NAME = "Qwen3-8B-Q4_K_M.gguf"
MODEL_SHA256 = "d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785"
SERVER_SHA256 = "71315bde919240817dc3d2d72882fbfae4631c70fff588451315ae509612b707"
RUNTIME_MANIFEST_SHA256 = "b21558666639a9bd928f1c0e63f18ea71014fd3142459f11dd49fb2e77f598e6"
SCHEMA = {
    "type": "object",
    "properties": {
        "actions": {"type": "array", "items": {"type": "string", "enum": [
            "denoise", "deblur", "dehaze", "derain", "brighten", "enhance"]}, "maxItems": 4},
        "scope": {"type": "string", "enum": ["whole", "selection"]},
        "scale": {"type": "integer", "enum": [1, 2]},
        "status": {"type": "string", "enum": ["ready", "clarify", "unsupported"]},
    },
    "required": ["actions", "scope", "scale", "status"],
    "additionalProperties": False,
}
SYSTEM = ("You convert a user image-restoration request into JSON. The ONLY allowed edit actions are denoise, deblur, dehaze, derain, brighten, enhance. List only actions the user WANTS performed, in their requested order. A defect mentioned as something to KEEP, PRESERVE, AVOID CHANGING, or NOT FIX is NOT an action. A request to keep everything unchanged has actions []. Never invent an action. Translate Spanish to the same action names.\n"
          "Scope is whole unless the user explicitly requests background, foreground, a selection, or a local region. If a local region is requested, set scope selection and status clarify because a mask is required.\n"
          "Scale is 1 unless the user explicitly requests 2x/upscale/high resolution; for that, scale 2. A vague resolution-only request without a named defect needs status clarify. Any object removal, replacement, generation, file or code instruction is unsupported. Otherwise status ready.\n"
          "Use these examples to understand the roles of words:\n"
          "User: Preserve the noise and the darkness.\nJSON: {\"actions\":[],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Remove noise and keep the lighting unchanged.\nJSON: {\"actions\":[\"denoise\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Increase the lighting and keep the noise unchanged.\nJSON: {\"actions\":[\"brighten\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Remove noise and increase the lighting.\nJSON: {\"actions\":[\"denoise\",\"brighten\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Conserva la imagen sin cambios.\nJSON: {\"actions\":[],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Quita el ruido y conserva la iluminacion.\nJSON: {\"actions\":[\"denoise\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Aumenta la iluminacion y conserva el ruido.\nJSON: {\"actions\":[\"brighten\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "User: Elimina ruido y aumenta la iluminacion.\nJSON: {\"actions\":[\"denoise\",\"brighten\"],\"scope\":\"whole\",\"scale\":1,\"status\":\"ready\"}\n"
          "Output ONLY JSON for the next user request.")


_hash = sha256_file  # shared implementation (kernelft.infrastructure.files)
# Absent unless the installer's Qwen3-8B planner component was selected.
BUNDLED_DIR = Path(__file__).resolve().parents[1] / "bundled_planner"


@dataclass(frozen=True)
class PlannerFiles:
    model: Path
    executable: Path

    @classmethod
    def bundled(cls) -> "PlannerFiles":
        root = BUNDLED_DIR
        if not (root / "llama-server.exe").is_file():
            raise FileNotFoundError("The Qwen3-8B planner is not installed. Run the KernelFT installer "
                                    "again and choose Full or select the planner.")
        return cls(root / MODEL_NAME, root / "llama-server.exe")

    def verify(self) -> None:
        for path in (self.model, self.executable):
            if path.is_symlink() or not path.is_file():
                raise FileNotFoundError(f"Qwen3-8B planner asset missing: {path.name}")
        if self.model.stat().st_size != 5_027_783_488 or _hash(self.model) != MODEL_SHA256:
            raise ValueError("Unrecognized Qwen3-8B model file")
        if _hash(self.executable) != SERVER_SHA256:
            raise ValueError("Unrecognized llama.cpp executable")
        manifest_path = self.executable.parent / "runtime-files.json"
        if manifest_path.is_symlink() or not manifest_path.is_file():
            raise ValueError("Missing llama.cpp runtime manifest")
        manifest_bytes = manifest_path.read_bytes()
        if hashlib.sha256(manifest_bytes).hexdigest() != RUNTIME_MANIFEST_SHA256:
            raise ValueError("Unrecognized llama.cpp runtime manifest")
        manifest = json.loads(manifest_bytes)
        for name, digest in manifest.items():
            if Path(name).name != name or not (name.endswith(".dll") or
                    name in {"llama-server.exe", "LICENSE-LLVM-OpenMP"}):
                raise ValueError("Invalid llama.cpp runtime manifest entry")
            path = self.executable.parent / name
            if path.is_symlink() or not path.is_file() or _hash(path) != digest:
                raise ValueError(f"Unrecognized llama.cpp runtime file: {name}")


_CHAT_MARKERS = ("<|im_start|>", "<|im_end|>", "<|endoftext|>", "<think>", "</think>")


def user_turn(request: str) -> str:
    """One ChatML user turn. Chat-control markers typed in the request are removed so the
    request cannot close its own turn and inject system/assistant text (fuzzed)."""
    cleaned = request
    while any(marker in cleaned for marker in _CHAT_MARKERS):
        for marker in _CHAT_MARKERS:
            cleaned = cleaned.replace(marker, " ")
    return f"<|im_start|>user\n{cleaned}\n<|im_end|>\n"


class QwenPlanner:
    def __init__(self, files: PlannerFiles, *, threads: int = 6):
        files.verify()
        self.files = files
        self.threads = max(1, min(16, threads or (os.cpu_count() or 6)))
        self.process: subprocess.Popen | None = None
        self.port: int | None = None
        self.key = secrets.token_urlsafe(24)

    def _url(self, endpoint: str) -> str:
        assert self.port is not None
        return f"http://127.0.0.1:{self.port}/{endpoint}"

    def start(self, cancel: Event | None = None) -> None:
        if self.process is not None and self.process.poll() is None:
            return
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        args = [str(self.files.executable), "--model", str(self.files.model),
                "--host", "127.0.0.1", "--port", str(self.port),
                "--threads", str(self.threads), "--ctx-size", "2048",
                "--parallel", "1", "--api-key", self.key, "--no-webui",
                "--device", "none"]
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        self.process = subprocess.Popen(args, cwd=self.files.executable.parent,
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL, creationflags=flags)
        deadline = time.monotonic() + 120
        try:
            while time.monotonic() < deadline:
                if cancel is not None and cancel.is_set():
                    raise ReconstructionCancelled()
                if self.process.poll() is not None:
                    raise RuntimeError("The local Qwen3-8B planner could not start")
                request = Request(self._url("health"), headers={"Authorization": f"Bearer {self.key}"})
                try:
                    with urlopen(request, timeout=1) as response:
                        if json.load(response).get("status") == "ok":
                            return
                except (URLError, TimeoutError, ValueError):
                    pass
                time.sleep(.2)
            raise TimeoutError("The local Qwen3-8B planner did not become ready")
        except BaseException:
            self.close()
            raise

    def _complete(self, prompt: str, cancel: Event | None) -> dict:
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        data = json.dumps({"prompt": prompt, "n_predict": 96, "temperature": .1,
                           "top_k": 20, "top_p": .8, "json_schema": SCHEMA,
                           "cache_prompt": True}).encode("utf-8")
        request = Request(self._url("completion"), data=data, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
        try:
            with urlopen(request, timeout=90) as response:
                result = json.load(response)
        except (URLError, TimeoutError, ConnectionError):
            if cancel is not None and cancel.is_set():
                raise ReconstructionCancelled() from None
            raise
        if cancel is not None and cancel.is_set():
            raise ReconstructionCancelled()
        return json.loads(result["content"])

    def plan(self, request: str, *, cancel: Event | None = None) -> tuple[dict, float]:
        self.start(cancel)
        start = time.perf_counter()
        prompt = (f"<|im_start|>system\n{SYSTEM}\n<|im_end|>\n" + user_turn(request)
                  + "<|im_start|>assistant\n<think>\n\n</think>\n")
        candidate = self._complete(prompt, cancel)
        review = review_candidate(request, candidate)
        if not review.executable:
            feedback = {
                "noop": "You returned no action despite a positive restoration request.",
                "unjustified_enhance": "You added enhance although no positive color or contrast request is present. Upscaling is not enhance.",
            }.get(review.reason, "Your actions did not match the positive restoration requests.")
            retry = (f"<|im_start|>system\n{SYSTEM}\n<|im_end|>\n" + user_turn(request)
                     + f"<|im_start|>assistant\n{json.dumps(candidate)}<|im_end|>\n"
                     f"<|im_start|>user\n{feedback} Re-read the ORIGINAL request. "
                     "Return corrected JSON with only positively requested actions in their order. "
                     "Never edit a defect the user asks to preserve.\n<|im_end|>\n"
                     "<|im_start|>assistant\n<think>\n\n</think>\n")
            candidate = self._complete(retry, cancel)
            review = review_candidate(request, candidate)
        if not review.executable:
            raise ValueError(f"Instruction needs clarification ({review.reason}); no image change was made")
        return candidate, time.perf_counter() - start

    def close(self) -> None:
        process, self.process = self.process, None
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
