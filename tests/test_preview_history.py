import numpy as np

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import ToneOperation
from kernelft.infrastructure.image_processor import OpenCVImageProcessor


def test_repeated_tone_previews_do_not_create_history_entries():
    source = np.full((24, 24, 3), 80, dtype=np.uint8)
    document = ImageDocument(source, OpenCVImageProcessor())

    for brightness in range(1, 51):
        document.preview_operation(ToneOperation(brightness=float(brightness)))

    assert document.cursor == 0
    assert document.operations == []
    np.testing.assert_array_equal(document.current, source)

    document.commit(ToneOperation(brightness=50.0))
    assert document.cursor == 1
    assert len(document.operations) == 1


def test_discarding_preview_keeps_current_image_and_history_unchanged():
    source = np.full((12, 10, 3), 120, dtype=np.uint8)
    document = ImageDocument(source, OpenCVImageProcessor())
    document.preview_operation(ToneOperation(contrast=1.5))

    document.clear_preview()

    assert document.preview is None
    assert document.cursor == 0
    np.testing.assert_array_equal(document.current, source)
