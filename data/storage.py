"""Guardado local del progreso (archivos CSV).

Este es el modelo de datos que usa la app: dos archivos en la misma
carpeta que app.py.
- dragones_db.csv: Propietario, NombreDragon, Elemento, XP
- grimorio_db.csv: Propietario, Date, Reflexion

NOTA: en el repositorio también hay archivos de Firebase
(data/database.py y core/state_manager.py), pero app.py nunca los usa:
usan otro modelo de usuario distinto. No se mezclan con este módulo.
Si algún día se quiere guardar en la nube, ese cambio se haría aquí,
sin tocar las pantallas ni la lógica del juego.
"""

import os

import pandas as pd

FILE_DRAGONS = "dragones_db.csv"
FILE_JOURNAL = "grimorio_db.csv"

DRAGON_COLUMNS = ["Propietario", "NombreDragon", "Elemento", "XP"]
JOURNAL_COLUMNS = ["Propietario", "Date", "Reflexion"]


def init_db():
    """Crea los archivos CSV vacíos si todavía no existen."""
    if not os.path.exists(FILE_DRAGONS):
        pd.DataFrame(columns=DRAGON_COLUMNS).to_csv(FILE_DRAGONS, index=False)
    if not os.path.exists(FILE_JOURNAL):
        pd.DataFrame(columns=JOURNAL_COLUMNS).to_csv(FILE_JOURNAL, index=False)


def load_data(file):
    """Lee un CSV y devuelve su tabla."""
    return pd.read_csv(file)


def save_data(df, file):
    """Guarda una tabla en su CSV (sobrescribe el archivo)."""
    df.to_csv(file, index=False)
