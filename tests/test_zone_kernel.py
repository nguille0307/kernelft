import numpy as np
import pytest

from kernelft.application.document import ImageDocument
from kernelft.domain.kernels import KERNEL_PRESETS
from kernelft.domain.operations import (
    KernelOperation, MaskFilterOperation, ZoneFilterOperation,
)
from kernelft.domain.selections import PackedMask
from kernelft.infrastructure.image_processor import OpenCVImageProcessor
from kernelft.ui.editor_logic import (
    KernelDrafts, ZoneDrafts, line_points, toroidal_target,
)


def patterned_image(height=17, width=19):
    values = np.arange(height * width * 3, dtype=np.uint32).reshape(height, width, 3)
    return (values % 251).astype(np.uint8)


def test_packed_mask_round_trip_and_exact_composition():
    processor = OpenCVImageProcessor()
    image = patterned_image()
    mask = np.zeros(image.shape[:2], dtype=bool)
    mask[2:6, 4:9] = True
    mask[12, 15] = True
    packed = PackedMask.from_array(mask)

    np.testing.assert_array_equal(packed.to_array(), mask)
    result = processor.apply_filter_to_mask(image, packed, "Grayscale")

    np.testing.assert_array_equal(result[~mask], image[~mask])
    assert not np.array_equal(result[mask], image[mask])
    assert len(packed.data) < mask.nbytes


def test_grid_selection_has_hard_edges_on_non_divisible_dimensions():
    processor = OpenCVImageProcessor()
    image = patterned_image(11, 13)
    result = processor.apply_filter_to_cells(
        image, frozenset({(1, 1)}), 3, "Grayscale",
    )
    selected = np.zeros(image.shape[:2], dtype=bool)
    selected[round(11 / 3):round(22 / 3), round(13 / 3):round(26 / 3)] = True

    np.testing.assert_array_equal(result[~selected], image[~selected])
    assert not np.array_equal(result[selected], image[selected])


def test_pixel_mask_history_replays_and_new_edit_replaces_redo_branch():
    processor = OpenCVImageProcessor()
    source = patterned_image()
    document = ImageDocument(source, processor)
    mask = np.zeros(source.shape[:2], dtype=bool)
    mask[:, :5] = True
    pixel = MaskFilterOperation("Grayscale", PackedMask.from_array(mask))
    zone = ZoneFilterOperation("Sharpen", frozenset({(1, 1)}), 3)

    document.commit(pixel)
    first = document.current.copy()
    document.commit(KernelOperation(KERNEL_PRESETS["Sharpen"]))
    second = document.current.copy()
    document.undo()
    np.testing.assert_array_equal(document.current, first)
    document.redo()
    np.testing.assert_array_equal(document.current, second)
    document.undo()
    document.commit(zone)
    assert not document.state.can_redo


@pytest.mark.parametrize("size", (3, 5, 7))
def test_identity_kernels_support_every_editor_size(size):
    matrix = [[0.0] * size for _ in range(size)]
    matrix[size // 2][size // 2] = 1.0
    operation = KernelOperation(tuple(tuple(row) for row in matrix))
    image = patterned_image(13, 15)
    result = operation.apply(image, image, OpenCVImageProcessor())
    np.testing.assert_array_equal(result, image)


def test_kernel_presets_include_exact_scharr_pair_and_reject_non_finite_values():
    assert KERNEL_PRESETS["Scharr Horizontal"] == (
        (3.0, 0.0, -3.0),
        (10.0, 0.0, -10.0),
        (3.0, 0.0, -3.0),
    )
    assert KERNEL_PRESETS["Scharr Vertical"] == tuple(
        tuple(row[column] for row in KERNEL_PRESETS["Scharr Horizontal"])
        for column in range(3)
    )
    with pytest.raises(ValueError):
        KernelOperation(((0.0, 0.0, 0.0), (0.0, float("nan"), 0.0), (0.0, 0.0, 0.0)))


def test_line_interpolation_and_toroidal_navigation():
    points = list(line_points((1, 2), (8, 5)))
    assert points[0] == (1, 2)
    assert points[-1] == (8, 5)
    assert all(
        max(abs(b[0] - a[0]), abs(b[1] - a[1])) == 1
        for a, b in zip(points, points[1:])
    )
    assert toroidal_target(0, 0, -1, 0, 7) == (6, 0)
    assert toroidal_target(6, 6, 1, 1, 7) == (0, 0)


def test_zone_and_kernel_drafts_are_independent_per_mode_and_size():
    zones = ZoneDrafts()
    zones.reset((8, 9))
    zones.cells("grid:9").add((0, 0))
    zones.cells("custom:9").add((8, 8))
    assert zones.cells("grid:9") == {(0, 0)}
    assert zones.cells("custom:9") == {(8, 8)}

    kernels = KernelDrafts()
    kernels.matrix(3)[0][0] = 4.0
    kernels.matrix(7)[6][6] = 9.0
    assert kernels.matrix(3)[0][0] == 4.0
    assert kernels.matrix(7)[6][6] == 9.0
