"""Textos de la app en los tres idiomas (francés por defecto).

Este módulo solo guarda palabras: no toca la pantalla ni los datos.
Para cambiar un texto, se edita aquí y no hace falta tocar app.py.
"""

DEFAULT_LANG = "Français"

TRANSLATIONS = {
    "Français": {
        "title": "L'Académie des Dragons",
        "welcome": "Bienvenue, apprenti dresseur.",
        "home": "Repaire",
        "guild": "Guilde",
        "journal": "Grimorio",
        "logout": "Sortir",
        "egg_title": "La Couveuse Magique",
        "name_label": "Baptise ton dragon",
        "elem_label": "Choisis son essence (Élément)",
        "secret_title": "Code Secret du Maître",
        "training": "Entraînement Quotidien",
        "listen_inst": "🔊 Écouter les instructions",
        "tools": "Boîte à Outils",
        "tts": "🗣️ Lecteur (TTS)",
        "listen": "Écouter 🔊",
        "mic": "🎙️ Micro (Oral)",
    },
    "Español": {
        "title": "La Academia de Dragones",
        "welcome": "Bienvenido, aprendiz de domador.",
        "home": "Guarida",
        "guild": "Gremio",
        "journal": "Grimorio",
        "logout": "Salir",
        "egg_title": "La Incubadora Mágica",
        "name_label": "Bautiza a tu dragón",
        "elem_label": "Elige su esencia (Elemento)",
        "secret_title": "Código Secreto del Maestro",
        "training": "Entrenamiento Diario",
        "listen_inst": "🔊 Escuchar instrucciones",
        "tools": "Herramientas",
        "tts": "🗣️ Lector (TTS)",
        "listen": "Escuchar 🔊",
        "mic": "🎙️ Micrófono",
    },
    "English": {
        "title": "The Dragon Academy",
        "welcome": "Welcome, apprentice tamer.",
        "home": "Lair",
        "guild": "Guild",
        "journal": "Grimoire",
        "logout": "Logout",
        "egg_title": "The Magic Incubator",
        "name_label": "Name your dragon",
        "elem_label": "Choose its essence (Element)",
        "secret_title": "Master's Secret Code",
        "training": "Daily Training",
        "listen_inst": "🔊 Listen to instructions",
        "tools": "Toolkit",
        "tts": "🗣️ Text Reader",
        "listen": "Listen 🔊",
        "mic": "🎙️ Microphone",
    },
}

# Idiomas que se muestran en el selector, en este orden.
LANGUAGES = ["Français", "Español", "English"]


def get_texts(lang):
    """Devuelve los textos de un idioma; si no existe, usa el francés."""
    return TRANSLATIONS.get(lang, TRANSLATIONS[DEFAULT_LANG])
