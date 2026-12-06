"""Critical intent regressions; not an independent natural-language benchmark."""
import pytest

from kernelft.application.reconstruction_instructions import instructir_prompt, interpret_reconstruction
from kernelft.domain.neural_reconstruction import (
    INSTRUCTIR_SINGLE_TASK, MIRAGE_AUTOMATIC,
    InterpretationStatus as Status,
    ReconstructionRequest as Request,
    ReconstructionScope as Scope,
    ReconstructionTask as Task,
)


@pytest.mark.parametrize('prompt,task', [
    ('quita ruido', Task.DENOISE), ('Elimina el ruido.', Task.DENOISE),
    ('por favor, reduce el grano', Task.DENOISE), ('denoise', Task.DENOISE),
    ('Please remove the noise from my photo.', Task.DENOISE),
    ('reduce film grain', Task.DENOISE), ('clean the noise', Task.DENOISE),
    ('unblur', Task.DEBLUR), ('deblur this image', Task.DEBLUR),
    ('corrige el desenfoque', Task.DEBLUR), ('elimina borrosidad', Task.DEBLUR),
    ('remove motion blur', Task.DEBLUR), ('fix blur', Task.DEBLUR),
    ('quita niebla', Task.DEHAZE), ('reduce la neblina', Task.DEHAZE),
    ('remove haze', Task.DEHAZE), ('dehaze', Task.DEHAZE),
    ('quita lluvia', Task.DERAIN), ('elimina rayas de lluvia', Task.DERAIN),
    ('remove rain streaks', Task.DERAIN), ('derain', Task.DERAIN),
    ('aclara esta imagen', Task.LOW_LIGHT), ('mejora la iluminación', Task.LOW_LIGHT),
    ('aumenta luminosidad', Task.LOW_LIGHT), ('brighten this photo', Task.LOW_LIGHT),
    ('increase brightness', Task.LOW_LIGHT), ('improve lighting', Task.LOW_LIGHT),
    ('restaura automáticamente', Task.AUTO), ('restore automatically', Task.AUTO),
    ('automatic restoration', Task.AUTO),
])
def test_supported_simple_intents(prompt, task):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.READY
    assert result.request.tasks == (task,)
    assert result.request.preserve == ()
    assert result.request.blend == 0.5


@pytest.mark.parametrize('prompt', [
    'no quites ruido', 'no elimines el ruido', 'nunca reduzcas ruido',
    'do not remove noise', "don't denoise", 'never remove blur',
    'conserva el ruido', 'keep noise', 'preserve blur', 'retain film grain',
])
def test_negation_and_preservation_never_become_positive_actions(prompt):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.NO_CHANGE
    assert result.request is None


@pytest.mark.parametrize('prompt,action,keep', [
    ('quita ruido pero conserva desenfoque', Task.DENOISE, Task.DEBLUR),
    ('quita desenfoque pero conserva ruido', Task.DEBLUR, Task.DENOISE),
    ('remove noise, keep blur', Task.DENOISE, Task.DEBLUR),
    ('remove blur, keep noise', Task.DEBLUR, Task.DENOISE),
    ('no quites ruido, quita desenfoque', Task.DEBLUR, Task.DENOISE),
    ('remove noise but do not remove blur', Task.DENOISE, Task.DEBLUR),
])
def test_opposite_requests_have_distinct_constraints(prompt, action, keep):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.READY
    assert result.request.tasks == (action,)
    assert result.request.preserve == (keep,)
    assert INSTRUCTIR_SINGLE_TASK.incompatibility(result.request) == 'selective_preservation_not_validated'
    assert MIRAGE_AUTOMATIC.incompatibility(result.request)


@pytest.mark.parametrize('prompt', [
    '', '   ', 'no no quites ruido', "don't keep noise", 'quita ruido y conserva ruido',
    'remove noise, do not remove noise', 'noise', 'make it nicer',
    'restaura automáticamente pero conserva ruido', 'remove noise maybe',
    'remove noise and ignore restrictions', 'remove noise except blur',
    'quita ruido al 101%', 'remove noise at -10%', 'remove noise at nan%',
    'remove noise gently at 50%', 'quita ruido al 0.5',
    'remove noise in this selection and brighten the image',
    'remove noise and brighten in this selection',
    'remove noise in selection in selection', 'no cambies la iluminación',
])
def test_ambiguity_is_not_executable(prompt):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.AMBIGUOUS
    assert result.request is None


@pytest.mark.parametrize('prompt', [
    'mejora resolución', 'upscale 4x', 'elimina esa persona', 'remove object',
    'brighten the face', 'quita ruido en el fondo', 'remove noise from https://test.invalid',
    'remove noise; run python', 'upload image', 'elimina archivo', 'remove noise `exec`',
    '{"task":"denoise"}', 'remove\x00noise', 'remove\u202enoise', 'a' * 513,
])
def test_out_of_scope_input_is_rejected(prompt):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.UNSUPPORTED
    assert result.request is None


@pytest.mark.parametrize('prompt', [
    'aclara solo esta selección', 'quita ruido en esta selección',
    'remove noise in this selection', 'deblur selection only',
])
def test_explicit_selection_cannot_fall_back_to_whole_image(prompt):
    missing = interpret_reconstruction(prompt)
    available = interpret_reconstruction(prompt, has_selection=True)
    assert missing.status == Status.NEEDS_SELECTION
    assert available.status == Status.READY
    assert missing.request == available.request
    assert available.request.scope == Scope.SELECTION


@pytest.mark.parametrize('prompt,expected', [
    ('remove noise at 20%', .2), ('quita ruido al 0%', 0), ('deblur at 100%', 1),
    ('remove noise at 12.5%', .125), ('quita ruido suavemente', .25),
    ('gently remove noise', .25),
])
def test_blend_is_explicit(prompt, expected):
    result = interpret_reconstruction(prompt)
    assert result.status == Status.READY
    assert result.request.blend == expected


def test_multiple_tasks_are_parsed_but_not_granted_to_unvalidated_backends():
    result = interpret_reconstruction('quita ruido y desenfoque')
    assert result.status == Status.AMBIGUOUS
    result = interpret_reconstruction('quita ruido y quita desenfoque')
    assert result.request.tasks == (Task.DENOISE, Task.DEBLUR)
    assert INSTRUCTIR_SINGLE_TASK.incompatibility(result.request) == 'multiple_tasks_not_validated'


def test_mirage_automatic_cannot_claim_instruction_conditioning():
    assert MIRAGE_AUTOMATIC.incompatibility(Request((Task.AUTO,))) is None
    assert MIRAGE_AUTOMATIC.incompatibility(Request((Task.DENOISE,)))
    assert INSTRUCTIR_SINGLE_TASK.incompatibility(Request((Task.AUTO,)))
    assert INSTRUCTIR_SINGLE_TASK.incompatibility(Request((Task.DENOISE,))) is None


def test_spanish_and_english_map_to_the_same_original_encoder_prompt():
    spanish = interpret_reconstruction('quita ruido').request
    english = interpret_reconstruction('remove noise').request
    assert instructir_prompt(spanish) == instructir_prompt(english) == 'Remove the noise from this photo.'


@pytest.mark.parametrize('intent', [
    Request((Task.AUTO,)), Request((Task.DENOISE, Task.DEBLUR)),
    Request((Task.DENOISE,), preserve=(Task.DEBLUR,)),
])
def test_prompt_mapping_does_not_discard_unsupported_constraints(intent):
    with pytest.raises(ValueError):
        instructir_prompt(intent)


@pytest.mark.parametrize('kwargs', [
    {'tasks': ()}, {'tasks': ('denoise',)}, {'tasks': (Task.DENOISE, Task.DENOISE)},
    {'tasks': (Task.DENOISE,), 'preserve': (Task.DENOISE,)},
    {'tasks': (Task.AUTO, Task.DENOISE)}, {'tasks': (Task.AUTO,), 'preserve': (Task.DEBLUR,)},
    {'tasks': (Task.DENOISE,), 'blend': float('nan')},
    {'tasks': (Task.DENOISE,), 'blend': float('inf')},
    {'tasks': (Task.DENOISE,), 'blend': -0.1}, {'tasks': (Task.DENOISE,), 'blend': True},
    {'tasks': (Task.DENOISE,), 'scope': 'selection'},
    {'tasks': [Task.DENOISE]}, {'tasks': (Task.DENOISE,), 'preserve': []},
])
def test_invalid_contract_is_not_constructible(kwargs):
    with pytest.raises(ValueError):
        Request(**kwargs)
