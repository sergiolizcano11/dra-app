"""Panel del profesor: seguimiento, configuración y demostración.

Solo se abre con la contraseña guardada en los Secrets de Streamlit
(``prof_password``). No hay contraseña por defecto en el código.
Trabaja con alias y código de clase, sin nombres reales. El ranking
de la clase solo se ve aquí, nunca entre alumnos.
"""

import io
import json

import pandas as pd
import streamlit as st

from core.logic import AREAS, area_strengths, stage_for_xp, weekly_accuracy
from data.questions import COURSES, course_labels, units_for_course
from data.storage import (
    CUSTOM_QUESTION_COLUMNS,
    FILE_CUSTOM_QUESTIONS,
    FILE_DRAGONS,
    add_custom_question,
    class_config,
    cloud_status,
    custom_questions,
    set_custom_question_active,
    generate_personal_code,
    hash_personal_code,
    normalize_class,
    save_class_config,
    save_data,
)

_STAGE_ES = {
    "egg": "Huevo", "baby": "Bebé", "young": "Joven",
    "adult": "Adulto", "legendary": "Legendario",
}


def _is_correct(series):
    return series.astype(str).str.lower().isin(["true", "1", "sí", "si"])


def students_table(df_dragones, df_answers, df_journal):
    rows = []
    for _, dragon in df_dragones.iterrows():
        alias, clase = str(dragon["Propietario"]), str(dragon["Clase"])
        answers = df_answers[
            (df_answers["Alias"].astype(str) == alias)
            & (df_answers["Clase"].astype(str) == clase)
        ] if not df_answers.empty else df_answers
        journal = df_journal[
            (df_journal["Propietario"].astype(str) == alias)
            & (df_journal["Clase"].astype(str) == clase)
        ] if not df_journal.empty else df_journal
        attempts = len(answers)
        correct = int(_is_correct(answers["Correcta"]).sum()) if attempts else 0
        missions_done = (
            answers.loc[_is_correct(answers["Correcta"]), "MisionId"].nunique()
            if attempts else 0
        )
        rows.append({
            "Alias": alias,
            "Clase": clase,
            "Dragón": dragon["NombreDragon"],
            "Elemento": dragon["Elemento"],
            "Etapa": _STAGE_ES[stage_for_xp(dragon["XP"])],
            "XP": int(dragon["XP"]),
            "Escamas": int(dragon.get("Escamas") or 0),
            "Racha": int(dragon.get("Racha") or 0),
            "Misiones superadas": int(missions_done),
            "Intentos": attempts,
            "Aciertos": correct,
            "% acierto": round(100 * correct / attempts) if attempts else 0,
            "Entradas mural": len(journal),
            "Última actividad": dragon.get("UltimaActividad", ""),
        })
    return pd.DataFrame(rows)


def missions_table(df_answers):
    columns = ["Misión", "Área", "Intentos", "Alumnos", "Aciertos",
               "% acierto", "Error más frecuente"]
    if df_answers.empty:
        return pd.DataFrame(columns=columns)
    rows = []
    for _, group in df_answers.groupby(["MisionId", "Mision"], dropna=False):
        correct = int(_is_correct(group["Correcta"]).sum())
        wrong = group[~_is_correct(group["Correcta"])]
        common_wrong = (
            wrong["Respuesta"].astype(str).mode().iloc[0] if not wrong.empty else "—"
        )
        rows.append({
            "Misión": group["Mision"].iloc[0],
            "Área": AREAS.get(str(group.get("Area", pd.Series([""])).iloc[0]), "—"),
            "Intentos": len(group),
            "Alumnos": group["Alias"].nunique(),
            "Aciertos": correct,
            "% acierto": round(100 * correct / len(group)) if len(group) else 0,
            "Error más frecuente": common_wrong,
        })
    return pd.DataFrame(rows).sort_values("% acierto")


def _excel_bytes(df_students, df_answers, df_journal, df_missions):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_students.to_excel(writer, sheet_name="Alumnos", index=False)
        df_answers.to_excel(writer, sheet_name="Respuestas", index=False)
        df_journal.to_excel(writer, sheet_name="Mural", index=False)
        df_missions.to_excel(writer, sheet_name="Misiones", index=False)
    return buffer.getvalue()


def _demo_data():
    """Datos de ejemplo para el tribunal, sin tocar datos reales."""
    dragons = pd.DataFrame([
        ["A03", "Ignis", "🔥 Feu (Fuego)", 640, "DEMO-2026", "", "", "2026-12-13", 120, "[]", "{}", "naturel", 6, ""],
        ["A07", "Aqualis", "💧 Eau (Agua)", 430, "DEMO-2026", "", "", "2026-12-13", 85, "[]", "{}", "naturel", 4, ""],
        ["A12", "Sylva", "🌿 Plante (Planta)", 210, "DEMO-2026", "", "", "2026-12-12", 40, "[]", "{}", "naturel", 2, ""],
    ], columns=["Propietario", "NombreDragon", "Elemento", "XP", "Clase",
                "CodigoHash", "FechaAlta", "UltimaActividad", "Escamas",
                "Accesorios", "Equipado", "Color", "Racha", "UltimoDia"])
    answers = pd.DataFrame([
        ["2026-12-13T09:00:00+00:00", "A03", "DEMO-2026", "demo1", "Futur simple",
         "Demain, je ___ au marché.", "irai", "irai", "True", "1", "20", "3ESO", "3eso-u1", "grammaire"],
        ["2026-12-13T09:02:00+00:00", "A07", "DEMO-2026", "demo1", "Futur simple",
         "Demain, je ___ au marché.", "vais", "irai", "False", "1", "0", "3ESO", "3eso-u1", "grammaire"],
        ["2026-12-13T09:05:00+00:00", "A12", "DEMO-2026", "demo2", "La ville",
         "Où peut-on acheter du pain ?", "À la boulangerie", "À la boulangerie",
         "True", "1", "20", "3ESO", "3eso-u2", "vocabulaire"],
    ], columns=["FechaISO", "Alias", "Clase", "MisionId", "Mision", "Pregunta",
                "Respuesta", "RespuestaCorrecta", "Correcta", "Intento",
                "XPConcedido", "Curso", "Unidad", "Area"])
    journal = pd.DataFrame([
        ["A03", "13/12 09:10", "Aujourd'hui, j'ai appris le futur simple.",
         "DEMO-2026", "2026-12-13T09:10:00+00:00", "😀 Content"],
    ], columns=["Propietario", "Date", "Reflexion", "Clase", "FechaISO", "Emocion"])
    classes = pd.DataFrame(
        [["DEMO-2026", "3ESO", "3eso-u1", 500, "False", ""]],
        columns=["Clase", "Curso", "Unidad", "ObjetivoSemanal", "Archivada",
                 "FechaActualizacion"],
    )
    return dragons, answers, journal, classes


def render_teacher_panel(df_dragones, df_answers, df_journal, df_classes=None, df_custom=None):
    demo = bool(st.session_state.get("teacher_demo"))
    if demo:
        df_dragones, df_answers, df_journal, df_classes = _demo_data()

    st.markdown(
        "<div class='hero-header'><h1>Espace professeur</h1>"
        "<p>Seguimiento por alias y clase, sin nombres reales</p></div>",
        unsafe_allow_html=True,
    )
    if demo:
        st.warning("🎭 Modo demostración para el tribunal: datos de ejemplo, "
                   "no se toca ningún dato real.")
    if st.button("Salir del modo demostración" if demo else
                 "🎭 Modo demostración para el tribunal"):
        st.session_state["teacher_demo"] = not demo
        st.rerun()

    # --- Apartado de prueba para el tribunal ---
    with st.expander("🎓 Prueba para el tribunal: guion de demostración (5 minutos)"):
        st.markdown(
            "**Objetivo:** enseñar el recurso funcionando sin tocar datos reales.\n\n"
            "1. **Activa el modo demostración** (botón de arriba): el panel se llena "
            "de datos de ejemplo y ningún dato real se modifica.\n"
            "2. **Guarida:** enseña el dragón, sus necesidades 🍎 Faim / ⚡ Énergie / "
            "💛 Humeur y explica que cada categoría del banco alimenta una: "
            "vocabulario, gramática y comprensión/cultura.\n"
            "3. **Guilde:** muestra las 5 misiones del día elegidas de un banco de "
            "15 por unidad (180 en total), distintas por alumno y sin repetir las "
            "ya superadas; acierta una y se oye el sonido suave.\n"
            "4. **Evolución:** cuenta la elección de camino (Ailes du vent o Cornes "
            "de cristal), visible sobre el dragón, y los sellos con forma propia "
            "por unidad.\n"
            "5. **Panel:** enseña el seguimiento por alias y clase, sin nombres "
            "reales, el ranking solo para el profesor y la configuración de "
            "curso/unidad por clase.\n"
            "6. **Cierre:** descarga el carnet imprimible y el diploma: lo digital "
            "deja huella en papel para la libreta y la familia.\n\n"
            "**Plan B sin wifi:** lleva la guía viva en PDF impresa o en el móvil, "
            "capturas de la guarida y la Guilde, y un carnet de ejemplo impreso. "
            "La demostración se puede contar entera sin conexión.\n\n"
            "**Datos de menores:** solo alias, código de clase y código personal "
            "con huella; sin apellidos, correos ni fotos. El ranking nunca es público."
        )
        st.checkbox("He practicado el guion una vez en voz alta", key="tribunal_practiced")
        st.checkbox("Llevo el plan B sin wifi (guía PDF y capturas)", key="tribunal_plan_b")

    status = cloud_status()
    if status == "cloud":
        st.success("☁️ Guardado en la nube activo: los datos vienen de Firestore.")
    elif status == "error":
        st.warning("⚠️ Firebase está configurado pero no responde; se muestran los datos locales.")
    else:
        st.info("💾 Guardado local (CSV). Para conservar el progreso entre "
                "sesiones hay que conectar Firebase (ver docs/GUARDADO_Y_PROFESOR.md).")

    if df_custom is None:
        df_custom = pd.DataFrame(columns=CUSTOM_QUESTION_COLUMNS)
    if df_classes is None:
        df_classes = pd.DataFrame(columns=[
            "Clase", "Curso", "Unidad", "ObjetivoSemanal", "Archivada",
            "FechaActualizacion",
        ])

    # --- Configuración por clase ---
    st.markdown("### Configurar una clase")
    st.caption("Elige el código de clase, su curso y la unidad activa: "
               "el alumnado solo verá las misiones de esa unidad.")
    known = sorted(df_dragones["Clase"].astype(str).unique().tolist()) \
        if not df_dragones.empty else []
    clase_input = st.text_input(
        "Código de clase", value=known[0] if known else "",
        placeholder="Ex. 3E-2026", key="teacher_class_code",
    )
    clase_norm = normalize_class(clase_input) if clase_input else ""
    current = class_config(df_classes, clase_norm) if clase_norm else None
    labels = course_labels()
    course_keys = list(COURSES.keys())
    curso = st.selectbox(
        "Curso", course_keys,
        index=course_keys.index(current["Curso"]) if current and current["Curso"] in course_keys else 0,
        format_func=lambda key: labels[key], key="teacher_course",
    )
    units = units_for_course(curso)
    unit_ids = [unit["id"] for unit in units]
    unidad = st.selectbox(
        "Unidad activa", unit_ids,
        index=unit_ids.index(current["Unidad"]) if current and current["Unidad"] in unit_ids else 0,
        format_func=lambda uid: next(u["title"] for u in units if u["id"] == uid),
        key="teacher_unit",
    )
    objetivo = st.number_input(
        "Objetivo semanal de la clase (XP, 0 = sin objetivo)",
        min_value=0, max_value=10000, step=50,
        value=int(current["ObjetivoSemanal"]) if current else 0,
        key="teacher_goal",
    )
    if current and current["Archivada"]:
        st.warning("Esta clase está archivada: el alumnado no puede entrar.")
    if st.button("Guardar configuración de la clase", disabled=demo or not clase_norm):
        save_class_config(df_classes, clase_norm, curso, unidad, objetivo,
                          archivada=current["Archivada"] if current else False)
        st.success(f"Clase {clase_norm}: {labels[curso]}, unidad activa guardada.")
        st.rerun()


    # --- Editor de preguntas propias, sin tocar código ---
    st.markdown("### Mis preguntas (editor)")
    st.caption("Añade preguntas de tu libro por curso y unidad: aparecen "
               "en las misiones de la clase junto a las del banco. "
               "También puedes importar un CSV con las columnas de la "
               "plantilla y exportar las tuyas.")
    with st.form("custom_question_form"):
        q_curso = st.selectbox("Curso", course_keys,
                               format_func=lambda k: labels[k],
                               key="custom_course")
        q_units = units_for_course(q_curso)
        q_unidad = st.selectbox(
            "Unidad", [u["id"] for u in q_units],
            format_func=lambda uid: next(u["title"] for u in q_units
                                         if u["id"] == uid),
            key="custom_unit")
        q_area = st.selectbox("Área", list(AREAS.keys()),
                              format_func=lambda a: AREAS[a], key="custom_area")
        q_titulo = st.text_input("Título corto", placeholder="Ex. Le passé composé")
        q_pregunta = st.text_area("Pregunta (en francés)")
        q_opciones = [st.text_input(f"Opción {i + 1}", key=f"custom_opt_{i}")
                      for i in range(4)]
        q_correcta = st.radio("Respuesta correcta", [0, 1, 2, 3],
                              format_func=lambda i: f"Opción {i + 1}",
                              horizontal=True)
        q_explicacion = st.text_area("Explicación al fallar (en francés)")
        if st.form_submit_button("Añadir pregunta", disabled=demo):
            if q_pregunta.strip() and all(o.strip() for o in q_opciones):
                add_custom_question(df_custom, q_curso, q_unidad, q_area,
                                    q_titulo.strip() or "Question du professeur",
                                    q_pregunta.strip(),
                                    [o.strip() for o in q_opciones],
                                    int(q_correcta), q_explicacion.strip())
                st.success("Pregunta añadida: ya sale en las misiones.")
                st.rerun()
            else:
                st.error("Falta la pregunta o alguna opción.")

    mine = custom_questions(df_custom, only_active=False)
    if mine:
        st.markdown("#### Preguntas guardadas")
        active_ids = {q["id"] for q in custom_questions(df_custom)}
        for question in mine:
            cols = st.columns([5, 1])
            with cols[0]:
                state = "activa" if question["id"] in active_ids else "desactivada"
                st.markdown(
                    f"**{question['title']}** · {labels.get(question['course'], question['course'])} "
                    f"· {AREAS.get(question['area'], question['area'])} · {state}<br>"
                    f"<small>{question['question']}</small>",
                    unsafe_allow_html=True,
                )
            with cols[1]:
                label = "Desactivar" if question["id"] in active_ids else "Activar"
                if st.button(label, key=f"toggle_{question['id']}", disabled=demo):
                    set_custom_question_active(
                        df_custom, question["id"],
                        question["id"] not in active_ids)
                    st.rerun()
    template = pd.DataFrame(columns=CUSTOM_QUESTION_COLUMNS)
    st.download_button(
        "Descargar plantilla CSV de preguntas",
        data=template.to_csv(index=False).encode("utf-8"),
        file_name="plantilla_preguntas_dragon.csv", mime="text/csv",
    )
    st.download_button(
        "Exportar mis preguntas (CSV)",
        data=df_custom.to_csv(index=False).encode("utf-8"),
        file_name="mis_preguntas_dragon.csv", mime="text/csv",
    )
    uploaded = st.file_uploader("Importar preguntas (CSV)", type=["csv"],
                                key="custom_import")
    if uploaded is not None and st.button("Importar el CSV", disabled=demo):
        try:
            imported = pd.read_csv(uploaded, dtype=str, keep_default_na=False)
            missing = [c for c in CUSTOM_QUESTION_COLUMNS
                       if c not in imported.columns]
            if missing:
                st.error(f"DR-E04 · Faltan columnas: {', '.join(missing)}")
            else:
                merged = pd.concat([df_custom, imported], ignore_index=True)
                merged = merged.drop_duplicates(subset=["Id"], keep="last")
                save_data(merged, FILE_CUSTOM_QUESTIONS)
                st.success(f"Importadas: {len(imported)} preguntas.")
                st.rerun()
        except Exception:
            st.error("DR-E04 · No se pudo leer el CSV. Revisa el formato.")

    if df_dragones.empty:
        st.info("Todavía no hay alumnos registrados.")
        return

    classes = ["Todas"] + known
    clase = st.selectbox("Ver clase", classes, key="teacher_view_class")
    view_dragons, view_answers, view_journal = df_dragones, df_answers, df_journal
    if clase != "Todas":
        view_dragons = df_dragones[df_dragones["Clase"].astype(str) == clase]
        view_answers = df_answers[df_answers["Clase"].astype(str) == clase] \
            if not df_answers.empty else df_answers
        view_journal = df_journal[df_journal["Clase"].astype(str) == clase] \
            if not df_journal.empty else df_journal

    df_students = students_table(view_dragons, view_answers, view_journal)
    df_missions = missions_table(view_answers)
    attempts = len(view_answers)
    accuracy = (
        round(100 * int(_is_correct(view_answers["Correcta"]).sum()) / attempts)
        if attempts else 0
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Alumnos", len(df_students))
    c2.metric("XP media", int(df_students["XP"].mean()) if not df_students.empty else 0)
    c3.metric("Respuestas", attempts)
    c4.metric("% acierto", f"{accuracy}%")

    st.markdown("### Ranking de la clase (solo profesor)")
    ranking = df_students.sort_values(["XP", "% acierto"], ascending=False)
    st.dataframe(ranking, use_container_width=True, hide_index=True)

    st.markdown("### Análisis por misión")
    st.caption("Ordenado de menor a mayor acierto: arriba, lo que conviene repasar en clase.")
    st.dataframe(df_missions, use_container_width=True, hide_index=True)

    if not view_answers.empty and "Area" in view_answers.columns:
        strengths = area_strengths(view_answers.to_dict("records"))
        st.markdown("### Áreas de la clase")
        for area, label in AREAS.items():
            stats = strengths[area]
            st.markdown(
                f"<div class='area-row'><div class='area-label'>"
                f"<span>{label}</span><span>{stats['correct']}/{stats['attempts']} · {stats['pct']}%</span></div>"
                f"<div class='area-bar'><div class='area-fill' style='width:{stats['pct']}%'></div></div></div>",
                unsafe_allow_html=True,
            )


    # --- Analíticas con gráficos ---
    st.markdown("### Analíticas de la clase")
    weekly = weekly_accuracy(view_answers.to_dict("records")) \
        if not view_answers.empty else []
    if weekly:
        st.markdown("#### % de acierto por semana")
        st.bar_chart(pd.DataFrame(weekly).set_index("semana")[["pct"]])
    if not view_journal.empty and "Emocion" in view_journal.columns:
        emotions = view_journal["Emocion"].astype(str).value_counts()
        emotions = emotions[emotions.index != ""]
        if not emotions.empty:
            st.markdown("#### Mural emocional agregado")
            st.bar_chart(emotions)
    # Alumnado inactivo: más de 7 días sin actividad registrada.
    from datetime import date as _date
    inactive = []
    for _, dragon in view_dragons.iterrows():
        last = str(dragon.get("UltimaActividad", ""))[:10]
        try:
            days = (_date.today() - _date.fromisoformat(last)).days
        except ValueError:
            days = None
        if days is None or days > 7:
            inactive.append({
                "Alias": dragon["Propietario"], "Clase": dragon["Clase"],
                "Última actividad": last or "sin registro",
                "Días": days if days is not None else "—",
            })
    if inactive:
        st.markdown("#### Alumnos inactivos (más de 7 días)")
        st.caption("Para echarles una mano en clase, no para sancionar.")
        st.dataframe(pd.DataFrame(inactive), use_container_width=True,
                     hide_index=True)

    st.markdown("### Detalle de un alumno")
    alias = st.selectbox("Alias", sorted(df_students["Alias"].astype(str).unique().tolist()),
                         key="teacher_alias")
    student_answers = view_answers[view_answers["Alias"].astype(str) == alias] \
        if not view_answers.empty else view_answers
    if student_answers.empty:
        st.info("Este alumno todavía no ha respondido misiones.")
    else:
        detail = student_answers[[
            "FechaISO", "Mision", "Pregunta", "Respuesta",
            "RespuestaCorrecta", "Correcta", "Intento", "XPConcedido",
        ]].rename(columns={
            "FechaISO": "Fecha", "Mision": "Misión", "Correcta": "¿Acierto?",
            "XPConcedido": "XP",
        })
        st.dataframe(detail, use_container_width=True, hide_index=True)

    student_journal = view_journal[view_journal["Propietario"].astype(str) == alias] \
        if not view_journal.empty else view_journal
    if not student_journal.empty:
        st.markdown("#### Mural / grimorio")
        for _, entry in student_journal.iterrows():
            emotion = entry.get("Emocion", "")
            st.markdown(
                f"<div class='solid-panel' style='padding:14px;'>"
                f"<small>{entry.get('FechaISO') or entry.get('Date')} {emotion}</small>"
                f"<br><i>{entry['Reflexion']}</i></div>",
                unsafe_allow_html=True,
            )

    # --- Mural de la clase por fecha ---
    if not view_journal.empty:
        st.markdown("### Mural de la clase")
        mural = view_journal.sort_values("FechaISO", ascending=False)
        for _, entry in mural.head(30).iterrows():
            st.markdown(
                f"<div class='solid-panel' style='padding:12px;'>"
                f"<small>{entry.get('FechaISO') or entry.get('Date')} · "
                f"{entry['Propietario']} · {entry.get('Emocion', '')}</small>"
                f"<br><i>{entry['Reflexion']}</i></div>",
                unsafe_allow_html=True,
            )

    # --- Restablecer código personal ---
    st.markdown("### Restablecer código personal")
    st.caption("Si un alumno pierde su código, genera uno nuevo y dáselo "
               "en clase. Solo se muestra una vez.")
    if st.button("Generar código nuevo para este alumno", disabled=demo):
        student = view_dragons[view_dragons["Propietario"].astype(str) == alias]
        if not student.empty:
            student_class = str(student.iloc[0]["Clase"])
            new_code = generate_personal_code()
            mask = (
                (df_dragones["Propietario"].astype(str) == alias)
                & (df_dragones["Clase"].astype(str) == student_class)
            )
            df_dragones.loc[mask, "CodigoHash"] = hash_personal_code(
                alias, student_class, new_code
            )
            save_data(df_dragones, FILE_DRAGONS)
            st.success(f"Nuevo código para {alias} ({student_class}): **{new_code}**")

    # --- Archivar clase ---
    st.markdown("### Archivar una clase")
    st.caption("Primero descarga la copia completa; después archiva. "
               "Los datos no se borran, pero el alumnado ya no entra.")
    st.download_button(
        "Descargar copia completa (Excel)",
        data=_excel_bytes(df_students, view_answers, view_journal, df_missions),
        file_name="seguimiento_dragon.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    confirm = st.checkbox("He descargado la copia y quiero archivar esta clase",
                          key="teacher_archive_confirm")
    if st.button("Archivar clase", disabled=demo or not confirm or clase == "Todas"):
        cfg = class_config(df_classes, clase)
        save_class_config(df_classes, clase, cfg["Curso"], cfg["Unidad"],
                          cfg["ObjetivoSemanal"], archivada=True)
        st.success(f"Clase {clase} archivada.")
        st.rerun()

    st.markdown("### Copia de seguridad completa")
    st.caption("Todas las tablas en un JSON, por si hay que restaurar "
               "o cambiar de cuenta.")
    backup = {
        "dragones": df_dragones.to_dict("records"),
        "respuestas": df_answers.to_dict("records"),
        "mural": df_journal.to_dict("records"),
        "clases": df_classes.to_dict("records"),
        "preguntas_profesor": df_custom.to_dict("records"),
    }
    st.download_button(
        "Descargar copia completa (JSON)",
        data=json.dumps(backup, ensure_ascii=False, indent=1, default=str).encode("utf-8"),
        file_name="copia_seguridad_dragon.json", mime="application/json",
    )

    st.markdown("### Descargar para evaluar")
    st.download_button(
        "Descargar respuestas en CSV",
        data=view_answers.to_csv(index=False).encode("utf-8"),
        file_name="respuestas_dragon.csv",
        mime="text/csv",
    )
