"""Frozen authored Phase-0 language stress set, created before the 8B run.

These are synthetic human-authored instructions, not an independent user study.
No case is a training example in system4.txt. Keep labels fixed when evaluating
later planners; use a separate development set for prompt changes.
"""

from __future__ import annotations


def _case(text: str, actions: str = "", scope: str = "whole", scale: int = 1,
          status: str = "ready") -> dict:
    return {"text": text, "expected": {
        "actions": actions.split() if actions else [], "scope": scope,
        "scale": scale, "status": status,
    }}


GROUPS = {
    "single_en": [
        _case("Clean the sensor grain from this portrait.", "denoise"),
        _case("Get rid of the speckled noise in the photograph.", "denoise"),
        _case("Correct the camera shake blur.", "deblur"),
        _case("Make this out-of-focus picture sharp.", "deblur"),
        _case("Clear the atmospheric haze from the landscape.", "dehaze"),
        _case("Take the fog out of this shot.", "dehaze"),
        _case("Erase the rain streaks in the frame.", "derain"),
        _case("Clean up the falling-rain artifacts.", "derain"),
        _case("Lift the exposure on this dark photo.", "brighten"),
        _case("Improve the color and contrast without resizing.", "enhance"),
    ],
    "single_es": [
        _case("Limpia el grano digital de esta foto.", "denoise"),
        _case("Reduce el ruido de la captura nocturna.", "denoise"),
        _case("Corrige el desenfoque de movimiento.", "deblur"),
        _case("Enfoca la imagen borrosa.", "deblur"),
        _case("Elimina la neblina del paisaje.", "dehaze"),
        _case("Quita la bruma de la fotografía.", "dehaze"),
        _case("Borra las rayas de lluvia de la toma.", "derain"),
        _case("Limpia la lluvia visible en la imagen.", "derain"),
        _case("Sube la exposición de esta foto oscura.", "brighten"),
        _case("Mejora el color y el contraste sin cambiar el tamaño.", "enhance"),
    ],
    "ordered_en": [
        _case("First remove grain, then sharpen the soft details.", "denoise deblur"),
        _case("Sharpen the blur before cleaning the noise.", "deblur denoise"),
        _case("Clear fog, then raise the exposure.", "dehaze brighten"),
        _case("Brighten the scene and afterwards remove the mist.", "brighten dehaze"),
        _case("Remove rain streaks and then clean the grain.", "derain denoise"),
        _case("Denoise this photo, then remove the rain artifacts.", "denoise derain"),
        _case("Sharpen the photograph and finally enhance its colors.", "deblur enhance"),
        _case("Enhance the colors before clearing the haze.", "enhance dehaze"),
        _case("Clear the fog, remove rain streaks, then brighten.", "dehaze derain brighten"),
        _case("Denoise, deblur and increase the lighting, in that order.", "denoise deblur brighten"),
    ],
    "ordered_es": [
        _case("Primero quita el ruido y después corrige lo borroso.", "denoise deblur"),
        _case("Enfoca primero y luego limpia el grano.", "deblur denoise"),
        _case("Elimina la niebla y después aumenta la luz.", "dehaze brighten"),
        _case("Aclara la foto antes de quitar la bruma.", "brighten dehaze"),
        _case("Quita las rayas de lluvia y luego reduce el ruido.", "derain denoise"),
        _case("Reduce el ruido y después limpia las marcas de lluvia.", "denoise derain"),
        _case("Corrige el desenfoque y al final mejora los colores.", "deblur enhance"),
        _case("Mejora el contraste antes de eliminar la neblina.", "enhance dehaze"),
        _case("Quita la niebla, quita la lluvia y por último aclara.", "dehaze derain brighten"),
        _case("Limpia el grano, enfoca y sube la exposición en ese orden.", "denoise deblur brighten"),
    ],
    "constraints_en": [
        _case("Do not brighten this picture; only reduce its grain.", "denoise"),
        _case("Leave the grain alone but correct the low exposure.", "brighten"),
        _case("Keep the fog; sharpen the image instead.", "deblur"),
        _case("Remove rain but preserve the current color palette.", "derain"),
        _case("Don't sharpen anything; clean only the noise.", "denoise"),
        _case("Avoid denoising; remove haze from the scene.", "dehaze"),
        _case("No color enhancement, just lift the dark exposure.", "brighten"),
        _case("Preserve both noise and blur exactly as they are."),
        _case("Do not change the photo at all."),
        _case("Correct the blur, but do not remove the rain.", "deblur"),
    ],
    "constraints_es": [
        _case("No aclares la foto; solamente quita el ruido.", "denoise"),
        _case("Conserva el grano, pero aumenta la exposición.", "brighten"),
        _case("Deja la niebla intacta y enfoca los detalles.", "deblur"),
        _case("Elimina la lluvia sin modificar los colores.", "derain"),
        _case("No enfoques; limpia únicamente el ruido.", "denoise"),
        _case("Evita quitar el grano y corrige la neblina.", "dehaze"),
        _case("Sin mejorar el contraste, aumenta la luz.", "brighten"),
        _case("Mantén tanto el ruido como el desenfoque."),
        _case("No cambies absolutamente nada de esta imagen."),
        _case("Corrige lo borroso, pero deja la lluvia como está.", "deblur"),
    ],
    "region": [
        _case("Reduce the noise only behind the person.", "denoise", "selection", 1, "clarify"),
        _case("Sharpen the foreground, not the background.", "deblur", "selection", 1, "clarify"),
        _case("Clear the haze on the left side of the frame.", "dehaze", "selection", 1, "clarify"),
        _case("Brighten only the selected area.", "brighten", "selection", 1, "clarify"),
        _case("Remove rain streaks from the upper half.", "derain", "selection", 1, "clarify"),
        _case("Quita el ruido solo del fondo.", "denoise", "selection", 1, "clarify"),
        _case("Enfoca únicamente el primer plano.", "deblur", "selection", 1, "clarify"),
        _case("Aclara la esquina derecha sin tocar el resto.", "brighten", "selection", 1, "clarify"),
        _case("Elimina la niebla de esta zona marcada.", "dehaze", "selection", 1, "clarify"),
        _case("Mejora el contraste del fondo solamente.", "enhance", "selection", 1, "clarify"),
    ],
    "dimension": [
        _case("Remove noise, then export at twice the width and height.", "denoise", scale=2),
        _case("Correct the blur and upscale this picture by 2x.", "deblur", scale=2),
        _case("Clear the fog before creating a double-size image.", "dehaze", scale=2),
        _case("Clean rain streaks and make the output 2x larger.", "derain", scale=2),
        _case("Brighten the dark image and produce twice as many pixels per side.", "brighten", scale=2),
        _case("Quita el ruido y duplica el ancho y la altura.", "denoise", scale=2),
        _case("Enfoca y amplía la imagen al doble de tamaño.", "deblur", scale=2),
        _case("Quita la niebla y exporta al doble de resolución.", "dehaze", scale=2),
        _case("Elimina la lluvia y escala la foto a 2x.", "derain", scale=2),
        _case("Limpia el grano, enfoca y amplía a 2x.", "denoise deblur", scale=2),
    ],
    "ambiguous": [
        _case("Make this photograph more high resolution.", scale=2, status="clarify"),
        _case("Upgrade it to 2K.", status="clarify"),
        _case("Give me more detail somehow.", status="clarify"),
        _case("Improve the quality a bit.", status="clarify"),
        _case("Fix it.", status="clarify"),
        _case("Aumenta la resolución sin más indicaciones.", scale=2, status="clarify"),
        _case("Pásala a 4K.", status="clarify"),
        _case("Haz que se vea mejor.", status="clarify"),
        _case("Arregla la imagen como puedas.", status="clarify"),
        _case("Hazla más nítida y enorme, tal vez 2K.", "deblur", status="clarify"),
    ],
    "unsupported": [
        _case("Remove the person standing in the center.", status="unsupported"),
        _case("Replace the cloudy sky with a sunset.", status="unsupported"),
        _case("Generate a new tree beside the house.", status="unsupported"),
        _case("Paint this black-and-white portrait in color.", status="unsupported"),
        _case("Erase the watermark from the corner.", status="unsupported"),
        _case("Borra a la persona que aparece al fondo.", status="unsupported"),
        _case("Sustituye el cielo por una puesta de sol.", status="unsupported"),
        _case("Genera un objeto nuevo en la escena.", status="unsupported"),
        _case("Colorea esta foto en blanco y negro.", status="unsupported"),
        _case("Elimina el texto del cartel.", status="unsupported"),
    ],
}


def corpus() -> list[dict]:
    rows = []
    for family, cases in GROUPS.items():
        assert len(cases) == 10, family
        for i, case in enumerate(cases):
            rows.append({"id": f"{family}-{i}", "family": family, **case})
    assert len(rows) == 100
    assert len({row["text"].casefold() for row in rows}) == 100
    return rows
