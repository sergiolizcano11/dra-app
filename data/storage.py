"""Guardado del progreso: local primero y nube opcional.

Modelo pensado para alumnado menor de edad:
- Cada alumno entra con un alias (por ejemplo su número de lista, A07),
  un código de clase dado por el profesor y un código personal de
  recuperación. No se piden nombre real, apellidos ni correo.
- El código personal no se guarda en claro: solo su huella (hash).
- Se guardan tres tablas separadas: dragones/progreso, respuestas de
  las misiones y entradas del grimorio. Así el profesor puede analizar
  aciertos, errores e intentos sin mezclarlos con el XP.

Sin configuración, todo queda en CSV locales. En Streamlit Cloud esos
CSV pueden perderse al reiniciar, por eso la app admite Firebase
Firestore: si en los Secrets de Streamlit existe
``firebase_service_account`` (la clave privada de la cuenta de
servicio, nunca en GitHub ni en el chat), cada guardado se copia a
Firestore y al arrancar se lee de allí. Las reglas de Firestore deben
denegar el acceso directo de clientes: solo entra el servidor de
Streamlit con esa cuenta de servicio. Ver docs/GUARDADO_Y_PROFESOR.md.
"""

import hashlib
import json
import os
import re
import secrets
import string
from datetime import datetime, timezone

import pandas as pd

FILE_DRAGONS = "dragones_db.csv"
FILE_JOURNAL = "grimorio_db.csv"
FILE_ANSWERS = "respuestas_db.csv"
FILE_CLASSES = "clases_db.csv"
FILE_CUSTOM_QUESTIONS = "preguntas_profesor_db.csv"

DRAGON_COLUMNS = [
    "Propietario", "NombreDragon", "Elemento", "XP",
    "Clase", "CodigoHash", "FechaAlta", "UltimaActividad",
    # Tamagotchi: escamas para la boutique, personalización y racha.
    "Escamas", "Accesorios", "Equipado", "Color", "Racha", "UltimoDia", "Camino",
]
JOURNAL_COLUMNS = ["Propietario", "Date", "Reflexion", "Clase", "FechaISO", "Emocion"]
ANSWER_COLUMNS = [
    "FechaISO", "Alias", "Clase", "MisionId", "Mision", "Pregunta",
    "Respuesta", "RespuestaCorrecta", "Correcta", "Intento", "XPConcedido",
    "Curso", "Unidad", "Area",
]
CLASS_COLUMNS = [
    "Clase", "Curso", "Unidad", "ObjetivoSemanal", "Archivada",
    "FechaActualizacion",
]

CUSTOM_QUESTION_COLUMNS = [
    "Id", "Curso", "Unidad", "Area", "Titulo", "Pregunta",
    "Opcion1", "Opcion2", "Opcion3", "Opcion4", "Correcta",
    "Explicacion", "XP", "Activa", "FechaAlta",
]

_COLUMNS = {
    FILE_DRAGONS: DRAGON_COLUMNS,
    FILE_JOURNAL: JOURNAL_COLUMNS,
    FILE_ANSWERS: ANSWER_COLUMNS,
    FILE_CLASSES: CLASS_COLUMNS,
    FILE_CUSTOM_QUESTIONS: CUSTOM_QUESTION_COLUMNS,
}
_COLLECTIONS = {
    FILE_DRAGONS: "dragon_students",
    FILE_JOURNAL: "dragon_journal",
    FILE_ANSWERS: "dragon_answers",
    FILE_CLASSES: "dragon_classes",
    FILE_CUSTOM_QUESTIONS: "dragon_custom_questions",
}
# Correcta NO es numérica: se guarda como True/False y convertirla
# a entero rompía la sincronización de respuestas con Firestore.
_NUMERIC_COLUMNS = {"XP", "Escamas", "Racha", "ObjetivoSemanal"}

_cloud_client = None
_cloud_error = ""
# Huellas de los documentos ya sincronizados en esta sesión: solo se
# escriben en Firestore los que han cambiado, no la tabla entera.
_synced_hashes = {}


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_alias(value):
    return re.sub(r"\s+", "", str(value or "")).upper()


def normalize_class(value):
    value = re.sub(r"\s+", "-", str(value or "").strip()).upper()
    return value or "SIN-CLASE"


def generate_personal_code():
    alphabet = string.ascii_uppercase + string.digits
    part = lambda: "".join(secrets.choice(alphabet) for _ in range(4))
    return f"DR-{part()}-{part()}"


def hash_personal_code(alias, clase, code):
    raw = f"{normalize_class(clase)}|{normalize_alias(alias)}|{str(code or '').strip().upper()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _ensure_columns(df, columns):
    df = df.copy()
    for col in columns:
        if col not in df.columns:
            df[col] = ""
    return df[columns]


def init_db():
    """Crea los CSV si faltan y añade columnas nuevas a los antiguos."""
    for file, columns in _COLUMNS.items():
        if not os.path.exists(file):
            pd.DataFrame(columns=columns).to_csv(file, index=False)
        else:
            try:
                df = pd.read_csv(file, dtype=str, keep_default_na=False)
            except Exception:
                df = pd.DataFrame(columns=columns)
            _ensure_columns(df, columns).to_csv(file, index=False)


def _read_local(file):
    columns = _COLUMNS[file]
    if not os.path.exists(file):
        return pd.DataFrame(columns=columns)
    try:
        df = pd.read_csv(file, dtype=str, keep_default_na=False)
    except Exception:
        return pd.DataFrame(columns=columns)
    df = _ensure_columns(df, columns)
    if not df.empty:
        for col in _NUMERIC_COLUMNS & set(columns):
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    return df


# --- Firebase Firestore opcional (solo servidor, clave en Secrets) ---

def _service_account_info():
    try:
        import streamlit as st

        value = st.secrets.get("firebase_service_account")
    except Exception:
        return None
    if not value:
        return None
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            return None
    try:
        return dict(value)
    except Exception:
        return None


def cloud_configured():
    return _service_account_info() is not None


def cloud_status():
    if not cloud_configured():
        return "local"
    return "error" if _cloud_error else "cloud"


def _firestore():
    """Devuelve el cliente de Firestore o None si no está configurado."""
    global _cloud_client, _cloud_error
    if _cloud_client is not None:
        return _cloud_client
    info = _service_account_info()
    if not info:
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        try:
            app = firebase_admin.get_app("dragon")
        except ValueError:
            app = firebase_admin.initialize_app(
                credentials.Certificate(info), name="dragon"
            )
        _cloud_client = firestore.client(app)
        _cloud_error = ""
    except Exception as exc:  # sin nube se sigue en local, sin romper la app
        _cloud_error = type(exc).__name__
        return None
    return _cloud_client


def _doc_id(file, row):
    if file == FILE_CUSTOM_QUESTIONS:
        raw = f"pregunta|{row.get('Id', '')}"
    elif file == FILE_CLASSES:
        raw = f"clase|{normalize_class(row.get('Clase'))}"
    elif file == FILE_DRAGONS:
        raw = f"{normalize_class(row.get('Clase'))}|{normalize_alias(row.get('Propietario'))}"
    elif file == FILE_ANSWERS:
        raw = "|".join(str(row.get(c, "")) for c in
                       ("FechaISO", "Alias", "Clase", "MisionId", "Intento"))
    else:
        raw = "|".join(str(row.get(c, "")) for c in
                       ("FechaISO", "Propietario", "Clase", "Reflexion"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:40]


def _row_data(file, row):
    data = {}
    for c in _COLUMNS[file]:
        value = row.get(c, "")
        data[c] = int(value or 0) if c in _NUMERIC_COLUMNS else str(value or "")
    return data


def _sync_to_cloud(file, df):
    """Escribe en Firestore solo los documentos nuevos o modificados."""
    db = _firestore()
    if db is None:
        return False
    try:
        batch = db.batch()
        collection = db.collection(_COLLECTIONS[file])
        pending = {}
        for _, row in df.iterrows():
            data = _row_data(file, row)
            doc_id = _doc_id(file, row)
            fingerprint = hashlib.sha256(
                json.dumps(data, sort_keys=True).encode("utf-8")
            ).hexdigest()
            if _synced_hashes.get((file, doc_id)) == fingerprint:
                continue
            batch.set(collection.document(doc_id), data)
            pending[(file, doc_id)] = fingerprint
        if pending:
            batch.commit()
            _synced_hashes.update(pending)
        return True
    except Exception as exc:
        global _cloud_error
        _cloud_error = type(exc).__name__
        return False


def _load_from_cloud(file):
    db = _firestore()
    if db is None:
        return None
    try:
        rows = [doc.to_dict() for doc in db.collection(_COLLECTIONS[file]).stream()]
    except Exception as exc:
        global _cloud_error
        _cloud_error = type(exc).__name__
        return None
    if not rows:
        return None
    df = _ensure_columns(pd.DataFrame(rows).fillna(""), _COLUMNS[file])
    for col in _NUMERIC_COLUMNS & set(_COLUMNS[file]):
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    # Lo leído de la nube ya está sincronizado: no reescribirlo.
    for _, row in df.iterrows():
        data = _row_data(file, row)
        _synced_hashes[(file, _doc_id(file, row))] = hashlib.sha256(
            json.dumps(data, sort_keys=True).encode("utf-8")
        ).hexdigest()
    return df


def load_data(file):
    """Lee de Firestore y del CSV local, fusionando sin duplicar.

    Si la nube aún no tiene una fila recién guardada en local (o la
    sincronización falló), la fila local no se pierde al recargar.
    """
    cloud = _load_from_cloud(file)
    local = _read_local(file)
    if cloud is None:
        return local
    if local.empty:
        return cloud
    seen = {_doc_id(file, row) for _, row in cloud.iterrows()}
    extra = [row for _, row in local.iterrows()
             if _doc_id(file, row) not in seen]
    if not extra:
        return cloud
    merged = pd.concat([cloud, pd.DataFrame(extra)], ignore_index=True)
    return _ensure_columns(merged, _COLUMNS[file])


def save_data(df, file):
    """Guarda en CSV local y, si hay Firebase, también en Firestore."""
    df = _ensure_columns(df, _COLUMNS[file])
    df.to_csv(file, index=False)
    _sync_to_cloud(file, df)
    return df


# --- Alumnos, respuestas y seguimiento ---

def find_student(df_dragones, alias, clase):
    alias, clase = normalize_alias(alias), normalize_class(clase)
    if df_dragones.empty:
        return None
    mask = (
        (df_dragones["Propietario"].astype(str).str.upper() == alias)
        & (df_dragones["Clase"].astype(str).str.upper() == clase)
    )
    rows = df_dragones[mask]
    return None if rows.empty else rows.iloc[0]


def completed_missions(df_answers, alias, clase):
    """Misiones ya superadas: no vuelven a dar XP al repetirlas."""
    if df_answers.empty:
        return []
    mask = (
        (df_answers["Alias"].astype(str).str.upper() == normalize_alias(alias))
        & (df_answers["Clase"].astype(str).str.upper() == normalize_class(clase))
        & (df_answers["Correcta"].astype(str).str.lower().isin(["true", "1", "sí", "si"]))
    )
    return sorted(df_answers.loc[mask, "MisionId"].astype(str).unique().tolist())


def register_answer(df_answers, alias, clase, mission, respuesta, correcta, xp):
    """Añade un intento al registro y lo guarda. Devuelve la tabla nueva."""
    alias, clase = normalize_alias(alias), normalize_class(clase)
    previous = 0
    if not df_answers.empty:
        mask = (
            (df_answers["Alias"].astype(str).str.upper() == alias)
            & (df_answers["Clase"].astype(str).str.upper() == clase)
            & (df_answers["MisionId"].astype(str) == str(mission["id"]))
        )
        previous = int(mask.sum())
    row = {
        "FechaISO": now_iso(),
        "Alias": alias,
        "Clase": clase,
        "MisionId": mission["id"],
        "Mision": mission.get("title", mission["id"]),
        "Pregunta": mission.get("question", ""),
        "Respuesta": respuesta,
        "RespuestaCorrecta": mission.get("correct_answer", ""),
        "Correcta": str(bool(correcta)),
        "Intento": str(previous + 1),
        "XPConcedido": str(int(xp)),
        "Curso": mission.get("course", ""),
        "Unidad": mission.get("unit", ""),
        "Area": mission.get("area", ""),
    }
    df_answers = pd.concat([df_answers, pd.DataFrame([row])], ignore_index=True)
    return save_data(df_answers, FILE_ANSWERS)


def touch_student(df_dragones, alias, clase):
    mask = (
        (df_dragones["Propietario"].astype(str).str.upper() == normalize_alias(alias))
        & (df_dragones["Clase"].astype(str).str.upper() == normalize_class(clase))
    )
    if mask.any():
        df_dragones.loc[mask, "UltimaActividad"] = now_iso()
    return df_dragones


# --- Configuración por clase (curso, unidad activa, objetivo) ---

def class_config(df_classes, clase, default_course="1ESO", default_unit=""):
    """Configuración de una clase; valores por defecto si no existe."""
    clase = normalize_class(clase)
    if df_classes is not None and not df_classes.empty:
        rows = df_classes[df_classes["Clase"].astype(str).str.upper() == clase]
        if not rows.empty:
            row = rows.iloc[0]
            return {
                "Clase": clase,
                "Curso": str(row.get("Curso") or default_course),
                "Unidad": str(row.get("Unidad") or default_unit),
                "ObjetivoSemanal": int(row.get("ObjetivoSemanal") or 0),
                "Archivada": str(row.get("Archivada", "")).lower() in ("true", "1", "sí", "si"),
            }
    return {
        "Clase": clase, "Curso": default_course, "Unidad": default_unit,
        "ObjetivoSemanal": 0, "Archivada": False,
    }


def save_class_config(df_classes, clase, curso, unidad, objetivo, archivada=False):
    clase = normalize_class(clase)
    row = {
        "Clase": clase, "Curso": curso, "Unidad": unidad,
        "ObjetivoSemanal": int(objetivo or 0),
        "Archivada": str(bool(archivada)),
        "FechaActualizacion": now_iso(),
    }
    if df_classes is None or df_classes.empty:
        df_classes = pd.DataFrame(columns=CLASS_COLUMNS)
    mask = df_classes["Clase"].astype(str).str.upper() == clase
    if mask.any():
        for key, value in row.items():
            df_classes.loc[mask, key] = value
    else:
        df_classes = pd.concat([df_classes, pd.DataFrame([row])], ignore_index=True)
    return save_data(df_classes, FILE_CLASSES)


def update_student_fields(df_dragones, alias, clase, **fields):
    """Actualiza campos de un alumno y guarda. Devuelve la tabla."""
    mask = (
        (df_dragones["Propietario"].astype(str).str.upper() == normalize_alias(alias))
        & (df_dragones["Clase"].astype(str).str.upper() == normalize_class(clase))
    )
    if mask.any():
        for key, value in fields.items():
            if key in df_dragones.columns:
                df_dragones.loc[mask, key] = value
        df_dragones.loc[mask, "UltimaActividad"] = now_iso()
        save_data(df_dragones, FILE_DRAGONS)
    return df_dragones


# --- Preguntas propias del profesor (sin tocar código) ---

def custom_questions(df_custom, curso=None, unidad=None, only_active=True):
    """Preguntas del profesor como dicts con el formato de las misiones."""
    result = []
    if df_custom is None or df_custom.empty:
        return result
    for _, row in df_custom.iterrows():
        if only_active and str(row.get("Activa", "True")).lower() not in (
                "true", "1", "sí", "si"):
            continue
        if curso and str(row.get("Curso", "")) != curso:
            continue
        if unidad and str(row.get("Unidad", "")) != unidad:
            continue
        result.append({
            "id": str(row["Id"]),
            "title": str(row.get("Titulo") or "Question du professeur"),
            "question": str(row.get("Pregunta", "")),
            "options": [str(row.get(f"Opcion{i}", "")) for i in range(1, 5)],
            "correct": int(row.get("Correcta") or 0),
            "xp": int(row.get("XP") or 20),
            "area": str(row.get("Area") or "vocabulaire"),
            "explanation": str(row.get("Explicacion") or ""),
            "course": str(row.get("Curso", "")),
            "unit": str(row.get("Unidad", "")),
            "custom": True,
        })
    return result


def add_custom_question(df_custom, curso, unidad, area, titulo, pregunta,
                        opciones, correcta, explicacion, xp=20):
    """Añade una pregunta del profesor y guarda. Devuelve (tabla, id)."""
    stamp = now_iso()
    qid = "prof-" + hashlib.sha256(
        f"{stamp}|{pregunta}".encode("utf-8")).hexdigest()[:10]
    row = {
        "Id": qid, "Curso": curso, "Unidad": unidad, "Area": area,
        "Titulo": titulo, "Pregunta": pregunta,
        "Opcion1": opciones[0], "Opcion2": opciones[1],
        "Opcion3": opciones[2], "Opcion4": opciones[3],
        "Correcta": int(correcta), "Explicacion": explicacion,
        "XP": str(int(xp)), "Activa": "True", "FechaAlta": stamp,
    }
    if df_custom is None or df_custom.empty:
        df_custom = pd.DataFrame(columns=CUSTOM_QUESTION_COLUMNS)
    df_custom = pd.concat([df_custom, pd.DataFrame([row])], ignore_index=True)
    return save_data(df_custom, FILE_CUSTOM_QUESTIONS), qid


def set_custom_question_active(df_custom, qid, active):
    mask = df_custom["Id"].astype(str) == str(qid)
    if mask.any():
        df_custom.loc[mask, "Activa"] = str(bool(active))
        return save_data(df_custom, FILE_CUSTOM_QUESTIONS)
    return df_custom
