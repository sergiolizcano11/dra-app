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

from data.storage import FILE_DRAGONS, save_data

# XP necesario para pasar a la siguiente etapa.
STAGE_LIMITS = [100, 300, 600, 1000]

# Una imagen real para cada combinación de etapa y familia.
_STAGE_VISUALS = {
    "egg": {
        "feu": ("<div class='dragon-stage egg-feu glow-feu'></div>", "L'Œuf de Lave"),
        "eau": ("<div class='dragon-stage egg-eau glow-eau'></div>", "L'Œuf des Courants"),
        "plante": ("<div class='dragon-stage egg-plante glow-plante'></div>", "L'Œuf des Racines"),
    },
    "baby": {
        "feu": ("<div class='dragon-stage baby-feu glow-feu'></div>", "Bébé de Feu"),
        "eau": ("<div class='dragon-stage baby-eau glow-eau'></div>", "Bébé d'Eau"),
        "plante": ("<div class='dragon-stage baby-plante glow-plante'></div>", "Bébé de Plante"),
    },
    "young": {
        "feu": ("<div class='dragon-stage young-feu glow-feu'></div>", "Jeune Dragon de Feu"),
        "eau": ("<div class='dragon-stage young-eau glow-eau'></div>", "Jeune Dragon d'Eau"),
        "plante": ("<div class='dragon-stage young-plante glow-plante'></div>", "Jeune Dragon de Plante"),
    },
    "adult": {
        "feu": ("<div class='dragon-stage adult-feu glow-feu'></div>", "Dragon Adulte de Feu"),
        "eau": ("<div class='dragon-stage adult-eau glow-eau'></div>", "Dragon Adulte d'Eau"),
        "plante": ("<div class='dragon-stage adult-plante glow-plante'></div>", "Dragon Adulte de Plante"),
    },
    "legendary": {
        "feu": ("<div class='dragon-stage legendary-feu glow-feu'></div>", "Dragon Légendaire de Feu"),
        "eau": ("<div class='dragon-stage legendary-eau glow-eau'></div>", "Dragon Légendaire d'Eau"),
        "plante": ("<div class='dragon-stage legendary-plante glow-plante'></div>", "Dragon Légendaire de Plante"),
    },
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


def add_xp(df_dragones, current_user, cantidad):
    """Suma XP al dragón de un alumno en la tabla (sin guardar ni avisar)."""
    idx = df_dragones.index[df_dragones["Propietario"] == current_user].tolist()[0]
    df_dragones.at[idx, "XP"] += cantidad
    return df_dragones


def ganar_xp(df_dragones, current_user, cantidad):
    """Suma XP, guarda el CSV y muestra el aviso en pantalla."""
    add_xp(df_dragones, current_user, cantidad)
    save_data(df_dragones, FILE_DRAGONS)
    st.toast(f"Merveilleux! +{cantidad} XP", icon="✨")
    return df_dragones
