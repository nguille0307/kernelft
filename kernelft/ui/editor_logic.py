from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def line_points(start: tuple[int, int], end: tuple[int, int]):
    """Yield every integer point on a line, including both endpoints."""
    x0, y0 = start
    x1, y1 = end
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    error = dx + dy
    while True:
        yield x0, y0
        if x0 == x1 and y0 == y1:
            break
        doubled = 2 * error
        if doubled >= dy:
            error += dy
            x0 += sx
        if doubled <= dx:
            error += dx
            y0 += sy


def toroidal_target(
    row: int, column: int, row_delta: int, column_delta: int, size: int,
) -> tuple[int, int]:
    if size < 1:
        raise ValueError("size must be positive")
    return (row + row_delta) % size, (column + column_delta) % size


def identity_matrix(size: int) -> list[list[float]]:
    if size < 1 or size % 2 == 0:
        raise ValueError("kernel size must be positive and odd")
    matrix = [[0.0 for _ in range(size)] for _ in range(size)]
    matrix[size // 2][size // 2] = 1.0
    return matrix


@dataclass(slots=True)
class ZoneDrafts:
    grid_cells: dict[str, set[tuple[int, int]]] = field(default_factory=dict)
    pixel_mask: np.ndarray | None = None

    def reset(self, shape: tuple[int, int]) -> None:
        self.grid_cells.clear()
        self.pixel_mask = np.zeros(shape, dtype=np.bool_)

    def cells(self, size: int) -> set[tuple[int, int]]:
        return self.grid_cells.setdefault(size, set())

    def pixels(self, shape: tuple[int, int]) -> np.ndarray:
        if self.pixel_mask is None or self.pixel_mask.shape != shape:
            self.pixel_mask = np.zeros(shape, dtype=np.bool_)
        return self.pixel_mask


@dataclass(slots=True)
class KernelDrafts:
    matrices: dict[int, list[list[float]]] = field(default_factory=dict)

    def matrix(self, size: int) -> list[list[float]]:
        if size not in self.matrices:
            self.matrices[size] = identity_matrix(size)
        return self.matrices[size]

    def replace(self, size: int, values) -> None:
        matrix = [[float(value) for value in row] for row in values]
        if len(matrix) != size or any(len(row) != size for row in matrix):
            raise ValueError("matrix dimensions do not match kernel size")
        self.matrices[size] = matrix

    def reset(self) -> None:
        self.matrices.clear()
