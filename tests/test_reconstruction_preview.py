import numpy as np
import pytest

from kernelft.application.reconstruction_instructions import interpret_reconstruction
from kernelft.application.reconstruction_preview import compose_reconstruction_preview
from kernelft.domain.neural_reconstruction import INSTRUCTIR_SINGLE_TASK, MIRAGE_AUTOMATIC


def test_region_exterior_is_bit_exact_and_inputs_are_immutable():
    original = np.arange(60, dtype=np.uint8).reshape(4, 5, 3)
    restored = np.full(original.shape, .8, np.float32)
    selection = np.zeros((4, 5), bool)
    selection[1:3, 2:4] = True
    before, predicted, mask = original.copy(), restored.copy(), selection.copy()
    intent = interpret_reconstruction('remove noise in this selection at 50%', has_selection=True)
    result = compose_reconstruction_preview(original, restored, intent, INSTRUCTIR_SINGLE_TASK, selection=selection)
    assert np.array_equal(result[~selection], original[~selection])
    assert np.any(result[selection] != original[selection])
    assert np.array_equal(original, before)
    assert np.array_equal(restored, predicted)
    assert np.array_equal(selection, mask)
    assert not np.shares_memory(result, original)


@pytest.mark.parametrize('strength,expected', [(0, [10, 20, 30]), (50, [132, 10, 79]), (100, [255, 0, 128])])
def test_blending_clamps_model_output_before_mix(strength, expected):
    original = np.array([[[10, 20, 30]]], np.uint8)
    restored = np.array([[[2., -1., .5]]], np.float32)
    intent = interpret_reconstruction(f'denoise at {strength}%')
    result = compose_reconstruction_preview(original, restored, intent, INSTRUCTIR_SINGLE_TASK)
    assert result.tolist() == [[expected]]


@pytest.mark.parametrize('prompt', [
    'no quites ruido', 'remove noise maybe', 'remove object',
    'remove noise in this selection', 'remove noise, keep blur',
    'remove noise and remove blur',
])
def test_unexecutable_requests_cannot_be_composed(prompt):
    with pytest.raises(ValueError):
        compose_reconstruction_preview(np.zeros((2, 2, 3), np.uint8), np.ones((2, 2, 3), np.float32),
                                       interpret_reconstruction(prompt), INSTRUCTIR_SINGLE_TASK)


def test_model_capability_is_checked_before_composition():
    with pytest.raises(ValueError, match='model_does_not_support'):
        compose_reconstruction_preview(np.zeros((2, 2, 3), np.uint8), np.ones((2, 2, 3), np.float32),
                                       interpret_reconstruction('denoise'), MIRAGE_AUTOMATIC)


def test_selection_cannot_be_silently_ignored_on_whole_image_request():
    with pytest.raises(ValueError, match='whole-image'):
        compose_reconstruction_preview(np.zeros((2, 2, 3), np.uint8), np.ones((2, 2, 3), np.float32),
                                       interpret_reconstruction('denoise'), INSTRUCTIR_SINGLE_TASK,
                                       selection=np.ones((2, 2), bool))


@pytest.mark.parametrize('selection', [None, np.ones((2, 2), np.uint8), np.ones((3, 2), bool), np.zeros((2, 2), bool)])
def test_invalid_or_empty_selections_do_not_expand_scope(selection):
    with pytest.raises(ValueError):
        compose_reconstruction_preview(np.zeros((2, 2, 3), np.uint8), np.ones((2, 2, 3), np.float32),
                                       interpret_reconstruction('denoise selection', has_selection=True),
                                       INSTRUCTIR_SINGLE_TASK, selection=selection)


@pytest.mark.parametrize('restored', [
    np.ones((2, 2, 3), np.uint8), np.ones((1, 2, 3), np.float32),
    np.full((2, 2, 3), np.nan), np.full((2, 2, 3), np.inf),
])
def test_invalid_model_output_is_rejected(restored):
    with pytest.raises(ValueError):
        compose_reconstruction_preview(np.zeros((2, 2, 3), np.uint8), restored,
                                       interpret_reconstruction('denoise'), INSTRUCTIR_SINGLE_TASK)
