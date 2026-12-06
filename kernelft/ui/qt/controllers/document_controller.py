"""Minimal Qt adapter over the shared KernelFT document and operations."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from kernelft.application.document import ImageDocument
from kernelft.domain.adjustments import (
    KERNEL_PARAMETER_SPECS, KERNEL_PARAMETER_SPEC_BY_KEY,
    TONE_SPECS, TONE_SPEC_BY_KEY,
)
from kernelft.domain.filters import FILTER_SPEC_BY_NAME, FilterSpec, FilterValue
from kernelft.domain.filter_catalog import (
    FILTERS_REQUIRING_VISIBLE_PARAMETERS, grouped_filter_specs, grouped_names,
)
from kernelft.domain.models import FilterSettings
from kernelft.domain.kernels import KERNEL_PRESETS
from kernelft.domain.operations import (
    CompositeOperation,
    EditOperation,
    KernelOperation,
    MaskFilterOperation,
    ZoneFilterOperation,
    FilterOperation,
    ToneOperation,
    freeze_filter_parameters,
)
from kernelft.domain.protocols import ImageArray, ImageProcessor
from kernelft.ui.editor_logic import KernelDrafts, ZoneDrafts, line_points
from kernelft.domain.selections import PackedMask


class QtDocumentController:
    """Own one shared document and UI drafts; processing stays in the core."""

    def __init__(
        self,
        processor: ImageProcessor,
        *,
        custom_grid_default: int = 10,
        custom_grid_maximum: int = 48,
    ) -> None:
        self.processor = processor
        self.custom_grid_maximum = 48
        self.custom_grid_default = 10
        self.configure_zone_policy(custom_grid_maximum, custom_grid_default)
        self.document: ImageDocument | None = None
        self.filter_specs: tuple[FilterSpec, ...] = grouped_filter_specs(tuple(
            getattr(processor, "filter_specs", ())
        ))
        first_filter = self.filter_specs[0].name if self.filter_specs else ""
        self._selected_filters = {"editor": first_filter, "zone": first_filter}
        self._enabled_filters = {
            mode: tuple(spec.name for spec in self.filter_specs)
            for mode in ("editor", "zone")
        }
        self._enabled_presets = grouped_names("kernel")
        self._parameter_visibility = {mode: True for mode in ("editor", "zone", "kernel")}
        self.filter_values: dict[str, dict[str, FilterValue]] = {
            spec.name: dict(spec.defaults) for spec in self.filter_specs
        }
        self.tone_values = {
            spec.key: float(spec.default) for spec in TONE_SPECS
        }
        self.main_filter_dirty = False
        self.tone_dirty = False
        self.kernel_values = {
            spec.key: float(spec.default) for spec in KERNEL_PARAMETER_SPECS
        }
        self.kernel_drafts = KernelDrafts()
        self.kernel_size = 3
        self.selected_kernel_cell = (1, 1)
        self.selected_preset = "Identity"
        self.kernel_dirty = {3: False, 5: False, 7: False}
        self.active_mode = "editor"
        self.zone_mode = "3"
        self.custom_grid_size = self.custom_grid_default
        self.zone_drafts = ZoneDrafts()
        self.zone_dirty: dict[str, bool] = {}
        self._stroke_add = True
        self._stroke_previous: tuple[int, int] | None = None

    def read_path(self, path: Path) -> ImageArray:
        """Delegate decoding unchanged; safe to execute in a UI worker."""
        return self.processor.read(path)

    def accept_loaded(self, path: Path, image: ImageArray) -> ImageDocument:
        """Install one shared ImageDocument on the UI thread."""
        self.document = ImageDocument(image, self.processor, path)
        self.main_filter_dirty = False
        self.reset_tone()
        self.kernel_drafts = KernelDrafts()
        self.kernel_size = 3
        self.selected_kernel_cell = (1, 1)
        self.kernel_dirty = {3: False, 5: False, 7: False}
        self.active_mode = "editor"
        self.zone_mode = "3"
        self.custom_grid_size = self.custom_grid_default
        self.zone_drafts = ZoneDrafts()
        self.zone_dirty = {}
        self._stroke_add = True
        self._stroke_previous = None
        self.zone_drafts.reset(tuple(int(value) for value in image.shape[:2]))
        return self.document

    @property
    def selected_filter(self) -> str:
        return self._selected_filters["zone" if self.active_mode == "zone" else "editor"]

    def selected_filter_for(self, mode: str) -> str:
        return self._selected_filters[mode]

    def enabled_filter_specs(self, mode: str) -> tuple[FilterSpec, ...]:
        enabled = set(self._enabled_filters[mode])
        return tuple(spec for spec in self.filter_specs if spec.name in enabled)

    @property
    def enabled_kernel_presets(self) -> tuple[str, ...]:
        return self._enabled_presets

    def parameters_visible(self, mode: str) -> bool:
        return self._parameter_visibility[mode]

    def configure_filter_visibility(self, settings: FilterSettings) -> None:
        self._parameter_visibility = {
            mode: settings.parameters_visible(mode) for mode in ("editor", "zone", "kernel")
        }
        for mode in ("editor", "zone"):
            disabled = set(settings.disabled(mode))
            if not self._parameter_visibility[mode]:
                disabled.update(FILTERS_REQUIRING_VISIBLE_PARAMETERS)
            enabled = tuple(spec.name for spec in self.filter_specs if spec.name not in disabled)
            previous = self._selected_filters[mode]
            self._enabled_filters[mode] = enabled
            if previous not in enabled:
                self._selected_filters[mode] = enabled[0] if enabled else ""
                if mode == "editor":
                    self.main_filter_dirty = False
                else:
                    self.zone_dirty = {key: False for key in self.zone_dirty}
        self._enabled_presets = tuple(
            name for name in grouped_names("kernel")
            if name not in settings.disabled_kernel
        )

    def load_path(self, path: Path) -> ImageDocument:
        """Synchronous seam for tests and non-interactive composition."""
        return self.accept_loaded(path, self.read_path(path))

    def set_filter(self, name: str) -> None:
        mode = "zone" if self.active_mode == "zone" else "editor"
        if name not in self._enabled_filters[mode] or name not in self.filter_values:
            raise ValueError(f"Unknown filter: {name}")
        if name == self.selected_filter:
            return
        self._selected_filters[mode] = name
        if mode == "editor":
            self.main_filter_dirty = True
        else:
            self._mark_nonempty_zones_dirty()

    def set_filter_parameter(self, key: str, value: object) -> FilterValue:
        if not self.selected_filter:
            raise ValueError("No filters are available")
        spec = FILTER_SPEC_BY_NAME[self.selected_filter]
        candidate = dict(self.filter_values[self.selected_filter])
        candidate[key] = value  # type: ignore[assignment]
        normalized = spec.normalize(candidate)
        result = normalized[key]
        if normalized != self.filter_values[self.selected_filter]:
            self.filter_values[self.selected_filter] = normalized
            if self.active_mode == "zone":
                self._mark_nonempty_zones_dirty()
            else:
                self.main_filter_dirty = True
        return result

    def reset_filter_parameters(self) -> dict[str, FilterValue]:
        if not self.selected_filter:
            raise ValueError("No filters are available")
        values = dict(FILTER_SPEC_BY_NAME[self.selected_filter].defaults)
        self.filter_values[self.selected_filter] = values
        if self.active_mode == "zone":
            self._mark_nonempty_zones_dirty()
        else:
            self.main_filter_dirty = True
        return values

    def filter_operation(self) -> FilterOperation:
        mode = "zone" if self.active_mode == "zone" else "editor"
        if not self.selected_filter or self.selected_filter not in self._enabled_filters[mode]:
            raise ValueError("No filters are available")
        normalized = FILTER_SPEC_BY_NAME[self.selected_filter].normalize(
            self.filter_values[self.selected_filter]
        )
        return FilterOperation(
            self.selected_filter,
            freeze_filter_parameters(normalized),
        )

    def set_tone_value(self, key: str, value: object) -> float:
        try:
            spec = TONE_SPEC_BY_KEY[key]
        except KeyError as exc:
            raise ValueError(f"Unknown RGB/tone parameter: {key}") from exc
        normalized = spec.normalize(value)
        self.tone_values[key] = normalized
        self.tone_dirty = not self.tone_operation().is_identity
        return normalized

    def seed_tone_values(self, values: dict[str, object]) -> None:
        """Load retained UI values without creating a new tone draft."""
        normalized: dict[str, float] = {}
        for spec in TONE_SPECS:
            value = values.get(spec.key, spec.default)
            normalized[spec.key] = float(spec.normalize(value))
        self.tone_values.update(normalized)
        self.tone_dirty = False

    def tone_operation(self) -> ToneOperation:
        return ToneOperation(
            red=self.tone_values["Red"],
            green=self.tone_values["Green"],
            blue=self.tone_values["Blue"],
            brightness=self.tone_values["Brightness"],
            contrast=self.tone_values["Contrast"],
        )

    def reset_tone(self) -> None:
        for spec in TONE_SPECS:
            self.tone_values[spec.key] = float(spec.default)
        self.tone_dirty = False

    def set_active_mode(self, mode: str) -> None:
        if mode not in {"editor", "zone", "kernel"}:
            raise ValueError(f"Unknown editor mode: {mode}")
        self.active_mode = mode

    def _zone_key(self) -> str:
        if self.zone_mode == "pixel":
            return "pixel"
        if self.zone_mode == "custom":
            return f"custom:{self.custom_grid_size}"
        return f"grid:{int(self.zone_mode)}"

    def _zone_size(self) -> int:
        return self.custom_grid_size if self.zone_mode == "custom" else int(self.zone_mode)

    @property
    def zone_grid_size(self) -> int:
        return self._zone_size()

    def zone_cells(self) -> set[tuple[int, int]]:
        return self.zone_drafts.cells(self._zone_key())

    def zone_mask(self) -> np.ndarray:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        return self.zone_drafts.pixels(tuple(int(value) for value in self.document.current.shape[:2]))

    def zone_selection_count(self) -> int:
        if self.zone_mode == "pixel":
            return int(self.zone_mask().sum()) if self.document is not None else 0
        return len(self.zone_cells())

    def zone_has_selection(self) -> bool:
        return self.zone_selection_count() > 0

    def set_zone_mode(self, mode: str) -> str:
        if mode not in {"3", "5", "7", "9", "custom", "pixel"}:
            raise ValueError("unsupported zone mode")
        self.zone_mode = mode
        self._stroke_previous = None
        return self.zone_mode

    def set_custom_grid_size(self, value: object) -> int:
        try:
            size = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Custom grid must be an integer from 2 to {self.custom_grid_maximum}."
            ) from exc
        if not 2 <= size <= self.custom_grid_maximum:
            raise ValueError(
                f"Custom grid must be an integer from 2 to {self.custom_grid_maximum}."
            )
        self.custom_grid_size = size
        self.zone_mode = "custom"
        self._stroke_previous = None
        return size

    def configure_zone_policy(self, maximum: object, default: object | None = None) -> None:
        """Update future grid validation without clipping an active larger draft."""
        try:
            normalized_maximum = int(maximum)
            normalized_default = int(default if default is not None else self.custom_grid_default)
        except (TypeError, ValueError) as exc:
            raise ValueError("Zone grid settings must be integers.") from exc
        if not 48 <= normalized_maximum <= 99:
            raise ValueError("Custom grid maximum must be from 48 to 99.")
        if not 2 <= normalized_default <= normalized_maximum:
            raise ValueError("Default custom grid must be from 2 to the configured maximum.")
        self.custom_grid_maximum = normalized_maximum
        self.custom_grid_default = normalized_default

    def _mark_nonempty_zones_dirty(self) -> None:
        for key, cells in self.zone_drafts.grid_cells.items():
            if cells:
                self.zone_dirty[key] = True
        if self.zone_drafts.pixel_mask is not None and self.zone_drafts.pixel_mask.any():
            self.zone_dirty["pixel"] = True

    def clear_zone_selection(self) -> bool:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        if self.zone_mode == "pixel":
            mask = self.zone_mask()
            changed = bool(mask.any())
            mask.fill(False)
        else:
            cells = self.zone_cells()
            changed = bool(cells)
            cells.clear()
        if changed:
            self.zone_dirty[self._zone_key()] = True
        return changed

    def select_all_zones(self) -> bool:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        if self.zone_mode == "pixel":
            mask = self.zone_mask()
            changed = not bool(mask.all())
            mask.fill(True)
        else:
            size = self._zone_size()
            cells = self.zone_cells()
            target = {(row, column) for row in range(size) for column in range(size)}
            changed = cells != target
            cells.clear()
            cells.update(target)
        if changed:
            self.zone_dirty[self._zone_key()] = True
        return changed

    def invert_zone_selection(self) -> bool:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        if self.zone_mode == "pixel":
            mask = self.zone_mask()
            np.logical_not(mask, out=mask)
        else:
            size = self._zone_size()
            self.zone_cells().symmetric_difference_update(
                (row, column) for row in range(size) for column in range(size)
            )
        self.zone_dirty[self._zone_key()] = True
        return True

    def _source_cell(self, point: tuple[int, int]) -> tuple[int, int]:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        x, y = point
        height, width = self.document.current.shape[:2]
        size = self._zone_size()
        x = min(width - 1, max(0, int(x)))
        y = min(height - 1, max(0, int(y)))
        return min(size - 1, y * size // height), min(size - 1, x * size // width)

    def _zone_selected_at(self, point: tuple[int, int]) -> bool:
        if self.zone_mode == "pixel":
            x, y = point
            return bool(self.zone_mask()[y, x])
        return self._source_cell(point) in self.zone_cells()

    def _paint_zone_line(self, start: tuple[int, int], end: tuple[int, int]) -> bool:
        changed = False
        if self.zone_mode == "pixel":
            mask = self.zone_mask()
            height, width = mask.shape
            for x, y in line_points(start, end):
                if 0 <= x < width and 0 <= y < height and bool(mask[y, x]) != self._stroke_add:
                    mask[y, x] = self._stroke_add
                    changed = True
        else:
            cells = self.zone_cells()
            for point in line_points(start, end):
                cell = self._source_cell(point)
                if self._stroke_add and cell not in cells:
                    cells.add(cell)
                    changed = True
                elif not self._stroke_add and cell in cells:
                    cells.remove(cell)
                    changed = True
        if changed:
            self.zone_dirty[self._zone_key()] = True
        return changed

    def handle_zone_pointer(self, action: str, point: tuple[int, int] | None) -> bool:
        if self.active_mode != "zone" or self.document is None:
            return False
        if action == "up":
            self._stroke_previous = None
            return False
        if point is None:
            return False
        if action == "down":
            self._stroke_previous = point
            self._stroke_add = not self._zone_selected_at(point)
            return self._paint_zone_line(point, point)
        if action == "move" and self._stroke_previous is not None:
            changed = self._paint_zone_line(self._stroke_previous, point)
            self._stroke_previous = point
            return changed
        return False

    def handle_zone_rectangle(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
    ) -> bool:
        """Add or remove every zone cell inside an image-space rectangle."""
        if self.active_mode != "zone" or self.document is None:
            return False
        if self.zone_mode == "pixel":
            mask = self.zone_mask()
            height, width = mask.shape
            x0 = min(width - 1, max(0, min(int(start[0]), int(end[0]))))
            x1 = min(width - 1, max(0, max(int(start[0]), int(end[0]))))
            y0 = min(height - 1, max(0, min(int(start[1]), int(end[1]))))
            y1 = min(height - 1, max(0, max(int(start[1]), int(end[1]))))
            start_x = min(width - 1, max(0, int(start[0])))
            start_y = min(height - 1, max(0, int(start[1])))
            self._stroke_add = not bool(mask[start_y, start_x])
            selected = mask[y0:y1 + 1, x0:x1 + 1]
            changed = bool(np.any(selected != self._stroke_add))
            selected[...] = self._stroke_add
        else:
            start_cell = self._source_cell(start)
            end_cell = self._source_cell(end)
            row0, row1 = sorted((start_cell[0], end_cell[0]))
            column0, column1 = sorted((start_cell[1], end_cell[1]))
            cells = self.zone_cells()
            self._stroke_add = start_cell not in cells
            rectangle = {
                (row, column)
                for row in range(row0, row1 + 1)
                for column in range(column0, column1 + 1)
            }
            before = len(cells)
            if self._stroke_add:
                cells.update(rectangle)
            else:
                cells.difference_update(rectangle)
            changed = len(cells) != before
        if changed:
            self.zone_dirty[self._zone_key()] = True
        return changed

    def zone_operation(self):
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        if not self.zone_has_selection():
            raise ValueError("Select at least one area first.")
        parameters = self.filter_operation().parameters
        if self.zone_mode == "pixel":
            return MaskFilterOperation(
                self.selected_filter, PackedMask.from_array(self.zone_mask()), parameters
            )
        return ZoneFilterOperation(
            self.selected_filter, frozenset(self.zone_cells()), self._zone_size(), parameters
        )

    def zone_commit_operation(self):
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        return self.zone_operation()

    def set_kernel_size(self, size: int) -> int:
        if size not in {3, 5, 7}:
            raise ValueError("Kernel size must be 3, 5, or 7")
        self.kernel_size = int(size)
        center = size // 2
        self.selected_kernel_cell = (center, center)
        self.kernel_drafts.matrix(size)
        return self.kernel_size

    def set_kernel_cell(self, row: int, column: int, value: object) -> float:
        size = self.kernel_size
        if not (0 <= row < size and 0 <= column < size):
            raise ValueError("Kernel cell is outside the current matrix")
        try:
            normalized = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Kernel cell must be numeric") from exc
        from math import isfinite
        if not isfinite(normalized):
            raise ValueError("Kernel cell must be finite")
        matrix = [list(line) for line in self.kernel_drafts.matrix(size)]
        matrix[row][column] = normalized
        self.kernel_drafts.replace(size, matrix)
        self.selected_kernel_cell = (row, column)
        self.kernel_dirty[size] = True
        return normalized

    def set_kernel_preset(self, name: str) -> str:
        if name not in self._enabled_presets:
            raise ValueError(f"Kernel preset is disabled: {name}")
        try:
            matrix = KERNEL_PRESETS[name]
        except KeyError as exc:
            raise ValueError(f"Unknown kernel preset: {name}") from exc
        self.selected_preset = name
        self.set_kernel_size(3)
        self.kernel_drafts.replace(3, matrix)
        self.kernel_dirty[3] = True
        self.selected_kernel_cell = (1, 1)
        return name

    def set_kernel_parameter(self, key: str, value: object) -> float:
        try:
            spec = KERNEL_PARAMETER_SPEC_BY_KEY[key]
        except KeyError as exc:
            raise ValueError(f"Unknown kernel parameter: {key}") from exc
        normalized = spec.normalize(value)
        self.kernel_values[key] = normalized
        self.kernel_dirty[self.kernel_size] = True
        return normalized

    def kernel_matrix(self) -> tuple[tuple[float, ...], ...]:
        return tuple(tuple(row) for row in self.kernel_drafts.matrix(self.kernel_size))

    def kernel_operation(self) -> KernelOperation:
        return KernelOperation(
            self.kernel_matrix(),
            intensity=self.kernel_values["Intensity"],
            red=self.kernel_values["Red"],
            green=self.kernel_values["Green"],
            blue=self.kernel_values["Blue"],
            brightness=self.kernel_values["Brightness"],
            contrast=self.kernel_values["Contrast"],
        )

    def kernel_commit_operation(self) -> KernelOperation:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        return self.kernel_operation()

    def pending_preview_operation(self) -> EditOperation | None:
        if self.active_mode == "zone":
            if self.zone_dirty.get(self._zone_key(), False) and self.zone_has_selection():
                return self.zone_operation()
            return None
        if self.active_mode == "kernel":
            return self.kernel_operation() if self.kernel_dirty[self.kernel_size] else None
        operations: list[EditOperation] = []
        if self.main_filter_dirty:
            operations.append(self.filter_operation())
        if self.tone_dirty:
            operations.append(self.tone_operation())
        if not operations:
            return None
        return operations[0] if len(operations) == 1 else CompositeOperation(tuple(operations))

    def filter_commit_operation(self) -> FilterOperation:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        if self.tone_dirty:
            raise ValueError("Apply or discard the RGB and tone preview first")
        return self.filter_operation()

    def tone_commit_operation(self) -> EditOperation:
        if self.document is None:
            raise ValueError("Upload or open an image first.")
        operation = self.tone_operation()
        if operation.is_identity:
            raise ValueError("No RGB or tone changes to apply")
        return operation

    def accept_edit_result(
        self,
        document: ImageDocument,
        revision: int,
        operation: EditOperation,
        result: ImageArray,
        *,
        force_checkpoint: bool = False,
    ) -> ImageDocument | None:
        """Commit a precomputed result only if its shared state is still current."""
        if document is not self.document or revision != document.revision:
            return None
        document.commit_precomputed(
            operation, result, force_checkpoint=force_checkpoint
        )
        operations = (
            operation.operations
            if isinstance(operation, CompositeOperation)
            else (operation,)
        )
        for child in operations:
            if isinstance(child, FilterOperation):
                self.main_filter_dirty = False
            elif isinstance(child, ToneOperation):
                self.reset_tone()
        if isinstance(operation, KernelOperation):
            self.kernel_dirty[len(operation.kernel)] = False
        elif isinstance(operation, (ZoneFilterOperation, MaskFilterOperation)):
            self.zone_dirty[self._zone_key()] = False
        return document


__all__ = ["QtDocumentController"]
