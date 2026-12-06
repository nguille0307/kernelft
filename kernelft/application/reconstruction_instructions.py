"""Conservative ES/EN grammar for a reconstruction request.

Unknown wording is explicitly unresolved. Embedding similarity must never bypass
this structural decision or be presented as a calibrated confidence probability.
This pilot parser is not a general language understanding model.
"""
from __future__ import annotations

import re
import unicodedata

from kernelft.domain.neural_reconstruction import (
    INSTRUCTIR_SINGLE_TASK,
    InterpretationStatus as Status,
    ReconstructionInterpretation as Interpretation,
    ReconstructionRequest as Request,
    ReconstructionScope as Scope,
    ReconstructionTask as Task,
)

PARSER_VERSION = "bounded-es-en-v1"
MAX_PROMPT_CHARS = 512
_INSTRUCTIR_PROMPTS = {
    Task.DENOISE: "Remove the noise from this photo.",
    Task.DEBLUR: "Remove the motion blur from this photo.",
    Task.DEHAZE: "Remove the haze from this photo.",
    Task.DERAIN: "Remove the rain streaks from this photo.",
    Task.LOW_LIGHT: "Increase the illumination of this dark photo.",
}
_NOUNS = {
    Task.DENOISE: {"ruido", "grano", "noise", "grain", "film grain"},
    Task.DEBLUR: {"desenfoque", "borrosidad", "blur", "motion blur", "desenfoque de movimiento"},
    Task.DEHAZE: {"niebla", "neblina", "bruma", "haze", "fog", "mist"},
    Task.DERAIN: {"lluvia", "rain", "rain streaks", "rayas de lluvia"},
    Task.LOW_LIGHT: {"iluminacion", "luminosidad", "exposicion", "brillo", "lighting", "brightness", "exposure", "low light"},
}
_DIRECT = {
    "denoise": Task.DENOISE, "deblur": Task.DEBLUR, "unblur": Task.DEBLUR,
    "dehaze": Task.DEHAZE, "derain": Task.DERAIN,
    "aclara": Task.LOW_LIGHT, "aclarar": Task.LOW_LIGHT,
    "brighten": Task.LOW_LIGHT,
    "restaura automaticamente": Task.AUTO, "restaurar automaticamente": Task.AUTO,
    "restore automatically": Task.AUTO, "automatic restoration": Task.AUTO,
}
_REMOVE = r"(?:quita|quitar|quites|elimina|eliminar|elimines|reduce|reducir|reduzcas|remove|reduce|clean)"
_LIGHT = r"(?:aumenta|aumentar|aumentes|mejora|mejorar|mejores|recupera|recuperar|increase|improve|recover)"
_FIX = r"(?:corrige|corregir|corrijas|arregla|arreglar|fix|correct)"
_KEEP = r"(?:conserva|conservar|conserves|manten|mantener|mantengas|preserva|preservar|keep|preserve|retain)"
_NEG = r"(?:no|nunca|never|do not|don't|dont)"
_SUBJECT = r"(?:(?:de|en|a) (?:esta |la |mi |esa )?(?:imagen|foto|fotografia)|(?:esta |la |mi |esa )?(?:imagen|foto|fotografia)|(?:from |in )?(?:this |the |my )?(?:image|photo|picture))"
_UNSUPPORTED = re.compile(r"\b(?:resolucion|resolution|upscale|superresolution|superresolucion|inpaint|persona|person|personas|people|objeto|object|fondo|background|cara|face|cielo|sky|piel|skin)\b")
_EXTERNAL = re.compile(r"https?://|www\.|[/\\]|[{}<>`]|\b(?:powershell|cmd|shell|python|exec|script|archivo|file|carpeta|folder|download|descarga|enviar|upload)\b")


def instructir_prompt(request: Request) -> str:
    """Map a validated single task to English for the original BGE + LMHead.

    These prompts express a task, not a guarantee of selective preservation.
    Region and blend are enforced during composition, outside the neural model.
    """
    incompatibility = INSTRUCTIR_SINGLE_TASK.incompatibility(request)
    if incompatibility:
        raise ValueError(incompatibility)
    return _INSTRUCTIR_PROMPTS[request.tasks[0]]


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip()


def _noun(text: str) -> Task | None:
    text = re.sub(r"^(?:el |la |los |las |the )", "", text)
    return next((task for task, names in _NOUNS.items() if text in names), None)


def _action(clause: str) -> tuple[Task, bool] | None:
    """Return the task and whether it must be preserved; full-match only."""
    negated = re.match(rf"^{_NEG}\s+", clause)
    if negated:
        clause = clause[negated.end():]
    keep = re.match(rf"^{_KEEP}\s+", clause)
    if keep:
        # 'do not preserve' is not silently converted into a restoration command.
        if negated:
            return None
        task = _noun(clause[keep.end():])
        return (task, True) if task is not None else None
    if clause in _DIRECT:
        return _DIRECT[clause], bool(negated)
    match = re.fullmatch(rf"({_REMOVE}|{_LIGHT}|{_FIX}) (.+)", clause)
    if not match:
        return None
    verb, noun = match.groups()
    task = _noun(noun)
    if task is None:
        return None
    if re.fullmatch(_REMOVE, verb) and task == Task.LOW_LIGHT:
        return None
    if re.fullmatch(_LIGHT, verb) and task != Task.LOW_LIGHT:
        return None
    return task, bool(negated)


def interpret_reconstruction(
    prompt: str, *, has_selection: bool = False, default_blend: float = 0.5,
) -> Interpretation:
    if not isinstance(prompt, str) or not prompt.strip():
        return Interpretation(Status.AMBIGUOUS, "empty_prompt")
    if len(prompt) > MAX_PROMPT_CHARS:
        return Interpretation(Status.UNSUPPORTED, "prompt_too_long")
    if any(unicodedata.category(c) in {"Cc", "Cf"} and c not in "\n\t" for c in prompt):
        return Interpretation(Status.UNSUPPORTED, "control_characters")
    text = _normalize(prompt)
    if _EXTERNAL.search(text):
        return Interpretation(Status.UNSUPPORTED, "external_action_not_supported")
    if _UNSUPPORTED.search(text):
        return Interpretation(Status.UNSUPPORTED, "task_or_semantic_region_not_supported")
    text = re.sub(r"^(?:por favor|please)\s*[, :]?\s*", "", text)
    text = re.sub(r"[, ]+(?:por favor|please)[.!]?$", "", text)

    # Only an explicit existing user selection is accepted; never infer a region.
    scope = Scope.IMAGE
    region = re.compile(r"\b(?:(?:solo |solamente |only )?(?:(?:(?:en|sobre) )?(?:esta |la )?seleccion|(?:in |on )?(?:this |the )?selection)(?: only)?)\b")
    regions = list(region.finditer(text))
    if regions:
        # A single trailing scope applies to the complete instruction. Mixed or
        # per-clause regions need a richer contract before they can be executed.
        trailing = text[regions[0].end():].strip()
        if len(regions) != 1 or (trailing and not re.fullmatch(r"(?:(?:al|at) \d+(?:\.\d+)?\s*%)?[.!]?", trailing)):
            return Interpretation(Status.AMBIGUOUS, "mixed_or_unrecognized_scope")
        if re.search(r"[,;]|\b(?:pero|but|and|y)\b", text[:regions[0].start()]):
            return Interpretation(Status.AMBIGUOUS, "multiple_actions_with_scope")
        scope = Scope.SELECTION
        text = region.sub("", text)
    # Intensity is output blending, accepted only at the end to avoid losing scope.
    blend = default_blend
    strength = re.search(r"\s+(?:al|at) (\d+(?:\.\d+)?)\s*%[.!]?$", text)
    if strength:
        blend = float(strength[1]) / 100
        text = text[:strength.start()]
    elif re.search(r"\d|%", text):
        return Interpretation(Status.AMBIGUOUS, "unrecognized_intensity")
    if re.search(r"\b(?:suavemente|ligeramente|slightly|gently)\b", text):
        if strength:
            return Interpretation(Status.AMBIGUOUS, "conflicting_intensity")
        blend = 0.25
        text = re.sub(r"\b(?:suavemente|ligeramente|slightly|gently)\b", "", text)
    parts = re.split(r"\s*(?:[,;.!]|\bpero\b|\bbut\b|\band\b|\by\b)\s*", text)
    actions: list[Task] = []
    preserve: list[Task] = []
    for part in parts:
        if not part.strip():
            continue
        part = re.sub(rf"\s+{_SUBJECT}$", "", part.strip())
        part = re.sub(r"\s+", " ", part).strip()
        parsed = _action(part)
        if parsed is None:
            return Interpretation(Status.AMBIGUOUS, "unrecognized_clause")
        task, keep = parsed
        target = preserve if keep else actions
        if task not in target:
            target.append(task)
    if set(actions) & set(preserve):
        return Interpretation(Status.AMBIGUOUS, "contradictory_instruction")
    if not actions:
        return Interpretation(Status.NO_CHANGE if preserve else Status.AMBIGUOUS,
                              "preservation_only" if preserve else "no_action")
    try:
        request = Request(tuple(actions), tuple(preserve), scope, blend, PARSER_VERSION)
    except (ValueError, TypeError):
        return Interpretation(Status.AMBIGUOUS, "invalid_request")
    if scope == Scope.SELECTION and not has_selection:
        return Interpretation(Status.NEEDS_SELECTION, "selection_required", request)
    return Interpretation(Status.READY, "recognized_bounded_instruction", request)
