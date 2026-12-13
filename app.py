"""Le Nid du Dragon — punto de entrada de la app (Streamlit).

Este archivo solo organiza las pantallas y conecta las piezas:
- los textos viven en data/translations.py
- las misiones viven en data/questions.py
- el guardado (CSV) vive en data/storage.py
- las reglas del juego (XP y evolución) viven en core/game.py
- la voz vive en core/audio.py
- la apariencia vive en ui/styles.py y las imágenes en ui/images.py

El comportamiento es el mismo que antes de la reestructuración:
mismo login, misma incubadora, misma guarida, mismo gremio y mismo
grimorio. Si algo falla en una parte, se mira su módulo, no todo el
archivo.
"""

import io
from datetime import datetime

import pandas as pd
import streamlit as st
from st_audiorec import st_audiorec

from core.audio import speak_current, tts_audio_bytes
from core.game import ganar_xp, get_dragon_visual, get_max_xp
from data.questions import MISSIONS, SECRET_CODE, SECRET_CODE_XP
from data.storage import (
    FILE_DRAGONS,
    FILE_JOURNAL,
    init_db,
    load_data,
    save_data,
)
from data.translations import DEFAULT_LANG, LANGUAGES, get_texts
from ui.images import load_dragon_images
from ui.styles import apply_styles

# --- 1. CONFIGURACIÓN ---
st.set_page_config(
    page_title="Le Nid du Dragon",
    page_icon="🐉",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- IDIOMA ---
if "lang" not in st.session_state:
    st.session_state.lang = DEFAULT_LANG
t = get_texts(st.session_state.lang)

# --- APARIENCIA E IMÁGENES ---
dragon_images = load_dragon_images()
apply_styles(dragon_images)

# --- BASE DE DATOS LOCAL (CSV) ---
init_db()
df_dragones = load_data(FILE_DRAGONS)
df_journal = load_data(FILE_JOURNAL)

# --- BARRA LATERAL: IDIOMA Y HERRAMIENTAS DE VOZ ---
with st.sidebar:
    st.selectbox("🌐 Langue / Idioma / Language", LANGUAGES, key="lang_select")
    if st.session_state.get("lang_select") and st.session_state.lang_select != st.session_state.lang:
        st.session_state.lang = st.session_state.lang_select
        st.rerun()

    st.title(t["tools"])
    with st.expander(t["tts"]):
        text_to_speak = st.text_input("", "Allez!")
        if st.button(t["listen"]):
            try:
                audio_bytes = io.BytesIO(tts_audio_bytes(text_to_speak, "fr"))
                st.audio(audio_bytes, format="audio/mp3")
            except Exception:
                pass

    with st.expander(t["mic"]):
        wav_audio_data = st_audiorec()
        if wav_audio_data is not None:
            st.audio(wav_audio_data, format="audio/wav")

# --- NAVEGACIÓN Y ESTADO ---
if "page" not in st.session_state:
    st.session_state["page"] = "login"
if "current_user" not in st.session_state:
    st.session_state["current_user"] = None
if "answered_missions" not in st.session_state:
    st.session_state["answered_missions"] = []


def nav(page_name):
    st.session_state["page"] = page_name
    st.rerun()


# ==========================================
#              PÁGINAS DE LA APP
# ==========================================

# --- LOGIN ---
if st.session_state["page"] == "login":
    st.markdown(f"<div class='hero-header'><h1>{t['title']}</h1><p style='color:#FFF; font-weight:bold;'>{t['welcome']}</p></div>", unsafe_allow_html=True)
    with st.form("login_form"):
        st.markdown("<h3 style='text-align:center;'>Entrez votre nom</h3>", unsafe_allow_html=True)
        usuario = st.text_input("", placeholder="Ex: Arthur...")
        if st.form_submit_button("Entrer dans l'Académie"):
            if usuario:
                st.session_state["current_user"] = usuario
                if usuario in df_dragones["Propietario"].values:
                    nav("home")
                else:
                    nav("incubator")
            else:
                st.error("Le nom est requis.")

# --- LA INCUBADORA ---
elif st.session_state["page"] == "incubator":
    st.markdown(f"<div class='hero-header'><h1>{t['egg_title']}</h1></div>", unsafe_allow_html=True)
    with st.form("incubator_form"):
        st.markdown(f"### 1. {t['name_label']}")
        nombre_dragon = st.text_input("Nom:", placeholder="Ex: Ignis, Aqualis...")
        st.markdown(f"### 2. {t['elem_label']}")
        elemento = st.radio("", ["🔥 Feu (Fuego)", "💧 Eau (Agua)", "🌿 Plante (Planta)"], horizontal=True)
        if st.form_submit_button("Adopter l'Œuf"):
            if nombre_dragon:
                nuevo_dragon = pd.DataFrame(
                    [[st.session_state["current_user"], nombre_dragon, elemento, 0]],
                    columns=["Propietario", "NombreDragon", "Elemento", "XP"],
                )
                df_dragones = pd.concat([df_dragones, nuevo_dragon], ignore_index=True)
                save_data(df_dragones, FILE_DRAGONS)
                nav("home")
            else:
                st.error("Il lui faut un nom !")

# --- LA GUARIDA ---
elif st.session_state["page"] == "home":
    mi_dragon = df_dragones[df_dragones["Propietario"] == st.session_state["current_user"]].iloc[0]
    xp_actual = mi_dragon["XP"]
    visual_html, nombre_fase = get_dragon_visual(xp_actual, mi_dragon["Elemento"])
    max_xp = get_max_xp(xp_actual)

    # Si la etapa ha cambiado desde la última visita a la guarida, se
    # celebra la evolución con brillo dorado. En la primera visita no
    # se anima: solo se recuerda la etapa actual.
    stage_key = f"last_stage_{st.session_state['current_user']}"
    previous_stage = st.session_state.get(stage_key)
    if previous_stage and previous_stage != nombre_fase:
        visual_html = visual_html.replace("dragon-stage", "dragon-stage dragon-evolve", 1)
        st.balloons()
    st.session_state[stage_key] = nombre_fase

    st.markdown("<div class='hero-header'><h1 style='font-size: 2rem;'>Le Repaire</h1></div>", unsafe_allow_html=True)
    st.markdown("<div class='solid-panel'>", unsafe_allow_html=True)
    st.markdown(f"<h2 style='text-align:center;'>{mi_dragon['NombreDragon']}</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center;'><strong>Élément:</strong> {mi_dragon['Elemento']}</p>", unsafe_allow_html=True)

    st.markdown(f"{visual_html}", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align:center;'>Stade: {nombre_fase}</h3>", unsafe_allow_html=True)

    pct = min((xp_actual / max_xp) * 100, 100)
    st.markdown(
        f"""
    <div class="xp-container">
        <div class="xp-fill" style="width: {pct}%;"></div>
        <div class="xp-text">{xp_actual} / {max_xp} XP</div>
    </div>
    """,
        unsafe_allow_html=True,
    )
    if xp_actual < 1000:
        st.markdown(
            f"<p class='next-stage'>Prochaine évolution : encore {max_xp - xp_actual} XP</p>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown("<p class='next-stage'>Stade légendaire atteint ✨</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# --- EL GREMIO (CON FEEDBACK EDUCATIVO, EXPLICACIÓN Y 20 XP) ---
elif st.session_state["page"] == "missions":
    st.markdown("<div class='hero-header'><h1>La Guilde</h1></div>", unsafe_allow_html=True)

    if st.button(t["listen_inst"]):
        speak_current("Choisissez une mission d'entraînement, lisez attentivement et répondez. En cas d'erreur, une explication vous guidera.")

    with st.expander(f"🗝️ {t['secret_title']}", expanded=False):
        codigo = st.text_input("Code:", key="secret_code_input").upper()
        if st.button("Valider la Quête Secrète"):
            if codigo == SECRET_CODE:
                if "secret_code" not in st.session_state["answered_missions"]:
                    ganar_xp(df_dragones, st.session_state["current_user"], SECRET_CODE_XP)
                    st.session_state["answered_missions"].append("secret_code")
                    st.success(f"Quête accomplie ! +{SECRET_CODE_XP} XP")
                    st.balloons()
                else:
                    st.warning("Tu as déjà validé ce code !")
            else:
                st.error("Code invalide.")

    st.markdown(f"### ⚔️️ {t['training']}")

    for mission in MISSIONS:
        m_id = mission["id"]
        with st.expander(mission["title"]):
            col_q1, col_q2 = st.columns([5, 1])
            with col_q1:
                st.markdown(f"<div id='game-question'>{mission['question']}</div>", unsafe_allow_html=True)
            with col_q2:
                if st.button("🔊", key=f"speak_{m_id}"):
                    speak_current(mission["question"])

            # Comprobar si el alumno ya intentó esta misión
            if m_id in st.session_state["answered_missions"]:
                st.info("✅ Mission déjà évaluée !")
            else:
                selected_option = st.radio("Options :", mission["options"], key=f"radio_{m_id}", index=None)
                if st.button("Valider la réponse", key=f"btn_{m_id}"):
                    if selected_option is not None:
                        opcion_elegida_idx = mission["options"].index(selected_option)
                        st.session_state["answered_missions"].append(m_id)

                        if opcion_elegida_idx == mission["correct"]:
                            ganar_xp(df_dragones, st.session_state["current_user"], mission["xp"])
                            st.success(f"¡Correcto! +{mission['xp']} XP 🌟")
                            st.balloons()
                        else:
                            st.error(f"❌ Incorrect. La bonne réponse était : **{mission['options'][mission['correct']]}**")
                            st.info(mission["explanation"])  # Explicación para comprender el fallo
                        st.rerun()
                    else:
                        st.warning("Sélectionne une option avant de valider.")

# --- EL GRIMORIO ---
elif st.session_state["page"] == "journal":
    st.markdown("<div class='hero-header'><h1>Le Grimoire</h1></div>", unsafe_allow_html=True)
    st.markdown("<div class='solid-panel'>", unsafe_allow_html=True)
    st.write("Écrivez vos apprentissages du jour en français.")

    with st.form("grimoire_form"):
        reflexion = st.text_area("Vos pensées :", placeholder="Aujourd'hui j'ai appris...")
        if st.form_submit_button("Écrire dans le Grimoire (+10 XP)"):
            if reflexion:
                new_entry = pd.DataFrame(
                    [[st.session_state["current_user"], datetime.now().strftime("%d/%m %H:%M"), reflexion]],
                    columns=["Propietario", "Date", "Reflexion"],
                )
                df_journal = pd.concat([new_entry, df_journal], ignore_index=True)
                save_data(df_journal, FILE_JOURNAL)
                ganar_xp(df_dragones, st.session_state["current_user"], 10)
                st.success("Page ajoutée avec succès !")
            else:
                st.error("Le parchemin est vide.")
    st.markdown("</div>", unsafe_allow_html=True)

    mis_entradas = df_journal[df_journal["Propietario"] == st.session_state["current_user"]]
    for i, row in mis_entradas.iterrows():
        st.markdown(f"<div class='solid-panel' style='padding:15px;'><small style='color:#8B0000;'>{row['Date']}</small><br><i>{row['Reflexion']}</i></div>", unsafe_allow_html=True)

# ==========================================
# MENÚ INFERIOR
# ==========================================
if st.session_state["current_user"] and st.session_state["page"] != "incubator":
    st.write("<br><br>", unsafe_allow_html=True)
    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button(f"🐉\n{t['home']}"):
            nav("home")
    with c2:
        if st.button(f"⚔️\n{t['guild']}"):
            nav("missions")
    with c3:
        if st.button(f"📖\n{t['journal']}"):
            nav("journal")
    with c4:
        if st.button(f"🚪\n{t['logout']}"):
            st.session_state["current_user"] = None
            nav("login")
