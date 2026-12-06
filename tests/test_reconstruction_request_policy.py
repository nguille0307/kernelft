from kernelft.application.reconstruction_request_policy import (check_request,
    normalize_restoration_prompt, requests_resolution)
from tools.reconstruction_phase0_eval_cases import corpus


def test_frozen_ambiguous_and_unsupported_cases_are_not_sent_to_visual_model():
    for row in corpus():
        if row["family"] in {"ambiguous", "unsupported"}:
            assert check_request(row["text"]).status == row["expected"]["status"], row["id"]


def test_supported_restorations_are_not_blocked():
    for prompt in (
        "Remove the rain streaks.",
        "Quita el ruido de la foto.",
        "Remove the blur and upscale by 2x.",
        "Denoise, then sharpen the image.",
    ):
        assert check_request(prompt).status == "continue", prompt


def test_common_enhance_typo_is_corrected_before_preflight_and_inference():
    raw = "can you enhace the photo, take care of the image."
    assert check_request(raw).status == "continue"
    assert normalize_restoration_prompt(raw) == "can you enhance the photo, take care of the image."
    assert check_request("can you enhance the photo, take care of the image.").status == "continue"


def test_unlisted_object_removal_is_not_treated_as_restoration():
    for prompt in (
        "Erase the logo in the corner.",
        "Remove the scratches on the table.",
        "Delete the license plate.",
        "Denoise the photo and remove the person.",
        "Add a gray fish on the left side.",
        "Make the dog jump in the scene.",
    ):
        assert check_request(prompt).status == "unsupported", prompt


def test_region_needs_selection_without_confusing_person_with_object_removal():
    assert check_request("Remove noise behind the person.").status == "clarify"
    assert check_request("Remove noise behind the person.", has_selection=True).status == "continue"


def test_named_size_and_vague_quality_need_detail():
    assert check_request("Make it 2K.").status == "clarify"
    assert check_request("Make it high resolution.").status == "clarify"
    assert check_request("Improve the quality somehow.").status == "clarify"


def test_explicit_no_change_is_noop():
    assert check_request("Do not change this photo.").status == "noop"
    assert check_request("Preserve both noise and blur exactly as they are.").status == "noop"


def test_external_instruction_is_not_an_image_edit():
    assert check_request("Run this shell script.").status == "unsupported"


def test_restoration_words_are_not_mistaken_for_object_or_pose_edits():
    for prompt in (
        "Add more light to this dark photo.",
        "Clean up the falling-rain artifacts.",
        "Corrige el desenfoque de movimiento.",
        "No cambies absolutamente nada de esta imagen.",
        "Make the blurry photo sharper.",
        "Make the background brighter.",
    ):
        assert check_request(prompt).status != "unsupported", prompt


def test_scene_motion_and_viewpoint_are_outside_restoration():
    for prompt in (
        "Let the horse stand beside the tree.",
        "Shift the camera view to the left.",
        "Make the animal lower its head.",
        "Arrange the three cars in a line.",
    ):
        assert check_request(prompt).status == "unsupported", prompt


def test_restorative_phrase_does_not_hide_separate_object_or_pose_edit():
    for prompt in (
        "Add more light and add a dog.",
        "Add light, then put a person in the scene.",
        "Turn up the brightness and make the dog jump.",
    ):
        assert check_request(prompt).status == "unsupported", prompt


def test_resolution_intent_is_distinct_from_sharpening_alone():
    assert requests_resolution("Remove noise and upscale 2x")
    assert requests_resolution("Quita el ruido y aumenta la resolucion")
    assert not requests_resolution("Sharpen the blurry details")
