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

DRAGON_COLUMNS = [
    "Propietario", "NombreDragon", "Elemento", "XP",
    "Clase", "CodigoHash", "FechaAlta", "UltimaActividad",
]
JOURNAL_COLUMNS = ["Propietario", "Date", "Reflexion", "Clase", "FechaISO"]
ANSWER_COLUMNS = [
    "FechaISO", "Alias", "Clase", "MisionId", "Mision", "Pregunta",
    "Respuesta", "RespuestaCorrecta", "Correcta", "Intento", "XPConcedido",
]

_COLUMNS = {
    FILE_DRAGONS: DRAGON_COLUMNS,
    FILE_JOURNAL: JOURNAL_COLUMNS,
    FILE_ANSWERS: ANSWER_COLUMNS,
}
_COLLECTIONS = {
    FILE_DRAGONS: "dragon_students",
    FILE_JOURNAL: "dragon_journal",
    FILE_ANSWERS: "dragon_answers",
}

_cloud_client = None
_cloud_error = ""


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
    if file == FILE_DRAGONS and not df.empty:
        df["XP"] = pd.to_numeric(df["XP"], errors="coerce").fillna(0).astype(int)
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
    if file == FILE_DRAGONS:
        raw = f"{normalize_class(row.get('Clase'))}|{normalize_alias(row.get('Propietario'))}"
    elif file == FILE_ANSWERS:
        raw = "|".join(str(row.get(c, "")) for c in
                       ("FechaISO", "Alias", "Clase", "MisionId", "Intento"))
    else:
        raw = "|".join(str(row.get(c, "")) for c in
                       ("FechaISO", "Propietario", "Clase", "Reflexion"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:40]


def _sync_to_cloud(file, df):
    db = _firestore()
    if db is None:
        return False
    try:
        batch = db.batch()
        collection = db.collection(_COLLECTIONS[file])
        for _, row in df.iterrows():
            data = {c: (int(row[c]) if c == "XP" else str(row.get(c, "")))
                    for c in _COLUMNS[file]}
            batch.set(collection.document(_doc_id(file, row)), data)
        batch.commit()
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
    if file == FILE_DRAGONS:
        df["XP"] = pd.to_numeric(df["XP"], errors="coerce").fillna(0).astype(int)
    return df


def load_data(file):
    """Lee de Firestore si está configurado; si no, del CSV local."""
    cloud = _load_from_cloud(file)
    if cloud is not None:
        return cloud
    return _read_local(file)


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
