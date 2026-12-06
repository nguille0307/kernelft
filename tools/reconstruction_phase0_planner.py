"""Research-only, conservative ES/EN planner for InstructIR's existing weights.

This is an inspectable grammar, not a general text encoder. It never silently
turns an unknown clause into an image operation. It is not imported by KernelFT.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True, slots=True)
class Step:
    task: str
    model_prompt: str


@dataclass(frozen=True, slots=True)
class Plan:
    status: str
    reason: str
    steps: tuple[Step, ...] = ()
    scope: str = "whole_image"
    output_scale: int = 1
    scale_proposed: bool = False


MODEL_PROMPTS = {
    "denoise": "Remove the noise from this photo.",
    "deblur": "Sharpen this blurry photo.",
    "dehaze": "Remove the haze from this photo.",
    "derain": "Remove the rain streaks from this photo.",
    "brighten": "Increase the illumination of this dark photo.",
    "enhance": "Enhance the colors and contrast of this photo.",
    "super_resolution": "Improve the resolution and details of this image.",
}

_VERB_REMOVE = r"(?:remove|removing|reduce|clean|eliminate|fix|quita|quitar|quitando|elimina|eliminar|reduce|reducir|limpia|limpiar|corrige|corregir)"
_OBJECT = {
    "denoise": r"(?:noise|grain|ruido|grano)",
    "deblur": r"(?:blur|blurriness|desenfoque|borrosidad|borroso)",
    "dehaze": r"(?:haze|fog|mist|niebla|neblina|bruma)",
    "derain": r"(?:rain|rain streaks|lluvia|rayas de lluvia)",
}
_DIRECT = {
    "denoise": r"(?:denoise|desruidar)",
    "deblur": r"(?:deblur|unblur|sharpen|enfoca|enfocar)",
    "dehaze": r"(?:dehaze)",
    "derain": r"(?:derain)",
    "brighten": r"(?:brighten|lighten|aclara|aclarar)",
    "enhance": r"(?:enhance|retouch|realza|realzar)",
}
_LIGHT = r"(?:light|lighting|brightness|exposure|iluminacion|luz|brillo|exposicion)"
_RESOLUTION = re.compile(
    r"\b(?:make it high resolution|make it higher resolution|upgrade it high to resolution|"
    r"high resolution|higher resolution|improve (?:the )?resolution|"
    r"increase (?:the )?resolution|upgrade (?:the )?resolution|"
    r"upscale|super resolution|alta resolucion|mayor resolucion|"
    r"mejora (?:la )?resolucion|aumenta (?:la )?resolucion)\b"
)
_SCALE = re.compile(r"\b(?:at |to |a |al |export at |export a )?([234])\s*[x×]\b")
_UNCLEAR_SIZE = re.compile(r"\b(?:2k|4k|uhd|full hd)\b")
_SCOPE = re.compile(r"\b(?:the |el |la )?(?:background|fondo|selection|seleccion)\b")
_UNSUPPORTED = re.compile(
    r"\b(?:inpaint|object|person|people|face|sky|skin|objeto|persona|personas|cara|cielo|piel|"
    r"colorize|recolor|replace|delete|borrar|reemplazar|sustituir)\b"
)
_EXTERNAL = re.compile(
    r"https?://|www\.|[/\\]|[{}<>`]|\b(?:powershell|cmd|shell|python|exec|script|"
    r"archivo|file|carpeta|folder|download|descarga|upload|enviar)\b"
)
_NEGATION = re.compile(r"^(?:do not|don't|dont|never|no|nunca|sin)\s+")
_FILLERS = re.compile(
    r"\b(?:please|por favor|this|the|my|it|image|photo|picture|foto|imagen|fotografia|"
    r"esta|este|la|el|lo|mi|de|en|a|from|in|on|only|solo|solamente|"
    r"more|mas|muy|mucho|really|super|slightly|ligeramente|then|luego)\b"
)
_JOIN = re.compile(r"\s*(?:,|;|\band\b|\by\b|\bthen\b|\bluego\b|\bbut\b|\bpero\b)\s*")


def _normalize(prompt: str) -> str:
    text = unicodedata.normalize("NFKC", prompt).casefold().replace("’", "'")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip()


def _parse_clause(clause: str, carry_verb: str | None) -> tuple[str | None, str | None]:
    """Full-clause task match, with verb carry for 'remove noise and blur'."""
    clause = clause.strip(" .!?")
    if not clause:
        return None, carry_verb
    for task, direct in _DIRECT.items():
        hit = re.match(rf"^{direct}\b", clause)
        if hit:
            rest = _FILLERS.sub(" ", clause[hit.end():])
            if task == "deblur":
                rest = re.sub(r"\b(?:blurry|borrosa|borroso)\b", " ", rest)
            if task == "denoise":
                rest = re.sub(r"\b(?:noisy|ruidosa|ruidoso)\b", " ", rest)
            if not rest.strip():
                return task, None
    for task, noun in _OBJECT.items():
        hit = re.fullmatch(rf"(?P<verb>{_VERB_REMOVE})\s+(?:(?:the|el|la|lo|los|las)\s+)?{noun}(?:\s+(?:streaks|de movimiento))?", clause)
        if hit:
            return task, hit.group("verb")
        if carry_verb and re.fullmatch(rf"(?:(?:the|el|la|lo|los|las)\s+)?{noun}", clause):
            return task, carry_verb
    if re.fullmatch(rf"(?:put|add|increase|improve|raise|pon|poner|anade|agrega|aumenta|mejora|sube)\s+(?:more|mas|the|la|el)?\s*{_LIGHT}", clause):
        return "brighten", None
    if re.fullmatch(r"(?:enhance|improve|mejora|realza)\s+(?:(?:the|la|los|el)\s+)?(?:colors?|colores?|contrast|contraste)", clause):
        return "enhance", None
    return None, None


def plan_instruction(prompt: str, *, has_selection: bool = False) -> Plan:
    if not isinstance(prompt, str) or not prompt.strip():
        return Plan("ambiguous", "empty_instruction")
    if len(prompt) > 4096 or any(unicodedata.category(c) in {"Cc", "Cf"} and c not in "\n\t" for c in prompt):
        return Plan("unsupported", "invalid_instruction")
    text = _normalize(prompt)
    if _EXTERNAL.search(text):
        return Plan("unsupported", "external_action")
    if _UNSUPPORTED.search(text):
        return Plan("unsupported", "unsupported_image_edit")
    if _NEGATION.search(text) or re.search(r"\b(?:without|do not|don't|dont|never|no|nunca|sin|keep|preserve|conserva|mantener)\b", text):
        return Plan("ambiguous", "negative_or_preservation_constraint")
    if _UNCLEAR_SIZE.search(text):
        return Plan("ambiguous", "size_name_needs_dimensions")
    scopes = _SCOPE.findall(text)
    scope = "selection" if scopes else "whole_image"
    if any(word in " ".join(scopes) for word in ("background", "fondo")):
        scope = "background_selection"
    if len(scopes) > 1:
        return Plan("ambiguous", "multiple_scopes", scope=scope)
    text = _SCOPE.sub(" ", text)
    text = re.sub(
        r"\b(?:(?:from|in|on|de|en)\s+)?(?:this|the|my|esta|este|la|el|mi)\s+"
        r"(?:image|photo|picture|imagen|foto|fotografia)\b", " ", text,
    )
    text = re.sub(r"\b(?:from|in|on|de|en|del)(?:\s+(?:this|the|esta|este|el|la))?\s*$", " ", text)
    scale_hits = [int(match.group(1)) for match in _SCALE.finditer(text)]
    if len(set(scale_hits)) > 1:
        return Plan("ambiguous", "conflicting_scales", scope=scope)
    scale = scale_hits[0] if scale_hits else 1
    if scale_hits and scale != 2:
        return Plan("unsupported", "only_x2_validated", scope=scope,
                    output_scale=scale)
    resolution_goal = bool(_RESOLUTION.search(text) or scale_hits)
    # A numeric scale without an intent word is still a resolution request.
    text = _SCALE.sub(" ", text)
    text = _RESOLUTION.sub(" ", text)
    text = re.sub(r"\b(?:to|para|por|by|after|despues|and export|export|with|con)\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" .!?")
    actions: list[str] = []
    carry: str | None = None
    for clause in _JOIN.split(text):
        clause = clause.strip()
        if not clause:
            continue
        # Leading polite words are optional, but remaining words must match.
        clause = re.sub(r"^(?:please|por favor)\s+", "", clause)
        task, carry = _parse_clause(clause, carry)
        if task is None:
            return Plan("ambiguous", "unrecognized_clause", scope=scope,
                        output_scale=scale if scale_hits else (2 if resolution_goal else 1),
                        scale_proposed=resolution_goal and not scale_hits)
        actions.append(task)
    if not actions and not resolution_goal:
        return Plan("ambiguous", "no_supported_action", scope=scope)
    if resolution_goal and not scale_hits:
        scale = 2
    if scale > 1 and scope != "whole_image":
        return Plan("ambiguous", "regional_upscale_needs_separate_scope", scope=scope,
                    output_scale=scale, scale_proposed=resolution_goal and not scale_hits)
    if scale > 1 and not resolution_goal:
        return Plan("ambiguous", "scale_without_resolution_goal", scope=scope)
    steps = tuple(Step(task, MODEL_PROMPTS[task]) for task in actions)
    if scale > 1:
        steps += (Step("bicubic_x2" if scale == 2 else "bicubic_scale", ""),
                  Step("super_resolution", MODEL_PROMPTS["super_resolution"]))
    if scope != "whole_image" and not has_selection:
        return Plan("needs_selection", "selection_required", steps, scope, scale,
                    resolution_goal and not scale_hits)
    if resolution_goal and not actions:
        return Plan("needs_detail", "restoration_needs_clarification", steps, scope, scale,
                    not scale_hits)
    return Plan("ready", "bounded_plan", steps, scope, scale,
                resolution_goal and not scale_hits)
