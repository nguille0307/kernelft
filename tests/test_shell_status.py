"""Footer wording is pure formatting, so it is tested without creating a window."""

from pathlib import Path

import numpy as np
import pytest

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import FilterOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.qt.shell.export import export_path
from kernelft.ui.qt.shell.status import history_context, neural_edge_context, page_context


@pytest.fixture
def document():
    processor = OpenCVImageProcessor()
    image = np.full((12, 16, 3), 80, dtype=np.uint8)
    document = ImageDocument(image, processor, Path("a.png"))
    document.commit(FilterOperation("Grayscale"))
    return document


def test_history_context_without_document():
    assert history_context(None, None) == "| MODE EDITOR | IMAGE -- | HISTORY --"
    assert history_context(None, "zone", "Blur") == "| MODE EDITOR | IMAGE -- | DRAFT Blur | HISTORY --"


def test_history_context_reports_mode_size_and_cursor(document):
    assert history_context(document, "kernel") == "| MODE KERNEL | IMAGE 16x12 | HISTORY 1/1"
    document.undo()
    assert history_context(document, "editor", "Applied\nBlur") == (
        "| MODE EDITOR | IMAGE 16x12 | DRAFT Applied Blur | HISTORY 0/1"
    )


def test_neural_edge_context(document):
    assert neural_edge_context(None) == "| MODE NEURAL EDGE | IMAGE -- | HISTORY --"
    assert neural_edge_context(document, "Preview ready") == (
        "| MODE NEURAL EDGE | IMAGE 16x12 | Preview ready | HISTORY 1/1"
    )


@pytest.mark.parametrize(
    ("page", "detail", "expected"),
    [
        ("gallery", None, "| MODE GALLERY | HISTORY --"),
        ("docs", "x", "| MODE DOCS | TOPIC KERNELS | x | HISTORY --"),
        ("settings", "SETTINGS SAVED", "| MODE SETTINGS | SETTINGS SAVED"),
        ("neural_edge", None, "| MODE NEURAL EDGE | HISTORY --"),
        ("reconstruction", "Preview ready", "| MODE NEURAL RECONSTRUCTION | Preview ready | HISTORY --"),
    ],
)
def test_page_context(page, detail, expected):
    assert page_context(page, detail, docs_topic="kernels") == expected


@pytest.mark.parametrize(
    ("typed", "selected", "expected"),
    [
        ("out", "PNG (*.png)", "out.png"),
        ("out", "JPEG (*.jpg *.jpeg)", "out.jpg"),
        ("out", "WebP (*.webp)", "out.webp"),
        ("out.jpeg", "PNG (*.png)", "out.jpeg"),
    ],
)
def test_export_path_adds_extension_from_filter(typed, selected, expected):
    assert export_path(typed, selected) == Path(expected)
