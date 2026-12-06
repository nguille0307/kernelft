from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import Event

import numpy as np
from cachetools import LRUCache

from kernelft.domain.operations import EditOperation
from kernelft.domain.protocols import ImageArray, ImageProcessor


@dataclass(frozen=True, slots=True)
class DocumentState:
    cursor: int
    operation_count: int
    can_undo: bool
    can_redo: bool
    revision: int


class HistoryRenderCancelled(Exception):
    """A superseded history render stopped between operations."""


@dataclass(frozen=True, slots=True)
class HistoryRenderResult:
    image: ImageArray
    checkpoints: tuple[tuple[int, ImageArray], ...]


@dataclass(frozen=True, slots=True)
class HistoryRenderPlan:
    """Stable references captured on the owner thread, copied before processing.

    Document rasters are replaced, never modified in place by the application.
    Keeping references pins evicted checkpoints without copying pixels on the UI.
    Operations must treat the source as read-only, as in synchronous replay.
    """

    revision: int
    cursor: int
    target: int
    start: int
    base: ImageArray
    source: ImageArray
    operations: tuple[EditOperation, ...]
    checkpoint_interval: int
    checkpoint_bytes: int

    @property
    def label(self) -> str:
        return "Undo" if self.target < self.cursor else "Redo"

    def render(self, processor: ImageProcessor, cancel: Event) -> HistoryRenderResult:
        checkpoints = LRUCache(
            maxsize=self.checkpoint_bytes, getsizeof=lambda value: int(value.nbytes)
        )
        if cancel.is_set():
            raise HistoryRenderCancelled()
        image = self.base.copy()
        for cursor, operation in enumerate(self.operations, self.start + 1):
            if cancel.is_set():
                raise HistoryRenderCancelled()
            image = operation.apply(image, self.source, processor)
            if cursor % self.checkpoint_interval == 0 and image.nbytes <= checkpoints.maxsize:
                checkpoints[cursor] = image.copy()
        if cancel.is_set():
            raise HistoryRenderCancelled()
        # A custom operation may return a borrowed source or checkpoint view.
        if (not image.flags.owndata or np.shares_memory(image, self.source)
                or np.shares_memory(image, self.base)):
            image = image.copy()
        return HistoryRenderResult(image, tuple(checkpoints.items()))


class ImageDocument:
    """Cumulative non-destructive edit history with bounded raster checkpoints."""

    def __init__(
        self, source: ImageArray, processor: ImageProcessor, source_path: Path | None = None,
        checkpoint_interval: int = 10, checkpoint_bytes: int = 256 * 1024 * 1024,
    ) -> None:
        if source is None or source.size == 0:
            raise ValueError("source image cannot be empty")
        self.source = source.copy()
        self.source_path = source_path
        self.processor = processor
        self.operations: list[EditOperation] = []
        self.cursor = 0
        self.revision = 0
        self.checkpoint_interval = max(1, checkpoint_interval)
        self._checkpoints: LRUCache[int, ImageArray] = LRUCache(
            maxsize=checkpoint_bytes, getsizeof=lambda value: int(value.nbytes)
        )
        self._store_checkpoint(0, self.source)
        self._current = self.source.copy()
        self.preview: ImageArray | None = None

    @property
    def current(self) -> ImageArray:
        return self._current

    @property
    def state(self) -> DocumentState:
        return DocumentState(
            self.cursor, len(self.operations), self.cursor > 0,
            self.cursor < len(self.operations), self.revision,
        )

    def _store_checkpoint(self, cursor: int, image: ImageArray) -> None:
        try:
            self._checkpoints[cursor] = image.copy()
        except ValueError:
            pass

    def _render(self, cursor: int) -> ImageArray:
        candidates = [index for index in self._checkpoints if index <= cursor]
        start = max(candidates, default=0)
        image = self._checkpoints[start].copy() if start in self._checkpoints else self.source.copy()
        for index in range(start, cursor):
            image = self.operations[index].apply(image, self.source, self.processor)
            if (index + 1) % self.checkpoint_interval == 0:
                self._store_checkpoint(index + 1, image)
        return image

    def preview_operation(self, operation: EditOperation) -> ImageArray:
        self.preview = operation.apply(self._current.copy(), self.source, self.processor)
        return self.preview

    def clear_preview(self) -> None:
        self.preview = None

    def prepare_history_render(self, target: int) -> HistoryRenderPlan:
        """Capture one adjacent history move without advancing document state."""
        if not 0 <= target <= len(self.operations) or abs(target - self.cursor) != 1:
            raise ValueError("history target must be an adjacent valid cursor")
        if target in self._checkpoints:
            start, base = target, self._checkpoints[target]
        elif target > self.cursor:
            start, base = self.cursor, self._current
        else:
            start = max((key for key in self._checkpoints if key <= target), default=0)
            base = self._checkpoints[start] if start in self._checkpoints else self.source
        source = self.source.view()
        source.flags.writeable = False
        return HistoryRenderPlan(
            self.revision, self.cursor, target, start, base, source,
            tuple(self.operations[start:target]), self.checkpoint_interval,
            self._checkpoints.maxsize,
        )

    def accept_history_render(self, plan: HistoryRenderPlan, result: HistoryRenderResult) -> bool:
        """Adopt worker-owned buffers on the owner thread only if still current.

        The caller transfers ownership and must not modify result buffers later.
        Failed/stale work never advances the history cursor or revision.
        """
        if self.revision != plan.revision or self.cursor != plan.cursor:
            return False
        if result.image.shape != self.source.shape or result.image.dtype != self.source.dtype:
            raise ValueError("history result must preserve source shape and dtype")
        for cursor, image in result.checkpoints:
            if image.nbytes <= self._checkpoints.maxsize:
                self._checkpoints[cursor] = image
        self._current = result.image
        self.cursor = plan.target
        self.revision += 1
        self.preview = None
        return True

    def commit(self, operation: EditOperation) -> ImageArray:
        result = operation.apply(self._current.copy(), self.source, self.processor)
        return self.commit_precomputed(operation, result)

    def commit_precomputed(
        self,
        operation: EditOperation,
        result: ImageArray,
        *,
        force_checkpoint: bool = False,
    ) -> ImageArray:
        if self.cursor < len(self.operations):
            del self.operations[self.cursor:]
            for key in list(self._checkpoints):
                if key > self.cursor:
                    del self._checkpoints[key]
        self.operations.append(operation)
        self.cursor += 1
        self.revision += 1
        self._current = result.copy()
        self.preview = None
        if force_checkpoint or self.cursor % self.checkpoint_interval == 0:
            self._store_checkpoint(self.cursor, self._current)
        return self._current

    def undo(self) -> ImageArray:
        if self.cursor == 0:
            return self._current
        self.cursor -= 1
        self.revision += 1
        self.preview = None
        self._current = self._render(self.cursor)
        return self._current

    def redo(self) -> ImageArray:
        if self.cursor >= len(self.operations):
            return self._current
        target = self.cursor + 1
        if target in self._checkpoints:
            self._current = self._checkpoints[target].copy()
        else:
            self._current = self.operations[self.cursor].apply(
                self._current.copy(), self.source, self.processor
            )
        self.cursor = target
        self.revision += 1
        self.preview = None
        if self.cursor % self.checkpoint_interval == 0:
            self._store_checkpoint(self.cursor, self._current)
        return self._current
