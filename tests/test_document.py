import numpy as np

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import (
    FilterOperation, ResetOperation, ToneOperation, freeze_filter_parameters,
)
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


def sample_image():
    values = np.arange(48 * 48 * 3, dtype=np.uint32).reshape(48, 48, 3)
    return (values % 256).astype(np.uint8)


def test_one_hundred_operations_undo_redo_are_deterministic():
    processor = OpenCVImageProcessor()
    source = sample_image()
    document = ImageDocument(source, processor, checkpoint_bytes=2 * 1024 * 1024)
    for index in range(100):
        operation = ToneOperation(brightness=1.0) if index % 2 else FilterOperation("Blur")
        document.commit(operation)
    expected = document.current.copy()
    assert document.cursor == 100
    for _ in range(100):
        document.undo()
    np.testing.assert_array_equal(document.current, source)
    for _ in range(100):
        document.redo()
    np.testing.assert_array_equal(document.current, expected)
    assert document._checkpoints.currsize <= document._checkpoints.maxsize


def test_new_operation_after_undo_discards_redo_branch():
    document = ImageDocument(sample_image(), OpenCVImageProcessor())
    document.commit(FilterOperation("Blur"))
    document.commit(FilterOperation("Sharpen"))
    document.undo()
    document.commit(ToneOperation(brightness=10))
    assert len(document.operations) == 2
    assert not document.state.can_redo


def test_restore_source_is_undoable():
    source = sample_image()
    document = ImageDocument(source, OpenCVImageProcessor())
    document.commit(ToneOperation(brightness=30))
    changed = document.current.copy()
    document.commit(ResetOperation())
    np.testing.assert_array_equal(document.current, source)
    document.undo()
    np.testing.assert_array_equal(document.current, changed)


def test_documents_do_not_share_source_or_history():
    processor = OpenCVImageProcessor()
    first = ImageDocument(sample_image(), processor)
    second_source = np.full((12, 10, 3), 77, dtype=np.uint8)
    second = ImageDocument(second_source, processor)
    first.commit(FilterOperation("Grayscale"))
    assert second.cursor == 0
    np.testing.assert_array_equal(second.current, second_source)


def test_parameterized_filter_is_deterministic_through_undo_redo():
    document = ImageDocument(sample_image(), OpenCVImageProcessor())
    operation = FilterOperation(
        "Gabor", freeze_filter_parameters({"theta": 45.0, "lambda": 8.0, "gamma": 0.8})
    )
    document.commit(operation)
    expected = document.current.copy()
    document.undo()
    document.redo()
    np.testing.assert_array_equal(document.current, expected)
