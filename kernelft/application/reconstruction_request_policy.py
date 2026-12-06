"""Fast, conservative preflight for free-text image-restoration requests.

This layer handles requests that must not reach a visual model unchanged. It
does not choose a restoration task; a language planner remains responsible for
that. All checks are local and operate only on the instruction string.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True, slots=True)
class RequestDecision:
    status: str  # continue, clarify, unsupported, or noop
    reason: str
    message: str


def _plain(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", value).strip()


_REMOVAL_TARGET = re.compile(
    r"\b(?:remove|erase|delete|borrar?|borra|elimina|eliminar|quita|quitar)\s+"
    r"(?:(?:the|a|an|el|la|los|las|a la|al)\s+)?(?P<target>[a-z]+)\b"
)
_RESTORATIVE_ADDITION = re.compile(
    r"\b(?:add|agrega|agregar|anade|anadir|put|pon|poner)\s+"
    r"(?:(?:more|some|extra|mas|un poco de|a bit of)\s+)?"
    r"(?:light|lighting|brightness|exposure|contrast|color|colour|saturation|"
    r"sharpness|luz|iluminacion|brillo|exposicion|contraste|color|saturacion|nitidez|"
    r"resolution|resolucion)\b"
)
_ADDITION_PHRASE = re.compile(
    r"\b(?:add|agrega|agregar|anade|anadir|put|pon|poner)\b"
    r"(?:\s+(?:more|some|extra|mas|un poco de|a bit of))?\s+[a-z]+"
)
_RESTORABLE_TARGET = frozenset({
    "noise", "grain", "blur", "blurriness", "haze", "fog", "mist", "rain", "raindrops",
    "darkness", "ruido", "grano", "desenfoque", "borrosidad", "niebla", "neblina",
    "bruma", "lluvia", "oscuridad",
})
_RAIN_STREAKS = re.compile(r"\b(?:rayas de lluvia|streaks of rain|rain streaks)\b")
_REPLACEMENT = re.compile(r"\b(?:replace|substitute|sustituye|sustituir|reemplaza|reemplazar)\b")
_GENERATION = re.compile(r"\b(?:generate|generating|genera|generar|inpaint|invent|inventar)\b")
_COLORIZATION = re.compile(r"\b(?:colorize|colourise|coloring|colorea|colorear|paint|pinta|pintar)\b")
_POSE_ACTION = re.compile(
    r"\b(?:move|moves|moving|walk|walks|walking|jump|jumps|jumping|"
    r"turn|turns|turning|bend|bends|bending|step|steps|stepping|"
    r"fall|falls|falling|fly|flies|flying|swim|swims|swimming|"
    r"climb|climbs|climbing|feed|feeds|feeding|spread|spreading|"
    r"pull|pulls|pulling|reach|reaches|reaching|crash|crashes|crashing|"
    r"leap|leaps|leaping|hug|hugs|hugging|hang|hangs|hanging|"
    r"land|lands|landing|drive|drives|driving|rotate|rotating|pose|reposition|"
    r"mover|mueve|moviendo|caminar|camina|caminando|saltar|salta|saltando|"
    r"girar|gira|girando|volar|vuela|volando|nadar|nadando|"
    r"trepar|trepa|trepando|abrazar|abraza|abrazando)\b"
)
_BODY_POSE = re.compile(r"\b(?:put|move|raise|lower|lift)\b.{0,35}\b(?:arm|hand|tail|leg|head|wing|trunk)\b|\blook back\b")
_LIGHT_ACTION = re.compile(
    r"\b(?:turn|sube)\s+(?:up\s+)?(?:the\s+)?"
    r"(?:brightness|exposure|light|lighting|brillo|luz|exposicion)\b"
)
_EXTERNAL = re.compile(r"https?://|www\.|[{}<>`]|\b(?:powershell|shell|script|download|upload|descargar|enviar archivo)\b")
_NAMED_SIZE = re.compile(r"\b(?:2k|4k|8k|uhd|full hd)\b")
_REGION = re.compile(
    r"\b(?:background|foreground|behind|left side|right side|upper half|lower half|"
    r"selected area|selection|fondo|primer plano|esquina|zona|seleccion|"
    r"parte superior|parte inferior)\b"
)
_RESTORE_CUE = re.compile(
    r"\b(?:denois\w*|noise|grain|ruido|grano|deblur\w*|unblur\w*|blur\w*|"
    r"sharpen\w*|sharp|focus|soft|desenfoqu\w*|borros\w*|enfoc\w*|nitid\w*|"
    r"dehaz\w*|haze|fog|mist|niebla|neblina|bruma|derain\w*|rain|lluvia|"
    r"bright\w*|dark\w*|light\w*|exposure|iluminacion|luz|aclar\w*|"
    r"oscur\w*|brillo|exposicion|enhanc\w*|color\w*|contrast\w*|realza\w*)\b"
)
_RESOLUTION = re.compile(
    r"\b(?:resolution|resolucion|upscale|upscal\w*|amplia\w*|ampliar|"
    r"double.size|doble de (?:tamano|resolucion)|twice (?:the )?(?:width|height|pixels))\b|"
    r"\b[234]\s*[x×]\b"
)
_NOOP = re.compile(
    r"\b(?:do not change|leave (?:it|the photo|the image) (?:alone|unchanged)|"
    r"keep (?:it|the photo|the image) unchanged|no cambies|sin cambios|"
    r"conserva la imagen sin cambios|mant[eé]n tanto|preserve both|preserva tanto)\b"
)
_VAGUE = re.compile(
    r"\b(?:fix it|improve (?:the )?quality|more detail somehow|"
    r"make (?:it|the image|the photo|this photograph) (?:look )?better|"
    r"haz que se vea mejor|arregla (?:la imagen|la foto) como puedas)\b"
)
_OTHER_EDIT = re.compile(
    r"\b(?:make|let|have|put|pick|shift|align|arrange|change|move|"
    r"push|tilt|knock|ride|overtake|shorten|bow|reposition|modify|"
    r"haz|hacer|deja que|pon|mueve|cambia|alinea|acomoda)\b"
)
_POSITIVE_EDIT = re.compile(
    r"\b(?:remove|reduce|clean|correct|fix|clear|sharpen|deblur|denoise|dehaze|derain|"
    r"brighten|enhance|increase|lift|raise|quita|elimina|reduce|limpia|corrige|"
    r"enfoca|aclara|mejora|aumenta|sube|realza)\b"
)


def normalize_restoration_prompt(prompt: str) -> str:
    """Correct narrow, high-confidence task typos before preflight and inference."""
    if not isinstance(prompt, str):
        return prompt
    return re.sub(r"\benhace\b", "enhance", prompt, flags=re.IGNORECASE)


def check_request(prompt: str, *, has_selection: bool = False) -> RequestDecision:
    """Classify only hard boundaries; never infer an action from a vague goal."""
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 4096:
        return RequestDecision("clarify", "empty_or_long", "Describe the image change in a shorter instruction.")
    text = _plain(normalize_restoration_prompt(prompt))
    if _EXTERNAL.search(text):
        return RequestDecision("unsupported", "external_action", "Only image restoration is available here.")
    removed = _REMOVAL_TARGET.search(text)
    action_text = re.sub(r"\bfalling[- ]rain\b", "rain", text)
    unsupported_addition = any(
        not _RESTORATIVE_ADDITION.fullmatch(match.group())
        for match in _ADDITION_PHRASE.finditer(text)
    )
    pose_text = _LIGHT_ACTION.sub("", action_text)
    if ((removed is not None and removed.group("target") not in _RESTORABLE_TARGET
         and not (removed.group("target") in {"rayas", "streaks"} and
                  _RAIN_STREAKS.search(text[removed.start():removed.start() + 80])))
            or unsupported_addition
            or _REPLACEMENT.search(text)
            or _GENERATION.search(text) or _COLORIZATION.search(text)
            or _POSE_ACTION.search(pose_text) or _BODY_POSE.search(pose_text)):
        return RequestDecision("unsupported", "unsupported_edit", "This model cannot remove, replace, generate or recolor objects.")
    if _NAMED_SIZE.search(text):
        return RequestDecision("clarify", "named_size", "Specify a 2× scale instead of 2K/4K, and name the defect to restore.")
    if _REGION.search(text) and not _RESTORE_CUE.search(text) and _OTHER_EDIT.search(text):
        return RequestDecision("unsupported", "unsupported_edit", "This model supports restoration, not object or scene edits.")
    if _REGION.search(text) and not has_selection:
        return RequestDecision("clarify", "region_selection", "Select the region to change before running this instruction.")
    if _NOOP.search(text) and not _POSITIVE_EDIT.search(text):
        return RequestDecision("noop", "unchanged", "No image change was requested.")
    if _RESOLUTION.search(text) and not _RESTORE_CUE.search(text):
        return RequestDecision("clarify", "resolution_without_restoration", "Specify which defect to fix before increasing pixel dimensions.")
    if not _RESTORE_CUE.search(text):
        if _VAGUE.search(text):
            return RequestDecision("clarify", "restoration_unspecified", "Specify what to restore, such as noise, blur, haze, rain, lighting or color.")
        if _OTHER_EDIT.search(text):
            return RequestDecision("unsupported", "unsupported_edit", "This model supports restoration, not object or scene edits.")
        return RequestDecision("clarify", "restoration_unspecified", "Specify what to restore, such as noise, blur, haze, rain, lighting or color.")
    return RequestDecision("continue", "bounded_request", "")


def requests_resolution(prompt: str) -> bool:
    """Whether the prompt asks for a dimensional or resolution outcome."""
    return isinstance(prompt, str) and bool(_RESOLUTION.search(_plain(prompt)))
