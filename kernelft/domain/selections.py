from __future__ import annotations

from dataclasses import dataclass
import zlib

import numpy as np


@dataclass(frozen=True, slots=True)
class PackedMask:
    """Immutable, compressed binary mask suitable for edit history entries."""

    height: int
    width: int
    data: bytes

    @classmethod
    def from_array(cls, mask: np.ndarray) -> "PackedMask":
        array = np.asarray(mask, dtype=np.bool_)
        if array.ndim != 2 or not array.size:
            raise ValueError("mask must be a non-empty 2D array")
        packed = np.packbits(array.reshape(-1), bitorder="little").tobytes()
        return cls(int(array.shape[0]), int(array.shape[1]), zlib.compress(packed, level=6))

    def to_array(self) -> np.ndarray:
        if self.height < 1 or self.width < 1:
            raise ValueError("mask dimensions must be positive")
        packed = np.frombuffer(zlib.decompress(self.data), dtype=np.uint8)
        expected = self.height * self.width
        unpacked = np.unpackbits(packed, bitorder="little", count=expected)
        if unpacked.size != expected:
            raise ValueError("mask payload does not match its dimensions")
        return unpacked.reshape(self.height, self.width).astype(np.bool_)
