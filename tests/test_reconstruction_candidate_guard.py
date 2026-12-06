"""Failures here would allow an unwanted image edit to run unattended."""
from tools.reconstruction_candidate_guard import review_candidate


def plan(actions, *, scope="whole", scale=1, status="ready"):
    return {"actions": actions, "scope": scope, "scale": scale, "status": status}


def test_ordered_restoration_can_run():
    result = review_candidate(
        "First remove grain, then sharpen the soft details.",
        plan(["denoise", "deblur"]),
    )
    assert result.executable


def test_preserving_size_does_not_cancel_color_enhancement():
    result = review_candidate(
        "Improve the color and contrast without resizing.",
        plan(["enhance"]),
    )
    assert result.executable


def test_action_with_indirect_second_clause_can_run():
    result = review_candidate(
        "Sharpen the blur before cleaning the noise.",
        plan(["deblur", "denoise"]),
    )
    assert result.executable


def test_wrong_second_action_is_blocked():
    result = review_candidate(
        "First remove grain, then sharpen the soft details.",
        plan(["denoise", "enhance"]),
    )
    assert not result.executable


def test_preserved_defect_cannot_be_edited():
    result = review_candidate(
        "Keep the fog; sharpen the image instead.",
        plan(["dehaze", "deblur"]),
    )
    assert not result.executable


def test_region_waits_for_mask_even_if_model_says_ready():
    result = review_candidate(
        "Denoise the background.", plan(["denoise"]),
    )
    assert result.reason == "region_needs_mask"


def test_x2_does_not_imply_color_enhancement():
    result = review_candidate(
        "Correct the blur and upscale this picture by 2x.",
        plan(["deblur", "enhance"], scale=2),
    )
    assert not result.executable


def test_vague_resolution_is_not_an_executable_noop():
    result = review_candidate(
        "Make this photograph more high resolution.",
        plan([], scale=2),
    )
    assert not result.executable


def test_named_size_needs_dimensions():
    result = review_candidate("Upgrade it to 2K.", plan([], scale=2))
    assert result.reason == "named_size_needs_dimensions"


def test_object_removal_is_outside_restoration():
    result = review_candidate("Remove the person.", plan([]))
    assert result.reason == "unsupported_edit"
