"""Lógica Tamagotchi del dragón, sin pantalla: fácil de probar.

El dragón crece al alimentarlo con experiencia y cada actividad
fortalece un área concreta (vocabulario, gramática, comprensión o
cultura). Las escamas son la moneda de la boutique y van separadas
del XP: personalizar nunca frena la evolución.
"""

import json
from datetime import date, timedelta

# Umbrales recalibrados: con sesiones de unidad (5 x 20 XP), repaso
# (10 XP) y mural diario (10 XP), un curso entero da para llegar a
# legendario sin que sea cosa de una tarde.
STAGE_LIMITS = [60, 180, 420, 800]
STAGES = ["egg", "baby", "young", "adult", "legendary"]

AREAS = {
    "vocabulaire": "Vocabulaire",
    "grammaire": "Grammaire",
    "comprehension": "Compréhension",
    "culture": "Culture",
}

REVIEW_XP = 10
JOURNAL_XP = 10


def stage_for_xp(xp):
    xp = int(xp or 0)
    for stage, limit in zip(STAGES, STAGE_LIMITS):
        if xp < limit:
            return stage
    return "legendary"


def next_stage_xp(xp):
    """XP total que marca la siguiente evolución (None si legendario)."""
    xp = int(xp or 0)
    for limit in STAGE_LIMITS:
        if xp < limit:
            return limit
    return None


def area_strengths(answers):
    """Fuerza por área: aciertos y porcentaje a partir de respuestas.

    ``answers`` es una lista de dicts con claves Area y Correcta.
    """
    result = {area: {"correct": 0, "attempts": 0, "pct": 0} for area in AREAS}
    for row in answers or []:
        area = str(row.get("Area", "")).strip().lower()
        if area not in result:
            continue
        result[area]["attempts"] += 1
        if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si"):
            result[area]["correct"] += 1
    for stats in result.values():
        if stats["attempts"]:
            stats["pct"] = round(100 * stats["correct"] / stats["attempts"])
    return result


def failed_question_ids(answers):
    """Preguntas falladas y aún no superadas: vuelven en el repaso."""
    failed, passed = [], set()
    for row in answers or []:
        qid = str(row.get("MisionId", ""))
        if not qid or qid == "secret_code":
            continue
        if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si"):
            passed.add(qid)
        elif qid not in failed:
            failed.append(qid)
    return [qid for qid in failed if qid not in passed]


def unit_medals(answers, units):
    """Medallas: unidades con todas sus preguntas superadas."""
    passed = {
        str(row.get("MisionId", ""))
        for row in answers or []
        if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si")
    }
    medals = []
    for unit in units or []:
        qids = [q["id"] for q in unit.get("questions", [])]
        if qids and all(qid in passed for qid in qids):
            medals.append(unit["id"])
    return medals


def update_streak(last_day, streak, today=None):
    """Racha de días seguidos entrando a cuidar el dragón."""
    today = today or date.today()
    try:
        last = date.fromisoformat(str(last_day)[:10]) if last_day else None
    except ValueError:
        last = None
    if last == today:
        return max(int(streak or 0), 1), today.isoformat()
    if last == today - timedelta(days=1):
        return int(streak or 0) + 1, today.isoformat()
    return 1, today.isoformat()


def weekly_xp(answers, today=None):
    """XP ganado por la clase en la semana ISO actual."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    total = 0
    for row in answers or []:
        try:
            day = date.fromisoformat(str(row.get("FechaISO", ""))[:10])
        except ValueError:
            continue
        if day >= monday:
            total += int(row.get("XPConcedido") or 0)
    return total


# --- Boutique: accesorios y colores con escamas ---

BOUTIQUE = [
    {"id": "chapeau", "name": "Chapeau de sorcier", "emoji": "🎩", "slot": "tete", "price": 60},
    {"id": "couronne", "name": "Couronne dorée", "emoji": "👑", "slot": "tete", "price": 180},
    {"id": "noeud", "name": "Nœud papillon", "emoji": "🎀", "slot": "tete", "price": 50},
    {"id": "lunettes", "name": "Lunettes de soleil", "emoji": "🕶️", "slot": "yeux", "price": 70},
    {"id": "monocle", "name": "Monocle d'érudit", "emoji": "🧐", "slot": "yeux", "price": 90},
    {"id": "echarpe", "name": "Écharpe rouge", "emoji": "🧣", "slot": "cou", "price": 50},
    {"id": "medaille", "name": "Médaille du héros", "emoji": "🏅", "slot": "cou", "price": 120},
    {"id": "fleur", "name": "Fleur de printemps", "emoji": "🌸", "slot": "tete", "price": 40},
]

COLORS = [
    {"id": "naturel", "name": "Couleur naturelle", "hue": 0, "price": 0},
    {"id": "turquoise", "name": "Reflet turquoise", "hue": 55, "price": 80},
    {"id": "violet", "name": "Reflet violet", "hue": 95, "price": 80},
    {"id": "rose", "name": "Reflet rose", "hue": -55, "price": 80},
    {"id": "dore", "name": "Reflet doré", "hue": 25, "price": 140},
]


def _loads(value, fallback):
    if isinstance(value, (list, dict)):
        return value
    try:
        parsed = json.loads(value or "")
        return parsed if isinstance(parsed, type(fallback)) else fallback
    except Exception:
        return fallback


def owned_items(value):
    return _loads(value, [])


def equipped_items(value):
    return _loads(value, {})


def buy_item(scales, owned, item_id):
    """Compra un accesorio. Devuelve (ok, escamas, owned, mensaje)."""
    item = next((i for i in BOUTIQUE if i["id"] == item_id), None)
    if item is None:
        return False, scales, owned, "Article introuvable."
    if item_id in owned:
        return False, scales, owned, "Tu l'as déjà !"
    if int(scales or 0) < item["price"]:
        return False, scales, owned, "Pas assez d'écailles."
    return True, int(scales) - item["price"], owned + [item_id], "Acheté !"


def buy_color(scales, owned, color_id):
    color = next((c for c in COLORS if c["id"] == color_id), None)
    if color is None:
        return False, scales, owned, "Couleur introuvable."
    key = f"color:{color_id}"
    if key in owned or color["price"] == 0:
        return True, scales, owned, "Couleur appliquée !"
    if int(scales or 0) < color["price"]:
        return False, scales, owned, "Pas assez d'écailles."
    return True, int(scales) - color["price"], owned + [key], "Couleur achetée !"


def equip(equipped, item_id):
    item = next((i for i in BOUTIQUE if i["id"] == item_id), None)
    if item is None:
        return equipped
    new = dict(equipped or {})
    if new.get(item["slot"]) == item_id:
        new.pop(item["slot"], None)  # tocar otra vez lo quita
    else:
        new[item["slot"]] = item_id
    return new


def color_hue(color_id):
    color = next((c for c in COLORS if c["id"] == color_id), None)
    return color["hue"] if color else 0
