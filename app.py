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
import json
from datetime import datetime

import pandas as pd
import streamlit as st
from st_audiorec import st_audiorec

from core.audio import play_sound, speak_current, tts_audio_bytes
from core.diploma import carnet_pdf, diploma_pdf
from core.game import egg_visual, ganar_xp, get_dragon_visual, get_max_xp
from core.logic import (
    AREA_FEEDS, AREAS, BOUTIQUE, BOUTIQUE_SETS, COLORS, EVOLUTION_PATHS, JOURNAL_XP,
    NEEDS, REVIEW_XP,
    area_strengths, buy_color, buy_item, buy_set, dragon_mood, equip,
    daily_request, dragon_needs, equipped_items, evolution_choice_due,
    journey_nodes, neediest, seal_for_unit,
    owned_items,
    review_schedule, select_missions,
    set_price, shuffled_options, unit_medals, update_streak, weekly_xp,
)
from data.questions import (
    DEFAULT_COURSE, DEFAULT_UNIT, SECRET_CODE_XP, all_questions,
    get_unit, unit_questions, units_for_course,
)
from data.storage import (
    FILE_ANSWERS,
    FILE_CLASSES,
    FILE_CUSTOM_QUESTIONS,
    FILE_DRAGONS,
    FILE_JOURNAL,
    class_config,
    completed_missions,
    custom_questions,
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
    update_student_fields,
)
from data.translations import DEFAULT_LANG, LANGUAGES, get_texts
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

# --- APARIENCIA ---
# Solo se carga la imagen que se ve en cada pantalla, no las quince.
apply_styles()

# --- PROGRESO: CSV LOCAL Y FIRESTORE SI ESTÁ CONFIGURADO ---
init_db()
df_dragones = load_data(FILE_DRAGONS)
df_journal = load_data(FILE_JOURNAL)
df_answers = load_data(FILE_ANSWERS)
if st.session_state.get("sound_to_play"):
    play_sound(st.session_state.pop("sound_to_play"))
df_classes = load_data(FILE_CLASSES)
df_custom = load_data(FILE_CUSTOM_QUESTIONS)

# --- BARRA LATERAL: IDIOMA Y HERRAMIENTAS DE VOZ ---
with st.sidebar:
    st.selectbox("🌐 Langue / Idioma / Language", LANGUAGES, key="lang_select")
    if st.session_state.get("lang_select") and st.session_state.lang_select != st.session_state.lang:
        st.session_state.lang = st.session_state.lang_select
        st.rerun()

    st.toggle("🔊 Sons doux", value=True, key="sounds_on")
    font_size = st.radio("Taille du texte", ["Normal", "Grand"],
                         horizontal=True, key="font_size")
    if font_size == "Grand":
        st.markdown("<style>.stApp { font-size: 1.16rem; }"
                    ".stMarkdown p, label, .stRadio label p "
                    "{ font-size: 1.16rem !important; }</style>",
                    unsafe_allow_html=True)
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


def my_config():
    return class_config(df_classes, st.session_state["current_class"],
                        DEFAULT_COURSE, DEFAULT_UNIT)


def my_answers():
    if df_answers.empty:
        return []
    mask = (
        (df_answers["Alias"].astype(str) == st.session_state["current_user"])
        & (df_answers["Clase"].astype(str) == st.session_state["current_class"])
    )
    return df_answers[mask].to_dict("records")


def merged_unit_questions(cfg):
    """Preguntas de la unidad activa: banco del curso + las del profesor."""
    return (unit_questions(cfg["Curso"], cfg["Unidad"])
            + custom_questions(df_custom, cfg["Curso"], cfg["Unidad"]))


def merged_bank():
    bank = all_questions()
    for question in custom_questions(df_custom):
        bank[question["id"]] = question
    return bank


def enter_home(alias, clase_norm):
    """Entra en la guarida actualizando la racha de días."""
    student = find_student(df_dragones, alias, clase_norm)
    if student is not None:
        streak, today = update_streak(student.get("UltimoDia", ""),
                                      student.get("Racha", 0))
        update_student_fields(df_dragones, alias, clase_norm,
                              Racha=streak, UltimoDia=today)
    st.session_state["answered_missions"] = completed_missions(
        df_answers, alias, clase_norm
    )
    nav("home")


# ==========================================
#              PÁGINAS DE LA APP
# ==========================================

# --- LOGIN: ALIAS + CLASE + CÓDIGO PERSONAL ---
if st.session_state["page"] == "login":
    st.markdown(f"<div class='hero-header'><h1>{t['title']}</h1><p>{t['welcome']}</p></div>", unsafe_allow_html=True)
    st.html(
        "<div class='egg-row'>"
        + "".join(
            f"<span class='egg' style=\"background-image:url('{egg_visual(el)}')\"></span>"
            for el in ("feu", "eau", "plante")
        )
        + "</div>"
    )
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
                if class_config(df_classes, clase_norm)["Archivada"]:
                    st.error("Cette classe est archivée. Demande à ton professeur.")
                elif existing is None:
                    nav("incubator")
                elif str(existing.get("CodigoHash", "")):
                    if hash_personal_code(alias, clase_norm, codigo_personal) == str(existing["CodigoHash"]):
                        enter_home(alias, clase_norm)
                    else:
                        st.error("Code personnel incorrect. Demande de l'aide à ton professeur.")
                else:
                    # Alumno antiguo sin código: entra igual que antes.
                    enter_home(alias, clase_norm)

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
        families = [
            ("🔥 Feu (Fuego)", "feu", "Lava, brasas y alas de llama"),
            ("💧 Eau (Agua)", "eau", "Olas, burbujas y perlas del mar"),
            ("🌿 Plante (Planta)", "plante", "Hojas, ramas y flores del bosque"),
        ]
        cols = st.columns(3)
        for col, (label, key, desc) in zip(cols, families):
            with col:
                st.html(
                    f"<div class='family-card'>"
                    f"<div class='egg' style=\"background-image:url('{egg_visual(key)}')\"></div>"
                    f"<div class='name'>{label}</div>"
                    f"<div class='desc'>{desc}</div></div>",
                )
        elemento = st.radio("", [f[0] for f in families], horizontal=True)
        if st.form_submit_button("Adopter l'Œuf"):
            if nombre_dragon:
                alias = st.session_state["current_user"]
                clase_norm = st.session_state["current_class"]
                personal_code = generate_personal_code()
                streak, today = update_streak("", 0)
                nuevo_dragon = pd.DataFrame(
                    [[
                        alias, nombre_dragon, elemento, 0, clase_norm,
                        hash_personal_code(alias, clase_norm, personal_code),
                        now_iso(), now_iso(),
                        0, "[]", "{}", "naturel", streak, today,
                    ]],
                    columns=[
                        "Propietario", "NombreDragon", "Elemento", "XP",
                        "Clase", "CodigoHash", "FechaAlta", "UltimaActividad",
                        "Escamas", "Accesorios", "Equipado", "Color",
                        "Racha", "UltimoDia",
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
    xp_actual = int(mi_dragon["XP"])
    visual_html, nombre_fase = get_dragon_visual(
        xp_actual, mi_dragon["Elemento"],
        mi_dragon.get("Equipado", "{}"), mi_dragon.get("Color", "naturel"),
    )
    # El camino elegido se ve sobre el dragón en la escena.
    _camino = str(mi_dragon.get("Camino") or "").strip().lower()
    if _camino in EVOLUTION_PATHS:
        _emoji = EVOLUTION_PATHS[_camino]["emoji"]
        visual_html = visual_html.replace(
            "</div>",
            f"<span class='dragon-path path-{_camino}' aria-hidden='true'>{_emoji}</span></div>",
            1,
        )
    max_xp = get_max_xp(xp_actual)

    # Si la etapa ha cambiado desde la última visita a la guarida, se
    # celebra la evolución con brillo dorado. En la primera visita no
    # se anima: solo se recuerda la etapa actual.
    stage_key = f"last_stage_{st.session_state['current_user']}"
    previous_stage = st.session_state.get(stage_key)
    evolved = bool(previous_stage and previous_stage != nombre_fase)
    if evolved:
        visual_html = visual_html.replace("dragon-stage", "dragon-stage dragon-evolve", 1)
        play_sound("evolve")
        st.balloons()
    st.session_state[stage_key] = nombre_fase
    _, greeting = dragon_mood(mi_dragon.get("UltimaActividad", ""))

    st.markdown("<div class='hero-header'><h1 style='font-size: 2rem;'>Le Repaire</h1></div>", unsafe_allow_html=True)
    pct = min((xp_actual / max_xp) * 100, 100)
    next_stage = (
        f"Prochaine évolution : encore {max_xp - xp_actual} XP"
        if max_xp != 99999 else "Stade légendaire atteint ✨"
    )
    # Tamagotchi: áreas fortalecidas, racha, medallas y objetivo semanal.
    answers = my_answers()
    strengths = area_strengths(answers)
    areas_html = "".join(
        f"<div class='area-row'><div class='area-label'><span>{label}</span>"
        f"<span>{strengths[area]['correct']} réussites · {strengths[area]['pct']}%</span></div>"
        f"<div class='area-bar'><div class='area-fill' style='width:{strengths[area]['pct']}%'></div></div></div>"
        for area, label in AREAS.items()
    )
    cfg = my_config()
    medals = unit_medals(answers, units_for_course(cfg["Curso"]))
    class_answers = df_answers[
        df_answers["Clase"].astype(str) == st.session_state["current_class"]
    ].to_dict("records") if not df_answers.empty else []
    goal = int(cfg["ObjetivoSemanal"] or 0)
    goal_html = ""
    if goal:
        done = weekly_xp(class_answers)
        goal_pct = min(100, round(100 * done / goal))
        goal_html = (
            f"<div class='area-row'><div class='area-label'>"
            f"<span>🎯 Objectif de la classe cette semaine</span>"
            f"<span>{done}/{goal} XP</span></div>"
            f"<div class='area-bar'><div class='area-fill' style='width:{goal_pct}%'></div></div></div>"
        )
    # Mapa del viaje por las unidades del curso de su clase.
    nodes = journey_nodes(answers, units_for_course(cfg["Curso"]), cfg["Unidad"])
    journey_parts = []
    for i, node in enumerate(nodes):
        if i:
            journey_parts.append("<span class='journey-link'></span>")
        icon = {"done": node["seal"]["emoji"], "current": "🐉", "locked": "🔒"}[node["state"]]
        journey_parts.append(
            f"<div class='journey-node {node['state']}'>"
            f"<div class='dot'>{icon}</div>"
            f"<div class='label'>{node['title']}</div>"
            f"<div class='progress'>{node['done']}/{node['total']} missions</div></div>"
        )
    journey_html = (
        "<h3 style='text-align:center;'>🗺️ Ton voyage</h3>"
        f"<div class='journey'>{''.join(journey_parts)}</div>"
    )
    ceremony_html = (
        f"<div class='evolution-ceremony'>✨ Évolution ! {nombre_fase} ✨</div>"
        if evolved else ""
    )
    badges_html = (
        "<div class='tamagotchi-badges'>"
        f"<span>🔥 Série : {int(mi_dragon.get('Racha') or 0)} jour(s)</span>"
        f"<span>🐚 {int(mi_dragon.get('Escamas') or 0)} écailles</span>"
        f"<span>{' '.join(seal_for_unit(i)['emoji'] for i, u in enumerate(units_for_course(cfg['Curso'])) if u['id'] in medals) or '🏅'} {len(medals)} sceau(x) d'unité</span>"
        "</div>"
    )
    # Necesidades Tamagotchi: hambre, energía y ánimo se alimentan
    # practicando áreas concretas; el dragón pide lo que más necesita.
    needs = dragon_needs(answers)
    needs_html = "<h3 style='text-align:center;'>🐉 Prends soin de ton dragon</h3>" + "".join(
        f"<div class='area-row'><div class='area-label'><span>{NEEDS[k]['label']}</span>"
        f"<span>{v}%</span></div>"
        f"<div class='area-bar'><div class='area-fill need-{k}' style='width:{v}%'></div></div></div>"
        for k, v in needs.items()
    )
    _, need_ask = neediest(needs)
    if min(needs.values()) < 70:
        needs_html += f"<div class='speech-bubble'>💬 {need_ask}</div>"
    # Un solo bloque HTML: si se abre y se cierra el panel en llamadas
    # separadas, Streamlit deja un recuadro vacío y el contenido fuera.
    # st.html, no Markdown: con la imagen incrustada y tantos bloques
    # anidados, Markdown lo mostraba como código en crudo.
    st.html(
        "<div class='solid-panel'>"
        f"<h2 style='text-align:center;'>{mi_dragon['NombreDragon']}</h2>"
        f"<p style='text-align:center;'><strong>Élément:</strong> {mi_dragon['Elemento']}</p>"
        + ceremony_html
        + f"<div class='speech-bubble'>💬 {greeting}</div>"
        + visual_html
        + f"<h3 style='text-align:center;'>Stade: {nombre_fase}</h3>"
        + "<div class='xp-container'>"
        + f"<div class='xp-fill' style='width: {pct}%;'></div>"
        + f"<div class='xp-text'>{xp_actual} / {max_xp} XP</div></div>"
        + f"<p class='next-stage'>{next_stage}</p>"
        + badges_html + needs_html
        + "<h3 style='text-align:center;'>💪 Zones renforcées</h3>"
        + areas_html + goal_html + journey_html
        + "</div>"
    )
    # Evolución con elección: al salir del huevo, cada alumno elige
    # el camino de su dragón y se queda para siempre.
    camino = str(mi_dragon.get("Camino") or "").strip().lower()
    if camino in ("nan", "none"):
        camino = ""
    if camino in EVOLUTION_PATHS:
        st.html(
            "<div class='solid-panel' style='padding:12px;text-align:center;'>"
            f"<strong>{EVOLUTION_PATHS[camino]['label']}</strong> · "
            f"{EVOLUTION_PATHS[camino]['desc']}</div>"
        )
    elif evolution_choice_due(xp_actual, camino):
        st.html(
            "<div class='solid-panel' style='padding:15px;text-align:center;'>"
            "<h3>✨ Ton dragon évolue ! Choisis son chemin</h3>"
            "<p>Ce choix reste pour toujours : chaque dragon est unique.</p></div>"
        )
        cols = st.columns(2)
        for col, (key, path) in zip(cols, EVOLUTION_PATHS.items()):
            with col:
                if st.button(f"{path['label']}\n{path['desc']}", key=f"path_{key}"):
                    update_student_fields(
                        df_dragones, st.session_state["current_user"],
                        st.session_state["current_class"], Camino=key)
                    st.balloons()
                    st.rerun()
    # La petición del día: el dragón pide una misión concreta según
    # los fallos debidos o el área que más necesita.
    request = daily_request(answers, merged_unit_questions(cfg))
    if request:
        q = request["question"]
        why = ("C'est une mission que tu avais ratée : réessaie, tu peux le faire !"
               if request["reason"] == "review"
               else "C'est ce dont ton dragon a le plus besoin aujourd'hui.")
        st.html(
            "<div class='solid-panel' style='padding:15px;text-align:center;'>"
            "<h3>📜 La demande du jour</h3>"
            f"<p><strong>{q['title']}</strong> · {AREAS.get(q.get('area',''), '')}</p>"
            f"<p>{why}</p></div>"
        )
        if st.button("⚔️ Aller à la Guilde", key="daily_request_go"):
            nav("missions")
            st.rerun()
    st.download_button(
        "🎓 Télécharger le diplôme de mon dragon (PDF)",
        data=diploma_pdf(
            st.session_state["current_user"], mi_dragon["NombreDragon"],
            nombre_fase, len(medals), xp_actual,
            datetime.now().strftime("%d/%m/%Y"),
        ),
        file_name=f"diplome-{mi_dragon['NombreDragon']}.pdf",
        mime="application/pdf",
    )
    _learned = []
    if not df_journal.empty:
        _mine = df_journal[
            (df_journal["Propietario"].astype(str) == st.session_state["current_user"])
            & (df_journal["Clase"].astype(str) == st.session_state["current_class"])
        ]
        _learned = [str(x) for x in _mine["Reflexion"].tolist()[:3]]
    _path = EVOLUTION_PATHS.get(camino, {}).get("label", "") if camino else ""
    st.download_button(
        "🪪 Télécharger le carnet de mon dragon (PDF)",
        data=carnet_pdf(
            st.session_state["current_user"], mi_dragon["NombreDragon"],
            mi_dragon["Elemento"], nombre_fase, xp_actual, _path,
            len(medals), int(mi_dragon.get("Racha") or 0),
            [(label, strengths[a]["correct"], strengths[a]["pct"])
             for a, label in AREAS.items()],
            _learned, datetime.now().strftime("%d/%m/%Y"),
            seal_names=[seal_for_unit(i)["name"] for i, u in
                        enumerate(units_for_course(cfg["Curso"]))
                        if u["id"] in medals],
        ),
        file_name=f"carnet-{mi_dragon['NombreDragon']}.pdf",
        mime="application/pdf",
    )

# --- EL GREMIO: UNIDAD ACTIVA DE LA CLASE + REPASO DE FALLOS ---
elif st.session_state["page"] == "missions":
    st.markdown("<div class='hero-header'><h1>La Guilde</h1></div>", unsafe_allow_html=True)
    cfg = my_config()
    unit = get_unit(cfg["Curso"], cfg["Unidad"])
    st.markdown(f"### ⚔️ {unit['title']}")
    st.caption("Nourris ton dragon : chaque bonne réponse le fait grandir "
               "et renforce une zone.")

    try:
        secret_code = st.secrets.get("secret_code")
    except Exception:
        secret_code = None
    if secret_code:
        with st.expander(f"🗝️ {t['secret_title']}", expanded=False):
            codigo = st.text_input("Code:", key="secret_code_input").upper()
            if st.button("Valider la Quête Secrète"):
                if codigo == str(secret_code).upper():
                    if "secret_code" not in st.session_state["answered_missions"]:
                        ganar_xp(df_dragones, st.session_state["current_user"],
                                 SECRET_CODE_XP, st.session_state["current_class"])
                        df_answers = register_answer(
                            df_answers, st.session_state["current_user"],
                            st.session_state["current_class"],
                            {"id": "secret_code", "title": "Quête secrète",
                             "question": "Code secret",
                             "correct_answer": "Code validé", "area": "culture"},
                            "Code validé", True, SECRET_CODE_XP,
                        )
                        st.session_state["answered_missions"].append("secret_code")
                        st.success(f"Quête accomplie ! +{SECRET_CODE_XP} XP")
                        st.balloons()
                    else:
                        st.warning("Tu as déjà validé ce code !")
                else:
                    st.error("Code invalide.")

    def render_mission(mission, xp_value, key_prefix):
        global df_answers, df_dragones
        m_id = mission["id"]
        area_label = AREAS.get(mission.get("area", ""), "")
        feed = AREA_FEEDS.get(mission.get("area", ""), "")
        with st.expander(f"{mission['title']} · {area_label} · {feed} · +{xp_value} XP"):
            st.markdown(f"<div id='game-question'>{mission['question']}</div>",
                        unsafe_allow_html=True)
            if st.button("🔊 Écouter la question", key=f"speak_{key_prefix}_{m_id}"):
                speak_current(mission["question"])
            already = set(st.session_state["answered_missions"]) | set(
                completed_missions(df_answers, st.session_state["current_user"],
                                   st.session_state["current_class"]))
            if m_id in already:
                st.info("✅ Mission déjà réussie ! Ton dragon a bien mangé.")
                return
            # Opciones barajadas: la correcta no vive siempre en el
            # mismo sitio, así no se memoriza la posición.
            options, correct_index = shuffled_options(
                mission,
                f"{st.session_state['current_user']}|{st.session_state['current_class']}",
            )
            selected = st.radio("Options :", options,
                                key=f"radio_{key_prefix}_{m_id}", index=None)
            if st.button("Valider la réponse", key=f"btn_{key_prefix}_{m_id}"):
                if selected is None:
                    st.warning("Sélectionne une option avant de valider.")
                    return
                correct = options.index(selected) == correct_index
                xp = xp_value if correct else 0
                df_answers = register_answer(
                    df_answers, st.session_state["current_user"],
                    st.session_state["current_class"],
                    {**mission,
                     "correct_answer": mission["options"][mission["correct"]]},
                    selected, correct, xp,
                )
                if correct:
                    st.session_state["answered_missions"].append(m_id)
                    ganar_xp(df_dragones, st.session_state["current_user"],
                             xp, st.session_state["current_class"])
                    st.success(f"Correct ! +{xp} XP et +{xp} écailles 🌟")
                    st.session_state["sound_to_play"] = "correct"
                    st.balloons()
                else:
                    st.error("❌ Pas encore. La bonne réponse était : "
                             f"**{mission['options'][mission['correct']]}**")
                    st.info(mission["explanation"])
                    st.info("Elle reviendra dans la révision pour nourrir "
                            "cette zone de ton dragon.")
                st.rerun()

    bank_questions = merged_unit_questions(cfg)
    todays = select_missions(
        bank_questions, my_answers(),
        seed=f"{st.session_state['current_user']}|{datetime.now():%Y-%m-%d}",
        count=5,
    )
    from collections import Counter
    counts = Counter(q.get("area", "") for q in bank_questions)
    st.caption(f"🎲 5 missions choisies pour toi dans une banque de "
               f"{len(bank_questions)} questions : elles changent chaque jour, "
               f"évitent celles déjà réussies et équilibrent les besoins "
               f"de ton dragon.")
    st.caption("🍎 Vocabulaire = Faim · ⚡ Grammaire = Énergie · "
               "💛 Compréhension et Culture = Humeur  |  Banque de l'unité : "
               + " · ".join(f"{AREAS[a]} {counts.get(a, 0)}" for a in AREAS))
    for mission in todays:
        render_mission(mission, mission.get("xp", 20), "unit")

    # Repaso espaciado con fechas: los fallos vuelven en 1, 3 y 7 días.
    due_ids, upcoming_ids = review_schedule(my_answers())
    bank = merged_bank()
    review = [bank[qid] for qid in due_ids if qid in bank]
    if review:
        st.markdown("### 🔁 Révision du jour : renforce tes zones faibles")
        st.caption("Ces questions reviennent au bon moment pour que tu "
                   "les retiennes pour de bon.")
        for mission in review:
            render_mission(mission, REVIEW_XP, "review")
    elif upcoming_ids:
        st.info("🔁 Ta prochaine révision arrive bientôt. "
                "Ton dragon digère ce qu'il a appris.")

# --- LA BOUTIQUE: ESCAMAS, ACCESORIOS Y COLORES ---
elif st.session_state["page"] == "boutique":
    st.markdown("<div class='hero-header'><h1>La Boutique</h1>"
                "<p>Personnalise ton dragon avec tes écailles</p></div>",
                unsafe_allow_html=True)
    _mask = (
        (df_dragones["Propietario"].astype(str) == st.session_state["current_user"])
        & (df_dragones["Clase"].astype(str) == st.session_state["current_class"])
    )
    if not _mask.any():
        st.error("Dragon introuvable. Reconnecte-toi.")
        st.stop()
    mi_dragon = df_dragones[_mask].iloc[0]
    scales = int(mi_dragon.get("Escamas") or 0)
    owned = owned_items(mi_dragon.get("Accesorios", "[]"))
    equipped = equipped_items(mi_dragon.get("Equipado", "{}"))
    # Vista previa en vivo: probar antes de comprar, sin guardar nada.
    preview_item = st.session_state.get("boutique_preview_item")
    preview_color = st.session_state.get("boutique_preview_color")
    preview_equipped = None
    if preview_item:
        preview_equipped = dict(equipped)
        item = next((i for i in BOUTIQUE if i["id"] == preview_item), None)
        if item:
            preview_equipped[item["slot"]] = preview_item
    visual_html, _ = get_dragon_visual(
        int(mi_dragon["XP"]), mi_dragon["Elemento"],
        mi_dragon.get("Equipado", "{}"), mi_dragon.get("Color", "naturel"),
        preview_equipado=preview_equipped, preview_color=preview_color,
    )
    st.html(
        f"<div class='solid-panel'>{visual_html}"
        f"<p style='text-align:center;'><strong>🐚 {scales} écailles</strong></p></div>",
    )
    if preview_item or preview_color:
        st.info("👀 Aperçu en direct : rien n'est acheté ni gardé.")
        if st.button("Retirer l'aperçu"):
            st.session_state.pop("boutique_preview_item", None)
            st.session_state.pop("boutique_preview_color", None)
            st.rerun()

    def save_boutique(new_scales, new_owned, new_equipped=None, new_color=None):
        fields = {"Escamas": new_scales, "Accesorios": json.dumps(new_owned)}
        if new_equipped is not None:
            fields["Equipado"] = json.dumps(new_equipped)
        if new_color is not None:
            fields["Color"] = new_color
        update_student_fields(df_dragones, st.session_state["current_user"],
                              st.session_state["current_class"], **fields)
        st.rerun()

    st.markdown("### Accessoires")
    cols = st.columns(2)
    for i, item in enumerate(BOUTIQUE):
        with cols[i % 2]:
            st.markdown(
                f"<div class='solid-panel boutique-item'>"
                f"<div class='emoji'>{item['emoji']}</div>"
                f"<div class='name'>{item['name']}</div>"
                f"<div class='price'>🐚 {item['price']} écailles</div></div>",
                unsafe_allow_html=True,
            )
            if item["id"] in owned:
                label = ("Retirer" if equipped.get(item["slot"]) == item["id"]
                         else "Porter")
                if st.button(label, key=f"equip_{item['id']}"):
                    save_boutique(scales, owned, equip(equipped, item["id"]))
            else:
                if st.button("👀 Essayer", key=f"preview_{item['id']}"):
                    st.session_state["boutique_preview_item"] = item["id"]
                    st.rerun()
                if st.button(f"Acheter · {item['price']} 🐚",
                             key=f"buy_{item['id']}", disabled=scales < item["price"]):
                    ok, new_scales, new_owned, msg = buy_item(scales, owned, item["id"])
                    if ok:
                        st.session_state.pop("boutique_preview_item", None)
                        save_boutique(new_scales, new_owned,
                                      equip(equipped, item["id"]))
                    else:
                        st.warning(msg)

    st.markdown("### Couleurs")
    cols = st.columns(2)
    for i, color in enumerate(COLORS):
        with cols[i % 2]:
            owned_color = color["price"] == 0 or f"color:{color['id']}" in owned
            current = (mi_dragon.get("Color") or "naturel") == color["id"]
            st.markdown(
                f"<div class='solid-panel boutique-item'>"
                f"<div class='name'>🎨 {color['name']}</div>"
                f"<div class='price'>"+("Actuelle" if current else "🐚 "+str(color["price"])+" écailles")+"</div></div>",
                unsafe_allow_html=True,
            )
            if not current and st.button("👀 Essayer", key=f"preview_color_{color['id']}"):
                st.session_state["boutique_preview_color"] = color["id"]
                st.rerun()
            if not current and st.button(
                "Appliquer" if owned_color else f"Acheter · {color['price']} 🐚",
                key=f"color_{color['id']}",
                disabled=not owned_color and scales < color["price"],
            ):
                ok, new_scales, new_owned, msg = buy_color(scales, owned, color["id"])
                if ok:
                    save_boutique(new_scales, new_owned, new_color=color["id"])
                else:
                    st.warning(msg)

    st.markdown("### Tenues complètes (moins cher en ensemble)")
    cols = st.columns(3)
    for i, outfit in enumerate(BOUTIQUE_SETS):
        with cols[i % 3]:
            price = set_price(outfit["id"], owned)
            names = ", ".join(
                next(item["name"] for item in BOUTIQUE if item["id"] == item_id)
                for item_id in outfit["items"]
            )
            st.markdown(
                f"<div class='solid-panel boutique-item'>"
                f"<div class='emoji'>{outfit['emoji']}</div>"
                f"<div class='name'>{outfit['name']}</div>"
                f"<div class='price'>{names}</div>"
                f"<div class='price'>🐚 {price} écailles</div></div>",
                unsafe_allow_html=True,
            )
            if st.button("Porter la tenue" if price == 0 else f"Acheter · {price} 🐚",
                         key=f"set_{outfit['id']}", disabled=scales < price):
                ok, new_scales, new_owned, new_equipped, msg = buy_set(
                    scales, owned, equipped, outfit["id"])
                if ok:
                    save_boutique(new_scales, new_owned, new_equipped)
                else:
                    st.warning(msg)

# --- EL MURAL DIARIO Y GRIMORIO ---
elif st.session_state["page"] == "journal":
    st.markdown("<div class='hero-header'><h1>Le Mur du Jour</h1>"
                "<p>Comment tu te sens et ce que tu as appris</p></div>",
                unsafe_allow_html=True)
    with st.form("mural_form"):
        emocion = st.radio(
            "Comment tu te sens aujourd'hui ?",
            ["😀 Content", "🙂 Bien", "😐 Normal", "😕 Un peu perdu",
             "😴 Fatigué"],
            horizontal=True,
        )
        reflexion = st.text_area(
            "Aujourd'hui, j'ai appris...",
            placeholder="Aujourd'hui, j'ai appris...",
        )
        if st.form_submit_button(f"Publier sur le mur (+{JOURNAL_XP} XP)"):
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
                        st.session_state["current_class"], now_iso(), emocion,
                    ]],
                    columns=["Propietario", "Date", "Reflexion", "Clase",
                             "FechaISO", "Emocion"],
                )
                df_journal = pd.concat([new_entry, df_journal], ignore_index=True)
                save_data(df_journal, FILE_JOURNAL)
                if already_today:
                    st.success("Publié ! Les XP du mur sont déjà gagnés aujourd'hui.")
                else:
                    ganar_xp(df_dragones, st.session_state["current_user"],
                             JOURNAL_XP, st.session_state["current_class"])
                    st.success(f"Publié sur le mur ! +{JOURNAL_XP} XP")
                st.rerun()
            else:
                st.error("Écris ce que tu as appris aujourd'hui.")

    mis_entradas = df_journal[
        (df_journal["Propietario"].astype(str) == st.session_state["current_user"])
        & (df_journal["Clase"].astype(str) == st.session_state["current_class"])
    ] if not df_journal.empty else df_journal
    for _, row in mis_entradas.iterrows():
        st.markdown(
            f"<div class='solid-panel' style='padding:15px;'>"
            f"<small>{row['Date']} · {row.get('Emocion', '')}</small>"
            f"<br><i>{row['Reflexion']}</i></div>",
            unsafe_allow_html=True,
        )

# --- PANEL DEL PROFESOR ---
elif st.session_state["page"] == "teacher":
    if st.session_state.get("teacher_authenticated"):
        render_teacher_panel(df_dragones, df_answers, df_journal, df_classes, df_custom)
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

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button(f"🐉\n{t['home']}"):
            nav("home")
    with c2:
        if st.button(f"⚔️\n{t['guild']}"):
            nav("missions")
    with c3:
        if st.button("🛍️\nBoutique"):
            nav("boutique")
    with c4:
        if st.button(f"🧱\n{t['journal']}"):
            nav("journal")
    with c5:
        if st.button(f"🚪\n{t['logout']}"):
            st.session_state["current_user"] = None
            st.session_state["answered_missions"] = []
            nav("login")
