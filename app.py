"""Le Nid du Dragon — punto de entrada de la app (Streamlit).

Este archivo solo organiza las pantallas y conecta las piezas:
- los textos viven en data/translations.py
- las misiones viven en data/questions.py
- el guardado (CSV local y Firestore opcional) vive en data/storage.py
- el panel del profesor vive en ui/teacher.py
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
    FILE_ANSWERS,
    FILE_DRAGONS,
    FILE_JOURNAL,
    completed_missions,
    find_student,
    generate_personal_code,
    hash_personal_code,
    init_db,
    load_data,
    normalize_alias,
    normalize_class,
    now_iso,
    register_answer,
    save_data,
    touch_student,
)
from data.translations import DEFAULT_LANG, LANGUAGES, get_texts
from ui.images import load_dragon_images
from ui.styles import apply_styles
from ui.teacher import render_teacher_panel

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

# --- PROGRESO: CSV LOCAL Y FIRESTORE SI ESTÁ CONFIGURADO ---
init_db()
df_dragones = load_data(FILE_DRAGONS)
df_journal = load_data(FILE_JOURNAL)
df_answers = load_data(FILE_ANSWERS)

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

    st.markdown("---")
    with st.expander("🧑‍🏫 Espace professeur"):
        try:
            prof_password = st.secrets.get("prof_password")
        except Exception:
            prof_password = None
        if not prof_password:
            st.info(
                "Panel desactivado: añade prof_password en los Secrets de "
                "Streamlit para activarlo. No hay contraseña por defecto."
            )
        elif st.session_state.get("teacher_authenticated"):
            if st.button("Ouvrir le panneau"):
                st.session_state["page"] = "teacher"
                st.rerun()
            if st.button("Fermer la session professeur"):
                st.session_state["teacher_authenticated"] = False
                st.session_state["page"] = "login"
                st.rerun()
        else:
            entered = st.text_input("Mot de passe", type="password", key="prof_pass_input")
            if st.button("Entrer (professeur)"):
                if entered == prof_password:
                    st.session_state["teacher_authenticated"] = True
                    st.session_state["page"] = "teacher"
                    st.rerun()
                else:
                    st.error("Mot de passe incorrect.")

# --- NAVEGACIÓN Y ESTADO ---
if "page" not in st.session_state:
    st.session_state["page"] = "login"
if "current_user" not in st.session_state:
    st.session_state["current_user"] = None
if "current_class" not in st.session_state:
    st.session_state["current_class"] = "SIN-CLASE"
if "answered_missions" not in st.session_state:
    st.session_state["answered_missions"] = []


def nav(page_name):
    st.session_state["page"] = page_name
    st.rerun()


# ==========================================
#              PÁGINAS DE LA APP
# ==========================================

# --- LOGIN: ALIAS + CLASE + CÓDIGO PERSONAL ---
if st.session_state["page"] == "login":
    st.markdown(f"<div class='hero-header'><h1>{t['title']}</h1><p>{t['welcome']}</p></div>", unsafe_allow_html=True)
    with st.form("login_form"):
        st.markdown("<h3 style='text-align:center;'>Entrez dans l'Académie</h3>", unsafe_allow_html=True)
        usuario = st.text_input("Alias (ex. A07, ton numéro de liste)", placeholder="A07")
        clase = st.text_input("Code de la classe (donné par le professeur)", placeholder="Ex. 3E-2026")
        codigo_personal = st.text_input(
            "Code personnel (si tu as déjà un dragon)", placeholder="DR-XXXX-XXXX"
        )
        if st.form_submit_button("Entrer dans l'Académie"):
            alias = normalize_alias(usuario)
            clase_norm = normalize_class(clase)
            if not alias:
                st.error("L'alias est requis.")
            else:
                existing = find_student(df_dragones, alias, clase_norm)
                st.session_state["current_user"] = alias
                st.session_state["current_class"] = clase_norm
                if existing is None:
                    nav("incubator")
                elif str(existing.get("CodigoHash", "")):
                    if hash_personal_code(alias, clase_norm, codigo_personal) == str(existing["CodigoHash"]):
                        st.session_state["answered_missions"] = completed_missions(
                            df_answers, alias, clase_norm
                        )
                        nav("home")
                    else:
                        st.error("Code personnel incorrect. Demande de l'aide à ton professeur.")
                else:
                    # Alumno antiguo sin código: entra y se le crea uno al
                    # guardar su próximo progreso.
                    st.session_state["answered_missions"] = completed_missions(
                        df_answers, alias, clase_norm
                    )
                    nav("home")

    # Acceso del profesor también en la pantalla principal, para no
    # depender de que la barra lateral se despliegue en cada aparato.
    with st.expander("🧑‍🏫 Espace professeur"):
        try:
            _prof_password = st.secrets.get("prof_password")
        except Exception:
            _prof_password = None
        if not _prof_password:
            st.info(
                "Panel desactivado: añade prof_password en los Secrets de "
                "Streamlit para activarlo."
            )
        elif st.session_state.get("teacher_authenticated"):
            if st.button("Ouvrir le panneau", key="open_panel_main"):
                nav("teacher")
        else:
            _entered = st.text_input(
                "Mot de passe", type="password", key="prof_pass_main"
            )
            if st.button("Entrer (professeur)", key="enter_prof_main"):
                if _entered == _prof_password:
                    st.session_state["teacher_authenticated"] = True
                    nav("teacher")
                else:
                    st.error("Mot de passe incorrect.")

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
                alias = st.session_state["current_user"]
                clase_norm = st.session_state["current_class"]
                personal_code = generate_personal_code()
                nuevo_dragon = pd.DataFrame(
                    [[
                        alias, nombre_dragon, elemento, 0, clase_norm,
                        hash_personal_code(alias, clase_norm, personal_code),
                        now_iso(), now_iso(),
                    ]],
                    columns=[
                        "Propietario", "NombreDragon", "Elemento", "XP",
                        "Clase", "CodigoHash", "FechaAlta", "UltimaActividad",
                    ],
                )
                df_dragones = pd.concat([df_dragones, nuevo_dragon], ignore_index=True)
                save_data(df_dragones, FILE_DRAGONS)
                st.session_state["new_personal_code"] = personal_code
                st.session_state["answered_missions"] = []
                nav("home")
            else:
                st.error("Il lui faut un nom !")

# --- LA GUARIDA ---
elif st.session_state["page"] == "home":
    _mask = (
        (df_dragones["Propietario"].astype(str) == st.session_state["current_user"])
        & (df_dragones["Clase"].astype(str) == st.session_state["current_class"])
    )
    if not _mask.any():
        st.error("Dragon introuvable. Reconnecte-toi avec ton alias et ta classe.")
        st.stop()
    mi_dragon = df_dragones[_mask].iloc[0]
    if st.session_state.get("new_personal_code"):
        st.success(
            "🔐 Ton code personnel est **"
            + st.session_state.pop("new_personal_code")
            + "**. Note-le : il te servira pour récupérer ton dragon."
        )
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
    pct = min((xp_actual / max_xp) * 100, 100)
    next_stage = (
        f"Prochaine évolution : encore {max_xp - xp_actual} XP"
        if xp_actual < 1000 else "Stade légendaire atteint ✨"
    )
    # Un solo bloque HTML: si se abre y se cierra el panel en llamadas
    # separadas, Streamlit deja un recuadro vacío y el contenido fuera.
    st.markdown(
        f"""
    <div class='solid-panel'>
        <h2 style='text-align:center;'>{mi_dragon['NombreDragon']}</h2>
        <p style='text-align:center;'><strong>Élément:</strong> {mi_dragon['Elemento']}</p>
        {visual_html}
        <h3 style='text-align:center;'>Stade: {nombre_fase}</h3>
        <div class="xp-container">
            <div class="xp-fill" style="width: {pct}%;"></div>
            <div class="xp-text">{xp_actual} / {max_xp} XP</div>
        </div>
        <p class='next-stage'>{next_stage}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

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
                    ganar_xp(
                        df_dragones, st.session_state["current_user"],
                        SECRET_CODE_XP, st.session_state["current_class"],
                    )
                    df_answers = register_answer(
                        df_answers, st.session_state["current_user"],
                        st.session_state["current_class"],
                        {"id": "secret_code", "title": "Quête secrète",
                         "question": "Code secret", "correct_answer": "Code validé"},
                        "Code validé", True, SECRET_CODE_XP,
                    )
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
                        es_correcta = opcion_elegida_idx == mission["correct"]
                        xp_concedido = mission["xp"] if es_correcta else 0
                        df_answers = register_answer(
                            df_answers, st.session_state["current_user"],
                            st.session_state["current_class"],
                            {**mission, "correct_answer": mission["options"][mission["correct"]]},
                            selected_option, es_correcta, xp_concedido,
                        )
                        if es_correcta:
                            # Solo se bloquea y da XP la primera vez que se
                            # supera; fallar permite reintentar y queda
                            # registrado para el seguimiento del profesor.
                            st.session_state["answered_missions"].append(m_id)
                            ganar_xp(
                                df_dragones, st.session_state["current_user"],
                                mission["xp"], st.session_state["current_class"],
                            )
                            st.success(f"¡Correcto! +{mission['xp']} XP 🌟")
                            st.balloons()
                        else:
                            st.error(f"❌ Incorrect. La bonne réponse était : **{mission['options'][mission['correct']]}**")
                            st.info(mission["explanation"])
                            st.info("Tu peux réessayer : ton professeur verra tes progrès.")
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
                today = datetime.now().strftime("%Y-%m-%d")
                already_today = (
                    not df_journal.empty
                    and (
                        (df_journal["Propietario"].astype(str) == st.session_state["current_user"])
                        & (df_journal["Clase"].astype(str) == st.session_state["current_class"])
                        & (df_journal["FechaISO"].astype(str).str.startswith(today))
                    ).any()
                )
                new_entry = pd.DataFrame(
                    [[
                        st.session_state["current_user"],
                        datetime.now().strftime("%d/%m %H:%M"), reflexion,
                        st.session_state["current_class"], now_iso(),
                    ]],
                    columns=["Propietario", "Date", "Reflexion", "Clase", "FechaISO"],
                )
                df_journal = pd.concat([new_entry, df_journal], ignore_index=True)
                save_data(df_journal, FILE_JOURNAL)
                if already_today:
                    st.success("Page ajoutée ! Les XP du grimoire sont déjà gagnés aujourd'hui.")
                else:
                    ganar_xp(
                        df_dragones, st.session_state["current_user"], 10,
                        st.session_state["current_class"],
                    )
                    st.success("Page ajoutée avec succès ! +10 XP")
            else:
                st.error("Le parchemin est vide.")
    st.markdown("</div>", unsafe_allow_html=True)

    mis_entradas = df_journal[
        (df_journal["Propietario"].astype(str) == st.session_state["current_user"])
        & (df_journal["Clase"].astype(str) == st.session_state["current_class"])
    ] if not df_journal.empty else df_journal
    for i, row in mis_entradas.iterrows():
        st.markdown(f"<div class='solid-panel' style='padding:15px;'><small style='color:#8B0000;'>{row['Date']}</small><br><i>{row['Reflexion']}</i></div>", unsafe_allow_html=True)

# --- PANEL DEL PROFESOR ---
elif st.session_state["page"] == "teacher":
    if st.session_state.get("teacher_authenticated"):
        render_teacher_panel(df_dragones, df_answers, df_journal)
        if st.button("Retour à l'Académie"):
            nav("login")
    else:
        st.error("Accès réservé au professeur.")
        if st.button("Retour"):
            nav("login")

# ==========================================
# MENÚ INFERIOR
# ==========================================
if (
    st.session_state["current_user"]
    and st.session_state["page"] not in ("incubator", "teacher", "login")
):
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
            st.session_state["answered_missions"] = []
            nav("login")
