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


def tone_wav(kind="correct"):
    """Tono suave generado: acierto (dos notas) o evolución (arpegio)."""
    import math
    import struct
    import wave

    notes = {"correct": [659.25, 783.99],
             "evolve": [523.25, 659.25, 783.99, 1046.5]}.get(kind, [659.25])
    rate = 22050
    frames = bytearray()
    for freq in notes:
        for i in range(int(rate * 0.22)):
            envelope = 1 - i / (rate * 0.22)
            sample = int(9000 * envelope * math.sin(2 * math.pi * freq * i / rate))
            frames += struct.pack("<h", sample)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(bytes(frames))
    return buffer.getvalue()


def play_sound(kind="correct"):
    """Reproduce el tono si el alumno no ha silenciado los sonidos."""
    if st.session_state.get("sounds_on", True):
        st.audio(tone_wav(kind), format="audio/wav", autoplay=True)
