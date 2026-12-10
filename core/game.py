"""Reglas del juego: experiencia (XP) y evolución del dragón.

Etapas según el XP total:
- menos de 100 XP: huevo (imagen real según el elemento)
- de 100 a 299 XP: bebé (imagen real según el elemento)
- de 300 a 599 XP: dragón joven
- de 600 a 999 XP: dragón adulto
- 1000 XP o más: dragón legendario

PENDIENTE: las tres últimas etapas todavía se muestran con emoticonos
(🦖, 🐲, 🐉) porque no hay imágenes reales para ellas en el repositorio.
Cuando Sergio añada esas imágenes, solo hay que cambiar
get_dragon_visual() en este archivo; el resto de la app no se toca.
"""

import streamlit as st

from data.storage import FILE_DRAGONS, save_data

# XP necesario para pasar a la siguiente etapa.
STAGE_LIMITS = [100, 300, 600, 1000]

# Imágenes reales que existen hoy en el repositorio (huevo y bebé).
# Las etapas superiores usan emoticonos hasta que se añadan sus PNG.
_EGG_STAGE = {
    "feu": ("<div class='dragon-egg egg-feu glow-feu'></div>", "L'Œuf de Lave"),
    "eau": ("<div class='dragon-egg egg-eau glow-eau'></div>", "L'Œuf des Courants"),
    "plante": ("<div class='dragon-egg egg-plante glow-plante'></div>", "L'Œuf des Racines"),
}
_BABY_STAGE = {
    "feu": ("<div class='dragon-baby baby-feu glow-feu'></div>", "Bébé de Feu"),
    "eau": ("<div class='dragon-baby baby-eau glow-eau'></div>", "Bébé d'Eau"),
    "plante": ("<div class='dragon-baby baby-plante glow-plante'></div>", "Bébé de Plante"),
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
        return _EGG_STAGE[key]
    if xp < 300:
        return _BABY_STAGE[key]
    if xp < 600:
        return "<div class='dragon-emoji'>🦖</div>", "Jeune Dragon"
    if xp < 1000:
        return "<div class='dragon-emoji'>🐲</div>", "Dragon Adulte"
    return "<div class='dragon-emoji'>🐉</div>", "Dragon Légendaire"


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
