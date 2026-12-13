"""Imágenes reales del dragón para las cinco etapas y las tres familias.

- Huevo y bebé: PNG originales de Sergio en la raíz del repositorio.
- Joven, adulto y legendario: ilustraciones creadas para completar la
  evolución de fuego, agua y planta. Se guardan como SVG con la imagen
  optimizada incrustada, de modo que Streamlit las carga sin depender de
  enlaces externos y el repositorio conserva un archivo por etapa.

Si falta un archivo, se usa el huevo de fuego como respaldo local para
que la app no se rompa ni dependa de una imagen de internet.
"""

import base64
import os

FALLBACK_FILE = "huevo_fuego.png"

IMAGE_FILES = {
    "egg_feu": "huevo_fuego.png",
    "egg_eau": "huevo_agua.png",
    "egg_plante": "huevo_planta.png",
    "baby_feu": "bebe_fuego.png",
    "baby_eau": "bebe_agua.png",
    "baby_plante": "bebe_planta.png",
    "young_feu": "joven_fuego.svg",
    "young_eau": "joven_agua.svg",
    "young_plante": "joven_planta.svg",
    "adult_feu": "adulto_fuego.svg",
    "adult_eau": "adulto_agua.svg",
    "adult_plante": "adulto_planta.svg",
    "legendary_feu": "legendario_fuego.svg",
    "legendary_eau": "legendario_agua.svg",
    "legendary_plante": "legendario_planta.svg",
}

_MIME_TYPES = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "svg": "image/svg+xml",
}


def get_local_img(path):
    """Lee una imagen local y la devuelve lista para usar en la web."""
    if not os.path.exists(path):
        path = FALLBACK_FILE
    if not os.path.exists(path):
        return ""
    ext = path.rsplit(".", 1)[-1].lower()
    mime = _MIME_TYPES.get(ext, "image/png")
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def load_dragon_images():
    """Carga las quince imágenes del dragón en un diccionario."""
    return {key: get_local_img(path) for key, path in IMAGE_FILES.items()}
