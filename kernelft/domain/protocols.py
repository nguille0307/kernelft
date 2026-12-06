from __future__ import annotations

from pathlib import Path
from typing import Mapping, Protocol

import numpy as np
from numpy.typing import NDArray

from .filters import FilterSpec, FilterValue
from .models import AppSettings, GalleryItem, GalleryPage, GalleryQuery, ImageFormat
from .selections import PackedMask

ImageArray = NDArray[np.uint8]


class ImageProcessor(Protocol):
    @property
    def filter_specs(self) -> tuple[FilterSpec, ...]: ...

    @property
    def filter_names(self) -> tuple[str, ...]: ...

    def read(self, path: Path) -> ImageArray: ...
    def apply_filter(
        self, image: ImageArray, name: str,
        parameters: Mapping[str, FilterValue] | None = None,
    ) -> ImageArray: ...
    def apply_filter_to_cells(
        self, image: ImageArray, cells: frozenset[tuple[int, int]], grid_size: int, name: str,
        parameters: Mapping[str, FilterValue] | None = None,
    ) -> ImageArray: ...
    def apply_filter_to_mask(
        self, image: ImageArray, mask: PackedMask, name: str,
        parameters: Mapping[str, FilterValue] | None = None,
    ) -> ImageArray: ...
    def apply_tone(
        self, image: ImageArray, red: float, green: float, blue: float,
        brightness: float, contrast: float
    ) -> ImageArray: ...
    def apply_kernel(
        self, image: ImageArray, kernel: tuple[tuple[float, ...], ...], intensity: float,
        red: float, green: float, blue: float, brightness: float, contrast: float
    ) -> ImageArray: ...


class GalleryRepository(Protocol):
    def delete_trashed(self, item_id: str) -> None: ...
    def set_trashed(self, item_id: str, trashed: bool) -> GalleryItem: ...
    def is_trashed(self, item_id: str) -> bool: ...
    def add(self, item: GalleryItem) -> GalleryItem: ...
    def get(self, item_id: str) -> GalleryItem | None: ...
    def find_by_checksum(self, checksum: str) -> GalleryItem | None: ...
    def query(self, query: GalleryQuery) -> GalleryPage: ...
    def update_metadata(
        self, item_id: str, *, display_name: str | None = None,
        display_date=None, image_format: ImageFormat | None = None,
        file_path: Path | None = None, checksum: str | None = None,
    ) -> GalleryItem: ...


class SettingsRepository(Protocol):
    def load(self) -> AppSettings: ...
    def save(self, settings: AppSettings) -> None: ...
