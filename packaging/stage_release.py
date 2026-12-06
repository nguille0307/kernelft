"""Prepare a privacy-checked release snapshot in an existing clean publication clone."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.generate_architecture_reference import selected_sources

DOCUMENTS = (
    "docs/ARQUITECTURA-1.5.md", "docs/REFERENCIA-FUNCIONES-1.5.md", "docs/RELEASE-1.5.md",
    "docs/INSTALL.md", "docs/NEURAL-EDGE-MODEL.md", "docs/neural-edge-resunet-small-v1-architecture.png",
    "docs/screenshots/editor.png", "docs/screenshots/neural-edge.png", "docs/screenshots/gallery.png",
    "docs/screenshots/docs.png",
)
ROOT_FILES = ("app.py", "README.md", "pyproject.toml", "requirements-dev.txt", "run_windows.bat", ".gitattributes", ".gitignore",
              ".github/workflows/ci.yml")
TEXT_SUFFIXES = {".py", ".json", ".md", ".txt", ".ps1", ".iss", ".spec", ".toml", ".bat", ".qss", ".yml"}


def private_material_kind(content: str) -> str | None:
    """Detect credential shapes and identifying local paths without logging their values."""
    checks = {
        "personal_path": (r"(?:[A-Z]:[/\\]+Users[/\\]+[^/\\\s]+[/\\]|/"
                          r"Users/[^/\s]+/|/" r"home/[^/\s]+/)") ,
        "github_token": r"(?:github_pat_[A-Za-z0-9_]{15,}|gh[pousr]_[A-Za-z0-9]{20,})",
        "service_token": r"sk-[A-Za-z0-9_-]{20,}",
        "aws_access_key": r"(?:AKIA|ASIA)[0-9A-Z]{16}",
        "private_key": r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----",
        "url_credential": r"https?://[^\s/@:]+:[^\s/@]+@",
    }
    for kind, pattern in checks.items():
        if re.search(pattern, content):
            return kind
    return None


def release_files() -> list[str]:
    """Select versioned product assets plus explicitly approved documentation/test helpers."""
    tracked = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "--", "kernelft", "packaging"], text=True).splitlines()
    selected = set(selected_sources()) | set(ROOT_FILES) | set(DOCUMENTS)
    selected.update(name for name in tracked if Path(name).suffix.lower() in
                    TEXT_SUFFIXES | {".png", ".ico", ".onnx", ".npz"}
                    or Path(name).name.startswith("LICENSE") or name.startswith("packaging/THIRD_PARTY/"))
    return sorted(selected)


def source_bytes(relative: str) -> bytes:
    """Use canonical LF text while preserving the exact bytes of pinned inference artifacts."""
    path = ROOT / relative
    content = path.read_bytes()
    pinned = {"kernelft/bundled_instructir/bge-tokenizer.json", "kernelft/bundled_planner/runtime-files.json"}
    text = (path.suffix.lower() in TEXT_SUFFIXES or path.name.startswith("LICENSE")
            or relative.startswith("packaging/THIRD_PARTY/") or relative in ROOT_FILES)
    return content.replace(b"\r\n", b"\n") if text and relative not in pinned else content


def audit(files: list[str]) -> list[dict]:
    """Validate every candidate before copying any file; return a path/hash/size inventory."""
    inventory = []
    problems = []
    for relative in files:
        path = ROOT / relative
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            problems.append(f"{relative}: invalid source")
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or path.name.startswith("LICENSE") or relative.startswith("packaging/THIRD_PARTY/"):
            kind = private_material_kind(path.read_text(encoding="utf-8", errors="replace"))
            if kind:
                problems.append(f"{relative}: {kind}")
        content = source_bytes(relative)
        inventory.append({"file": relative, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
    if problems:
        raise RuntimeError("Release audit failed (values redacted): " + "; ".join(problems))
    return inventory


def stage(target: Path) -> None:
    """Replace only an explicitly selected clean publication tree under build/."""
    target = target.resolve()
    if not target.is_relative_to((ROOT / "build").resolve()) or not (target / ".git").is_dir():
        raise RuntimeError("Expected an existing publication clone beneath build/")
    if subprocess.check_output(["git", "-C", str(target), "status", "--porcelain", "--untracked-files=all"]):
        raise RuntimeError("Publication clone must be clean before staging")
    origin = subprocess.check_output(["git", "-C", str(target), "remote", "get-url", "origin"], text=True).strip()
    if origin != "https://github.com/nguille0307/kernelft.git":
        raise RuntimeError("Unexpected publication repository")
    files = release_files()
    inventory = audit(files)
    subprocess.run(["git", "-C", str(target), "rm", "-r", "-f", "--ignore-unmatch", "--", "."], check=True, stdout=subprocess.DEVNULL)
    for relative in files:
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source_bytes(relative))
    (target / "RELEASE-INVENTORY.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print(f"Staged and audited {len(inventory)} source/resource/documentation files. Private labs and backups excluded.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path)
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    if args.audit_only:
        print("Audited files:", len(audit(release_files())))
    elif args.target is not None:
        stage(args.target)
    else:
        parser.error("--target or --audit-only is required")
