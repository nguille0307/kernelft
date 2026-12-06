from itertools import product

import numpy as np
import pytest

from kernelft.application.document import ImageDocument
from kernelft.domain.operations import FilterOperation, KernelOperation, MaskFilterOperation, ToneOperation
from kernelft.domain.selections import PackedMask
from tools.scharr_candidate import CandidateScharrProcessor
from tools.scharr_reference import LegacyScharrProcessor


@pytest.mark.parametrize("direction", ["X", "Y", "Magnitude"])
def test_scharr_matches_frozen_legacy_on_readonly_strided_and_small_inputs(direction):
    image = np.random.default_rng(57).integers(0, 256, (31, 37, 3), dtype=np.uint8)
    images = (image, image[::-1, ::-1, ::-1], image.transpose(1, 0, 2),
              image[:, :, 0], image[:1, :1], image[:1, :17], image[:17, :1],
              np.zeros_like(image), np.full_like(image, 255))
    before, after = LegacyScharrProcessor(), CandidateScharrProcessor()
    for source in images:
        original = source.copy()
        source.setflags(write=False)
        for scale, delta, threshold in product((.1, 1, 5), (-255, 0, 255), (0, 1, 95, 255)):
            params = dict(direction=direction, scale=scale, delta=delta, threshold=threshold)
            expected = before.apply_filter(source, "Scharr", params)
            actual = after.apply_filter(source, "Scharr", params)
            np.testing.assert_array_equal(actual, expected)
            assert actual.dtype == np.uint8 and actual.flags.owndata
            assert not np.shares_memory(actual, source)
        np.testing.assert_array_equal(source, original)


@pytest.mark.parametrize("budget_frames", [0, 2])
def test_scharr_tone_zone_kernel_history_preserves_frames_under_eviction(budget_frames):
    source = np.random.default_rng(28).integers(0, 256, (43, 61, 3), dtype=np.uint8)
    mask = np.zeros(source.shape[:2], bool)
    mask[5:32, 8:41] = True
    mask = PackedMask.from_array(mask)
    operations = [
        FilterOperation("Scharr", (("direction", "X"), ("scale", .1))),
        ToneOperation(red=.9, green=1.1, blue=1.2, brightness=3.5),
        MaskFilterOperation("Scharr", mask, (("direction", "Y"), ("scale", .1))),
        KernelOperation(((0, -1, 0), (-1, 5, -1), (0, -1, 0)), intensity=.2),
        FilterOperation("Scharr", (("direction", "Magnitude"), ("threshold", 95))),
    ]
    docs = [ImageDocument(source, p, checkpoint_interval=2, checkpoint_bytes=source.nbytes * budget_frames)
            for p in (LegacyScharrProcessor(), CandidateScharrProcessor())]
    for op in operations:
        np.testing.assert_array_equal(docs[0].commit(op), docs[1].commit(op))
    for action in ("undo", "redo"):
        for _ in operations:
            np.testing.assert_array_equal(getattr(docs[0], action)(), getattr(docs[1], action)())
            assert docs[0].state == docs[1].state
    for doc in docs:
        np.testing.assert_array_equal(doc.source, source)
