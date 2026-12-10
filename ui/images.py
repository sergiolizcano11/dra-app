"""Imágenes reales del dragón (PNG de la raíz del repositorio).

Hay imágenes para el huevo y el bebé de cada elemento:
fuego, agua y planta. Las etapas superiores todavía no tienen imagen
(ver core/game.py) y se muestran con emoticonos hasta que se añadan.
"""

import base64
import os

# Si falta un archivo, se usa esta imagen genérica para no romper la app.
FALLBACK_IMG = "https://cdn-icons-png.flaticon.com/512/528/528098.png"

IMAGE_FILES = {
    "egg_feu": "huevo_fuego.png",
    "egg_eau": "huevo_agua.png",
    "egg_plante": "huevo_planta.png",
    "baby_feu": "bebe_fuego.png",
    "baby_eau": "bebe_agua.png",
    "baby_plante": "bebe_planta.png",
}


def get_local_img(path):
    """Lee un PNG local y lo devuelve listo para usar en la página web."""
    if os.path.exists(path):
        with open(path, "rb") as f:
            ext = path.split(".")[-1]
            return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    return FALLBACK_IMG


def load_dragon_images():
    """Carga las seis imágenes del dragón y las devuelve en un diccionario."""
    return {key: get_local_img(path) for key, path in IMAGE_FILES.items()}
