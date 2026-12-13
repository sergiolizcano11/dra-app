"""Reglas del juego: experiencia (XP) y evolución del dragón.

Etapas según el XP total:
- menos de 100 XP: huevo (imagen real según el elemento)
- de 100 a 299 XP: bebé (imagen real según el elemento)
- de 300 a 599 XP: dragón joven
- de 600 a 999 XP: dragón adulto
- 1000 XP o más: dragón legendario

Las cinco etapas tienen imagen real y cada familia se diferencia en
algo más que el color: lava y brasas en fuego, olas, burbujas y perlas
en agua, y hojas, ramas y flores en planta.
"""

import streamlit as st

from data.storage import FILE_DRAGONS, normalize_alias, normalize_class, save_data, touch_student

# XP necesario para pasar a la siguiente etapa.
STAGE_LIMITS = [100, 300, 600, 1000]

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


def _stage_visual(stage, key):
    html = (
        f"<div class='dragon-scene scene-{key} scene-{stage}' role='img' "
        f"aria-label='{_STAGE_NAMES[stage][key]}'>"
        f"<div class='dragon-stage {stage}-{key} glow-{key}'></div>"
        f"<span class='dragon-breath breath-{key}'></span>{_PARTICLES}</div>"
    )
    return html, _STAGE_NAMES[stage][key]


_STAGE_VISUALS = {
    stage: {key: _stage_visual(stage, key) for key in ("feu", "eau", "plante")}
    for stage in ("egg", "baby", "young", "adult", "legendary")
}


def _element_key(elemento):
    """Convierte el elemento (en francés o español) en feu / eau / plante."""
    text = (elemento or "").lower()
    if "feu" in text or "fuego" in text:
        return "feu"
    if "eau" in text or "agua" in text:
        return "eau"
    return "plante"


def get_dragon_visual(xp, elemento):
    """Devuelve (html, nombre de la etapa) según el XP y el elemento."""
    key = _element_key(elemento)
    if xp < 100:
        stage = "egg"
    elif xp < 300:
        stage = "baby"
    elif xp < 600:
        stage = "young"
    elif xp < 1000:
        stage = "adult"
    else:
        stage = "legendary"
    return _STAGE_VISUALS[stage][key]


def get_max_xp(xp):
    """XP que marca el final de la etapa actual (para la barra de progreso)."""
    if xp < 100:
        return 100
    if xp < 300:
        return 300
    if xp < 600:
        return 600
    if xp < 1000:
        return 1000
    return 99999


def add_xp(df_dragones, current_user, cantidad, clase="SIN-CLASE"):
    """Suma XP al dragón de un alumno en la tabla (sin guardar ni avisar)."""
    mask = (
        (df_dragones["Propietario"].astype(str).str.upper() == normalize_alias(current_user))
        & (df_dragones["Clase"].astype(str).str.upper() == normalize_class(clase))
    )
    idx = df_dragones.index[mask].tolist()[0]
    df_dragones.at[idx, "XP"] = int(df_dragones.at[idx, "XP"]) + int(cantidad)
    return touch_student(df_dragones, current_user, clase)


def ganar_xp(df_dragones, current_user, cantidad, clase="SIN-CLASE"):
    """Suma XP, guarda el progreso y muestra el aviso en pantalla."""
    add_xp(df_dragones, current_user, cantidad, clase)
    save_data(df_dragones, FILE_DRAGONS)
    st.toast(f"Merveilleux! +{cantidad} XP", icon="✨")
    return df_dragones
