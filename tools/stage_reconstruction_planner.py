"""Stage verified local Qwen3-8B and llama.cpp assets for development/builds."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import zipfile

from kernelft.infrastructure.reconstruction_planner import MODEL_NAME, MODEL_SHA256


RUNTIME_ZIP_SHA256 = "8f0c6ab2a97542fafb85622fba27782d9663f6729c61fedefd45ef7dc8188a20"
ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "kernelft" / "bundled_planner"


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def stage(model: Path, runtime_zip: Path, *, link_model: bool = False) -> Path:
    model = model.resolve(strict=True)
    runtime_zip = runtime_zip.resolve(strict=True)
    if model.stat().st_size != 5_027_783_488 or _hash(model) != MODEL_SHA256:
        raise ValueError("The GGUF does not match the evaluated Qwen3-8B Q4_K_M")
    if _hash(runtime_zip) != RUNTIME_ZIP_SHA256:
        raise ValueError("The llama.cpp archive does not match evaluated b11216")
    DESTINATION.mkdir(parents=True, exist_ok=True)
    target_model = DESTINATION / MODEL_NAME
    if not target_model.exists():
        if link_model:
            os.link(model, target_model)
        else:
            shutil.copyfile(model, target_model)
    if _hash(target_model) != MODEL_SHA256:
        raise ValueError("Staged GGUF failed verification")
    with zipfile.ZipFile(runtime_zip) as archive:
        manifest = {}
        for member in archive.infolist():
            name = member.filename
            if Path(name).name != name:
                raise ValueError("Unexpected archive path")
            if name in {"llama-server.exe", "LICENSE-LLVM-OpenMP"} or name.endswith(".dll"):
                data = archive.read(member)
                (DESTINATION / name).write_bytes(data)
                manifest[name] = hashlib.sha256(data).hexdigest()
    (DESTINATION / "runtime-files.json").write_bytes(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )
    if not (DESTINATION / "llama-server.exe").is_file():
        raise ValueError("llama-server.exe missing from archive")
    return DESTINATION


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--runtime-zip", type=Path, required=True)
    parser.add_argument("--link-model", action="store_true",
                        help="Hardlink the model in this local checkout to avoid a second 5 GB copy")
    arguments = parser.parse_args()
    print(stage(arguments.model, arguments.runtime_zip, link_model=arguments.link_model))
