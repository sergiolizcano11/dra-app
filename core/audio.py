"""Voz de la app (texto a voz con gTTS).

Convierte un texto en audio MP3 y lo muestra en la pantalla.
Si no hay internet o el servicio falla, muestra un aviso discreto
y la app sigue funcionando sin audio.
"""

import base64
import io

import streamlit as st
from gtts import gTTS

# Código de idioma que entiende gTTS para cada idioma de la app.
LANG_CODES = {"Français": "fr", "Español": "es", "English": "en"}


def tts_audio_bytes(text, lang_code="fr"):
    """Genera el MP3 de un texto y lo devuelve como bytes."""
    tts = gTTS(text=text, lang=lang_code)
    mp3_fp = io.BytesIO()
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    return mp3_fp.read()


def speak_text(text, lang="Français"):
    """Lee un texto en voz alta en el idioma indicado (con autoplay)."""
    try:
        audio = tts_audio_bytes(text, LANG_CODES.get(lang, "fr"))
        b64 = base64.b64encode(audio).decode()
        md = f"""
            <audio controls class="stAudio" autoplay>
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """
        st.markdown(md, unsafe_allow_html=True)
    except Exception:
        st.caption("🔇 (Audio no disponible)")


def speak_current(text):
    """Lee un texto en el idioma elegido en la sesión (el de la app)."""
    lang = st.session_state.get("lang", "Français")
    speak_text(text, lang)
