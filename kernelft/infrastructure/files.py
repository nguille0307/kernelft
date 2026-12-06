"""Shared file primitives: content hashing, atomic writes and Unicode-safe image decoding.

The SHA-256 helper was previously copied in four modules (gallery, Neural Edge, InstructIR,
planner); the gallery's atomic write and image reads also live here now. One implementation
means one place to get right.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile

import cv2
import numpy as np

# Decoders refuse images above this many pixels (set in kernelft/__init__.py before
# OpenCV loads). 120 MP covers 108 MP phone sensors; a 400 MP PNG "bomb" of ~1 MB would
# otherwise allocate >1 GB before any check could run.
MAX_IMAGE_PIXELS = 120_000_000

_BLOCK = 4 * 1024 * 1024


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(_BLOCK), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_write_bytes(path: Path, content: bytes, *, prefix: str = ".kernelft-", replace: bool = True) -> None:
    """Write next to the target, fsync, then rename. A failure leaves the target untouched.

    replace=False refuses to overwrite an existing file (exclusive rename on Windows,
    hard link elsewhere), so two exports can never silently clobber each other.
    """
    path = Path(path)
    descriptor, name = tempfile.mkstemp(prefix=prefix, suffix=".tmp", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        if replace:
            os.replace(temporary, path)
        elif os.name == "nt":
            os.rename(temporary, path)          # exclusive on Windows, also on FAT/exFAT
        else:
            os.link(temporary, path)            # fails with FileExistsError if present
            temporary.unlink()
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def read_image(path: Path) -> np.ndarray | None:
    """Decode a BGR image from any path, including non-ASCII ones on Windows.

    cv2.imread passes a narrow string to fopen on Windows and fails for paths such as
    a folder named 'Imágenes' or a user named 'José'. Reading bytes in Python and decoding in memory
    avoids that. Returns None for unreadable or over-limit images.

    ASCII paths keep using cv2.imread: differential testing showed it recovers partial pixels
    from truncated JPEGs where imdecode returns nothing, and that behaviour is preserved.
    """
    text = str(path)
    if text.isascii():
        try:
            return cv2.imread(text, cv2.IMREAD_COLOR)
        except cv2.error:
            return None
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
    except (OSError, ValueError):
        return None
    if not data.size:
        return None
    try:
        return cv2.imdecode(data, cv2.IMREAD_COLOR)
    except cv2.error:
        return None
