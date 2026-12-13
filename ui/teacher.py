"""Panel del profesor: seguimiento de alumnos, respuestas y grimorio.

Solo se abre con la contraseña guardada en los Secrets de Streamlit
(``prof_password``). No hay contraseña por defecto en el código: si no
está configurada, el panel explica cómo activarla y no muestra datos.
El panel trabaja con alias y código de clase, sin nombres reales.
"""

import io

import pandas as pd
import streamlit as st

from data.storage import cloud_status


def _stage_name(xp):
    xp = int(xp or 0)
    if xp < 100:
        return "Huevo"
    if xp < 300:
        return "Bebé"
    if xp < 600:
        return "Joven"
    if xp < 1000:
        return "Adulto"
    return "Legendario"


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
            "Etapa": _stage_name(dragon["XP"]),
            "XP": int(dragon["XP"]),
            "Misiones superadas": int(missions_done),
            "Intentos": attempts,
            "Aciertos": correct,
            "% acierto": round(100 * correct / attempts) if attempts else 0,
            "Entradas grimorio": len(journal),
            "Última actividad": dragon.get("UltimaActividad", ""),
        })
    return pd.DataFrame(rows)


def missions_table(df_answers):
    if df_answers.empty:
        return pd.DataFrame(columns=[
            "Misión", "Intentos", "Alumnos", "Aciertos", "% acierto",
            "Error más frecuente",
        ])
    rows = []
    for _, group in df_answers.groupby(["MisionId", "Mision"], dropna=False):
        correct = int(_is_correct(group["Correcta"]).sum())
        wrong = group[~_is_correct(group["Correcta"])]
        common_wrong = (
            wrong["Respuesta"].astype(str).mode().iloc[0] if not wrong.empty else "—"
        )
        rows.append({
            "Misión": group["Mision"].iloc[0],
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
        df_journal.to_excel(writer, sheet_name="Grimorio", index=False)
        df_missions.to_excel(writer, sheet_name="Misiones", index=False)
    return buffer.getvalue()


def render_teacher_panel(df_dragones, df_answers, df_journal):
    st.markdown(
        "<div class='hero-header'><h1>Espace professeur</h1>"
        "<p>Seguimiento por alias y clase, sin nombres reales</p></div>",
        unsafe_allow_html=True,
    )
    status = cloud_status()
    if status == "cloud":
        st.success("☁️ Guardado en la nube activo: los datos vienen de Firestore.")
    elif status == "error":
        st.warning("⚠️ Firebase está configurado pero no responde; se muestran los datos locales.")
    else:
        st.info(
            "💾 Guardado local (CSV). En Streamlit Cloud puede perderse al reiniciar: "
            "para conservar el progreso entre sesiones hay que conectar Firebase "
            "(ver docs/GUARDADO_Y_PROFESOR.md)."
        )

    if df_dragones.empty:
        st.info("Todavía no hay alumnos registrados.")
        return

    classes = ["Todas"] + sorted(df_dragones["Clase"].astype(str).unique().tolist())
    clase = st.selectbox("Clase / curso", classes)
    if clase != "Todas":
        df_dragones = df_dragones[df_dragones["Clase"].astype(str) == clase]
        df_answers = df_answers[df_answers["Clase"].astype(str) == clase] \
            if not df_answers.empty else df_answers
        df_journal = df_journal[df_journal["Clase"].astype(str) == clase] \
            if not df_journal.empty else df_journal

    df_students = students_table(df_dragones, df_answers, df_journal)
    df_missions = missions_table(df_answers)

    attempts = len(df_answers)
    accuracy = (
        round(100 * int(_is_correct(df_answers["Correcta"]).sum()) / attempts)
        if attempts else 0
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Alumnos", len(df_students))
    c2.metric("XP media", int(df_students["XP"].mean()) if not df_students.empty else 0)
    c3.metric("Respuestas", attempts)
    c4.metric("% acierto", f"{accuracy}%")

    st.markdown("### Alumnos y progreso")
    st.dataframe(df_students, use_container_width=True, hide_index=True)

    st.markdown("### Análisis por misión")
    st.caption("Ordenado de menor a mayor acierto: arriba, lo que conviene repasar en clase.")
    st.dataframe(df_missions, use_container_width=True, hide_index=True)

    st.markdown("### Detalle de un alumno")
    alias = st.selectbox("Alias", sorted(df_students["Alias"].astype(str).unique().tolist()))
    student_answers = df_answers[df_answers["Alias"].astype(str) == alias] \
        if not df_answers.empty else df_answers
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
    student_journal = df_journal[df_journal["Propietario"].astype(str) == alias] \
        if not df_journal.empty else df_journal
    if not student_journal.empty:
        st.markdown("#### Grimorio")
        for _, entry in student_journal.iterrows():
            st.markdown(
                f"<div class='solid-panel' style='padding:14px;'>"
                f"<small>{entry.get('FechaISO') or entry.get('Date')}</small>"
                f"<br><i>{entry['Reflexion']}</i></div>",
                unsafe_allow_html=True,
            )

    st.markdown("### Descargar para evaluar")
    st.download_button(
        "Descargar Excel completo",
        data=_excel_bytes(df_students, df_answers, df_journal, df_missions),
        file_name="seguimiento_dragon.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    st.download_button(
        "Descargar respuestas en CSV",
        data=df_answers.to_csv(index=False).encode("utf-8"),
        file_name="respuestas_dragon.csv",
        mime="text/csv",
    )
