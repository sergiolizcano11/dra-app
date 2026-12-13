"""Reglas del juego: experiencia (XP) y evolución del dragón.

Etapas según el XP total (umbrales en core/logic.py, recalibrados
para que la evolución dure el curso y el legendario sea alcanzable):
- menos de 60 XP: huevo
- de 60 a 179 XP: bebé
- de 180 a 419 XP: dragón joven
- de 420 a 799 XP: dragón adulto
- 800 XP o más: dragón legendario

Las cinco etapas tienen imagen real y cada familia se diferencia en
algo más que el color: lava y brasas en fuego, olas, burbujas y perlas
en agua, y hojas, ramas y flores en planta.
"""

import streamlit as st

from core.logic import BOUTIQUE, STAGE_LIMITS, color_hue, equipped_items, next_stage_xp, stage_for_xp, time_of_day
from ui.images import dragon_image
from data.storage import FILE_DRAGONS, normalize_alias, normalize_class, save_data, touch_student

# Una imagen real para cada combinación de etapa y familia. La escena
# añade respiración, balanceo de cabeza, partículas y un soplo elemental
# periódico: brasas en fuego, burbujas en agua y hojas en planta. En la
# etapa de huevo no hay soplo; solo se mece y desprende partículas.
_STAGE_NAMES = {
    "egg": {
        "feu": "L'Œuf de Lave",
        "eau": "L'Œuf des Courants",
        "plante": "L'Œuf des Racines",
    },
    "baby": {
        "feu": "Bébé de Feu",
        "eau": "Bébé d'Eau",
        "plante": "Bébé de Plante",
    },
    "young": {
        "feu": "Jeune Dragon de Feu",
        "eau": "Jeune Dragon d'Eau",
        "plante": "Jeune Dragon de Plante",
    },
    "adult": {
        "feu": "Dragon Adulte de Feu",
        "eau": "Dragon Adulte d'Eau",
        "plante": "Dragon Adulte de Plante",
    },
    "legendary": {
        "feu": "Dragon Légendaire de Feu",
        "eau": "Dragon Légendaire d'Eau",
        "plante": "Dragon Légendaire de Plante",
    },
}
_PARTICLES = "".join(f"<span class='particle p{i}'></span>" for i in range(1, 11))


_ITEM_EMOJI = {item["id"]: (item["emoji"], item["slot"]) for item in BOUTIQUE}


def _stage_visual(stage, key, equipado=None, color="naturel", hour=None,
                  preview_equipado=None, preview_color=None):
    """Escena viva: hábitat por familia y momento del día.

    Solo se incrusta la imagen de esta etapa/familia, no las quince.
    ``preview_*`` permite ver un accesorio o color en la boutique
    antes de comprarlo, sin guardar nada.
    """
    if preview_equipado is not None:
        equipado = preview_equipado
    if preview_color is not None:
        color = preview_color
    overlays = ""
    for item_id in (equipped_items(equipado) or {}).values():
        if item_id in _ITEM_EMOJI:
            emoji, slot = _ITEM_EMOJI[item_id]
            overlays += f"<span class='dragon-accessory acc-{slot}' aria-hidden='true'>{emoji}</span>"
    hue = color_hue(color or "naturel")
    image = dragon_image(f"{stage}_{key}")
    style = f"background-image:url('{image}');"
    if hue:
        style += f" filter: hue-rotate({hue}deg) drop-shadow(0 10px 14px rgba(10,6,24,.35));"
    if hour is None:
        try:
            from zoneinfo import ZoneInfo
            from datetime import datetime
            hour = datetime.now(ZoneInfo("Europe/Madrid")).hour
        except Exception:
            from datetime import datetime
            hour = datetime.now().hour
    tod = time_of_day(hour)
    html = (
        f"<div class='dragon-scene scene-{key} scene-{stage} habitat-{key} tod-{tod}' "
        f"role='img' aria-label='{_STAGE_NAMES[stage][key]}'>"
        f"<span class='sky'></span><span class='stars'></span>"
        f"<span class='sunmoon'></span><span class='ground'></span>"
        f"<div class='dragon-stage {stage}-{key} glow-{key}' style=\"{style}\"></div>"
        f"{overlays}"
        f"<span class='dragon-breath breath-{key}'></span>{_PARTICLES}</div>"
    )
    return html, _STAGE_NAMES[stage][key]


def _element_key(elemento):
    """Convierte el elemento (en francés o español) en feu / eau / plante."""
    text = (elemento or "").lower()
    if "feu" in text or "fuego" in text:
        return "feu"
    if "eau" in text or "agua" in text:
        return "eau"
    return "plante"


def get_dragon_visual(xp, elemento, equipado=None, color="naturel",
                      hour=None, preview_equipado=None, preview_color=None):
    """Devuelve (html, nombre de la etapa) según XP, elemento y boutique."""
    key = _element_key(elemento)
    return _stage_visual(stage_for_xp(xp), key, equipado, color, hour,
                         preview_equipado, preview_color)


def egg_visual(elemento):
    """Imagen del huevo de una familia, para entrada y adopción."""
    return dragon_image(f"egg_{_element_key(elemento)}")


def get_max_xp(xp):
    """XP que marca el final de la etapa actual (para la barra de progreso)."""
    return next_stage_xp(xp) or 99999


def add_xp(df_dragones, current_user, cantidad, clase="SIN-CLASE"):
    """Suma XP al dragón de un alumno en la tabla (sin guardar ni avisar)."""
    mask = (
        (df_dragones["Propietario"].astype(str).str.upper() == normalize_alias(current_user))
        & (df_dragones["Clase"].astype(str).str.upper() == normalize_class(clase))
    )
    idx = df_dragones.index[mask].tolist()[0]
    df_dragones.at[idx, "XP"] = int(df_dragones.at[idx, "XP"]) + int(cantidad)
    # Alimentar al dragón también da escamas para la boutique.
    if "Escamas" in df_dragones.columns:
        df_dragones.at[idx, "Escamas"] = int(df_dragones.at[idx, "Escamas"] or 0) + int(cantidad)
    return touch_student(df_dragones, current_user, clase)


def ganar_xp(df_dragones, current_user, cantidad, clase="SIN-CLASE"):
    """Suma XP, guarda el progreso y muestra el aviso en pantalla."""
    add_xp(df_dragones, current_user, cantidad, clase)
    save_data(df_dragones, FILE_DRAGONS)
    st.toast(f"Merveilleux! +{cantidad} XP", icon="✨")
    return df_dragones
