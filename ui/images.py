"""Imágenes reales del dragón para las cinco etapas y las tres familias.

- Huevo y bebé: PNG originales de Sergio en la raíz del repositorio.
- Joven, adulto y legendario: ilustraciones creadas para completar la
  evolución de fuego, agua y planta.
- La app usa las versiones ``*_sin_fondo.svg``: las mismas imágenes con
  el fondo retirado y transparencia, incrustadas en SVG, para que el
  dragón se funda con el hábitat en vez de verse como una tarjeta.
  Los archivos originales se conservan intactos.

Si falta un archivo, se usa el huevo de fuego como respaldo local para
que la app no se rompa ni dependa de una imagen de internet.
"""

import base64
import os

FALLBACK_FILE = "huevo_fuego_sin_fondo.svg"

IMAGE_FILES = {
    "egg_feu": "huevo_fuego_sin_fondo.svg",
    "egg_eau": "huevo_agua_sin_fondo.svg",
    "egg_plante": "huevo_planta_sin_fondo.svg",
    "baby_feu": "bebe_fuego_sin_fondo.svg",
    "baby_eau": "bebe_agua_sin_fondo.svg",
    "baby_plante": "bebe_planta_sin_fondo.svg",
    "young_feu": "joven_fuego_sin_fondo.svg",
    "young_eau": "joven_agua_sin_fondo.svg",
    "young_plante": "joven_planta_sin_fondo.svg",
    "adult_feu": "adulto_fuego_sin_fondo.svg",
    "adult_eau": "adulto_agua_sin_fondo.svg",
    "adult_plante": "adulto_planta_sin_fondo.svg",
    "legendary_feu": "legendario_fuego_sin_fondo.svg",
    "legendary_eau": "legendario_agua_sin_fondo.svg",
    "legendary_plante": "legendario_planta_sin_fondo.svg",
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


from functools import lru_cache


@lru_cache(maxsize=32)
def dragon_image(key):
    """Una sola imagen, leída una vez y cacheada.

    Antes se incrustaban las quince en cada recarga; ahora solo viaja
    la que se ve en pantalla, y la app carga mucho más ligera.
    """
    return get_local_img(IMAGE_FILES.get(key, FALLBACK_FILE))
