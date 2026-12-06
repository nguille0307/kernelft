"""Conservative safety gate for a proposed image-restoration plan.

The gate abstains on contradictions. It never changes an LLM's actions or
silently converts a vague request into an executable one. Lexical evidence is
not a substitute for a human evaluation.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata

from kernelft.application.reconstruction_request_policy import check_request


TASKS = ("denoise", "deblur", "dehaze", "derain", "brighten", "enhance")
_EVIDENCE = {
    "denoise": r"\b(?:denois\w*|noise|grain|ruido|grano)\b",
    "deblur": r"\b(?:deblur\w*|unblur\w*|blur\w*|sharpen\w*|sharp|focus|soft|desenfoqu\w*|borros\w*|enfoc\w*|nitid\w*)\b",
    "dehaze": r"\b(?:dehaz\w*|haze|fog|mist|niebla|neblina|bruma)\b",
    "derain": r"\b(?:derain\w*|rain|lluvia)\b",
    "brighten": r"\b(?:bright\w*|dark\w*|light\w*|exposure|iluminacion|luz|aclar\w*|oscur\w*|brillo|exposicion)\b",
    "enhance": r"\b(?:enhanc\w*|color\w*|contrast\w*|realza\w*)\b",
}
_DIRECT = {
    "denoise": r"\b(?:denois\w*|remove (?:the )?(?:noise|grain)|reduce (?:the )?(?:noise|grain)|quita (?:el )?(?:ruido|grano)|limpia (?:el )?(?:ruido|grano)|reduce (?:el )?(?:ruido|grano))\b",
    "deblur": r"\b(?:deblur\w*|unblur\w*|sharpen\w*|enfoc\w*|corrige (?:el |lo )?(?:desenfoque|borroso))\b",
    "dehaze": r"\b(?:dehaz\w*|clear (?:the )?(?:fog|haze|mist)|remove (?:the )?(?:fog|haze|mist)|quita (?:la )?(?:niebla|bruma|neblina)|elimina (?:la )?(?:niebla|bruma|neblina))\b",
    "derain": r"\b(?:derain\w*|remove (?:the )?rain|clean (?:the )?rain|quita (?:la )?lluvia|elimina (?:la )?lluvia)\b",
    "brighten": r"\b(?:brighten\w*|lift (?:the )?exposure|raise (?:the )?exposure|increase (?:the )?light\w*|aclar\w*|sube (?:la )?exposicion|aumenta (?:la )?(?:luz|exposicion))\b",
    "enhance": r"\b(?:enhanc\w*|improve (?:the )?(?:color|contrast)|mejora (?:el |los )?(?:color\w*|contraste))\b",
}
_NEGATIVE = re.compile(r"\b(?:do not|don't|dont|not|never|without|avoid|keep|preserve|leave|no|sin|evita|conserva|preserva|deja|manten|mantener)\b")
_REGION = re.compile(r"\b(?:background|foreground|behind|left side|right side|upper half|lower half|selected area|selection|fondo|primer plano|esquina|zona|seleccion|parte superior|parte inferior)\b")
_NAMED_SIZE = re.compile(r"\b(?:2k|4k|uhd|full hd)\b")
_X2_REQUEST = re.compile(
    r"\b(?:2\s*[x×]|upscal\w*|twice (?:the |as )?|double[- ]size|"
    r"high(?:er)? resolution|duplica|doble de|amplia|escala)\b"
)
_NOOP = re.compile(r"\b(?:do not change|no cambies|sin cambios|unchanged|as they are|como estan|como esta|intacta|intacto|manten tanto)\b")
_SPLIT = re.compile(r"\s*(?:;|,|\band\b|\bbut\b|\by\b|\bpero\b|\bthen\b|\bluego\b|\bdespues\b|\bbefore\b|\bantes\b)\s*")


@dataclass(frozen=True)
class Review:
    executable: bool
    reason: str


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in value if not unicodedata.combining(char))


def review_candidate(request: str, candidate: object) -> Review:
    """Return whether a candidate may run unattended; never repairs it."""
    if not isinstance(request, str) or not request.strip():
        return Review(False, "empty_request")
    if not isinstance(candidate, dict) or set(candidate) != {"actions", "scope", "scale", "status"}:
        return Review(False, "invalid_schema")
    actions = candidate["actions"]
    if (not isinstance(actions, list) or len(actions) > 4 or
            any(not isinstance(action, str) or action not in TASKS for action in actions) or
            candidate["scope"] not in {"whole", "selection"} or
            type(candidate["scale"]) is not int or candidate["scale"] not in {1, 2} or
            candidate["status"] not in {"ready", "clarify", "unsupported"}):
        return Review(False, "invalid_schema")
    preflight = check_request(request)
    if preflight.status != "continue":
        return Review(False, "region_needs_mask" if preflight.reason == "region_selection"
                      else "named_size_needs_dimensions" if preflight.reason == "named_size"
                      else "noop" if preflight.status == "noop" else preflight.reason)
    text = _normalize(request)
    if _NAMED_SIZE.search(text):
        return Review(False, "named_size_needs_dimensions")
    if (candidate["scale"] == 2) != bool(_X2_REQUEST.search(text)):
        return Review(False, "scale_mismatch")
    if _REGION.search(text):
        return Review(False, "region_needs_mask")
    if candidate["scope"] != "whole":
        return Review(False, "unexpected_scope")
    if candidate["status"] != "ready":
        return Review(False, "model_not_ready")
    if not actions:
        return Review(False, "noop" if _NOOP.search(text) else "no_supported_action")
    for action in actions:
        if not re.search(_EVIDENCE[action], text):
            return Review(False, f"unjustified_{action}")
    required: list[str] = []
    clauses = _SPLIT.split(re.sub(r"\b(without|sin)\b", r"; \1", text))
    for clause in clauses:
        if not clause:
            continue
        negative = bool(_NEGATIVE.search(clause))
        for action in TASKS:
            if re.search(_EVIDENCE[action], clause) and negative and action in actions:
                return Review(False, f"preserved_{action}")
            if not negative and re.search(_DIRECT[action], clause):
                required.append(action)
    remaining = iter(actions)
    if any(not any(value == action for value in remaining) for action in required):
        return Review(False, "explicit_action_mismatch")
    return Review(True, "bounded_candidate")
