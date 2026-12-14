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
        needed = min(5, len(qids))
        if qids and sum(1 for qid in qids if qid in passed) >= needed:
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


# --- Segunda ronda: escena viva, repaso espaciado y viaje ---

import hashlib as _hashlib
import random as _random
from datetime import datetime as _datetime


def time_of_day(hour):
    """Momento del día para el hábitat: matin, jour, crepuscule o nuit."""
    hour = int(hour) % 24
    if 6 <= hour < 10:
        return "matin"
    if 10 <= hour < 18:
        return "jour"
    if 18 <= hour < 22:
        return "crepuscule"
    return "nuit"


def dragon_mood(last_activity_iso, today=None):
    """Saludo del dragón según los días sin venir, sin castigar.

    Devuelve (clave, mensaje en francés). Nunca resta XP ni racha de
    forma punitiva: si lleva días sin venir, dice que tiene hambre de
    aprender, no que esté enfadado.
    """
    today = today or date.today()
    try:
        last = _datetime.fromisoformat(
            str(last_activity_iso).replace("Z", "+00:00")
        ).date()
    except Exception:
        return "bonjour", "Bonjour ! Prêt à nourrir ton dragon ?"
    days = (today - last).days
    if days <= 0:
        return "content", "Te revoilà ! Ton dragon est content de te voir."
    if days == 1:
        return "bonjour", "Bonjour ! Ton dragon t'attendait pour déjeuner de français."
    if days <= 3:
        return "faim", "Ton dragon a un petit creux : une mission et il sera ravi !"
    return "faim", "Ton dragon rêvait de toi ! Nourris-le avec une mission, sans pression."


def review_schedule(answers, today=None):
    """Repaso espaciado: los fallos vuelven en 1, 3 y 7 días.

    Devuelve (debidas, próximas) como listas de ids. Una pregunta
    fallada una vez vuelve al día siguiente; si se vuelve a fallar,
    a los 3 días; a la tercera, a los 7. Al superarla sale del ciclo.
    Las respuestas antiguas sin fecha se consideran debidas ya.
    """
    today = today or date.today()
    state = {}
    for row in answers or []:
        qid = str(row.get("MisionId", ""))
        if not qid or qid == "secret_code":
            continue
        correct = str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si")
        try:
            day = date.fromisoformat(str(row.get("FechaISO", ""))[:10])
        except ValueError:
            day = None
        entry = state.setdefault(qid, {"fails": 0, "last_fail": None,
                                       "passed": False})
        if correct:
            entry["passed"] = True
        else:
            entry["fails"] += 1
            entry["last_fail"] = day
            entry["passed"] = False
    due, upcoming = [], []
    for qid, entry in state.items():
        if entry["passed"] or not entry["fails"]:
            continue
        wait = (1, 3, 7)[min(entry["fails"], 3) - 1]
        if entry["last_fail"] is None or \
                (today - entry["last_fail"]).days >= wait:
            due.append(qid)
        else:
            upcoming.append(qid)
    return due, upcoming


def shuffled_options(question, seed_text):
    """Opciones barajadas de forma estable para alumno+pregunta.

    Así la respuesta correcta no está siempre en la misma posición y
    no se memoriza el sitio, pero al recargar no cambia de sitio.
    Devuelve (opciones, índice correcto tras barajar).
    """
    options = list(question["options"])
    seed = int(_hashlib.sha256(
        f"{seed_text}|{question['id']}".encode("utf-8")
    ).hexdigest()[:12], 16)
    order = list(range(len(options)))
    _random.Random(seed).shuffle(order)
    shuffled = [options[i] for i in order]
    return shuffled, order.index(int(question["correct"]))


# Cada unidad tiene su sello: forma, color y nombre propios, para que
# coleccionarlos se vea distinto en el mapa, la guarida y el carnet.
UNIT_SEALS = [
    {"emoji": "🔶", "name": "Sceau du soleil"},
    {"emoji": "🔷", "name": "Sceau de la rivière"},
    {"emoji": "🟢", "name": "Sceau de la forêt"},
    {"emoji": "🟣", "name": "Sceau de la lune"},
    {"emoji": "⭐", "name": "Sceau de l'étoile"},
    {"emoji": "❤️", "name": "Sceau du cœur"},
    {"emoji": "🟠", "name": "Sceau de la flamme"},
    {"emoji": "🟡", "name": "Sceau de l'or"},
]


def seal_for_unit(index):
    return UNIT_SEALS[int(index) % len(UNIT_SEALS)]


def journey_nodes(answers, units, active_unit_id):
    """Mapa del viaje: cada unidad completada, actual o por venir."""
    medals = set(unit_medals(answers, units))
    nodes = []
    for i, unit in enumerate(units or []):
        if unit["id"] in medals:
            state = "done"
        elif unit["id"] == active_unit_id:
            state = "current"
        else:
            state = "locked"
        qids = [q["id"] for q in unit.get("questions", [])]
        passed = {
            str(row.get("MisionId", ""))
            for row in answers or []
            if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si")
        }
        nodes.append({
            "id": unit["id"], "title": unit["title"], "state": state,
            "done": min(sum(1 for qid in qids if qid in passed), min(5, len(qids))),
            "total": min(5, len(qids)), "seal": seal_for_unit(i),
        })
    return nodes


# Conjuntos de la boutique: comprar el conjunto sale más barato que
# las piezas sueltas y se equipa de una vez.
BOUTIQUE_SETS = [
    {"id": "sorcier", "name": "Tenue de sorcier", "emoji": "🧙",
     "items": ["chapeau", "lunettes"], "discount": 20},
    {"id": "royal", "name": "Tenue royale", "emoji": "👑",
     "items": ["couronne", "medaille"], "discount": 40},
    {"id": "printemps", "name": "Tenue de printemps", "emoji": "🌸",
     "items": ["fleur", "noeud", "echarpe"], "discount": 30},
]


def set_price(set_id, owned):
    """Precio del conjunto contando solo lo que falta por comprar."""
    outfit = next((s for s in BOUTIQUE_SETS if s["id"] == set_id), None)
    if outfit is None:
        return None
    missing = [i for i in outfit["items"] if i not in (owned or [])]
    if not missing:
        return 0
    total = sum(item["price"] for item in BOUTIQUE if item["id"] in missing)
    return max(10, total - outfit["discount"])


def buy_set(scales, owned, equipped, set_id):
    """Compra y equipa un conjunto. Devuelve (ok, escamas, owned, equipado, msg)."""
    outfit = next((s for s in BOUTIQUE_SETS if s["id"] == set_id), None)
    if outfit is None:
        return False, scales, owned, equipped, "Tenue introuvable."
    price = set_price(set_id, owned)
    if int(scales or 0) < price:
        return False, scales, owned, equipped, "Pas assez d'écailles."
    new_owned = list(owned or [])
    new_equipped = dict(equipped or {})
    for item_id in outfit["items"]:
        if item_id not in new_owned:
            new_owned.append(item_id)
        item = next(i for i in BOUTIQUE if i["id"] == item_id)
        new_equipped[item["slot"]] = item_id
    return True, int(scales) - price, new_owned, new_equipped, "Tenue portée !"


def weekly_accuracy(answers):
    """Aciertos por semana ISO para el gráfico del profesor."""
    weeks = {}
    for row in answers or []:
        try:
            day = date.fromisoformat(str(row.get("FechaISO", ""))[:10])
        except ValueError:
            continue
        monday = day - timedelta(days=day.weekday())
        stats = weeks.setdefault(monday.isoformat(),
                                 {"attempts": 0, "correct": 0})
        stats["attempts"] += 1
        if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si"):
            stats["correct"] += 1
    return [
        {"semana": week, "intentos": s["attempts"],
         "pct": round(100 * s["correct"] / s["attempts"]) if s["attempts"] else 0}
        for week, s in sorted(weeks.items())
    ]


# --- Necesidades Tamagotchi: cuidar al dragón practicando ---
# Cada necesidad se alimenta con un área: hambre con vocabulario,
# energía con gramática y ánimo con comprensión/cultura. Sin castigo:
# bajan despacio con los días y nunca llegan a cero del todo.
NEEDS = {
    "faim": {"label": "🍎 Faim", "areas": ("vocabulaire",),
             "ask": "J'ai faim de mots ! Nourris-moi avec du vocabulaire."},
    "energie": {"label": "⚡ Énergie", "areas": ("grammaire",),
                "ask": "Je suis fatigué… La grammaire me redonne de l'énergie !"},
    "humeur": {"label": "💛 Humeur", "areas": ("comprehension", "culture"),
               "ask": "Raconte-moi quelque chose : compréhension ou culture !"},
}


def dragon_needs(answers, today=None):
    """Nivel 5-100 de cada necesidad según aciertos recientes por área."""
    from datetime import date, datetime
    today = today or date.today()
    needs = {}
    for key, cfg in NEEDS.items():
        correct_days = []
        for row in answers or []:
            if str(row.get("Area", "")).strip().lower() not in cfg["areas"]:
                continue
            if str(row.get("Correcta", "")).lower() not in ("true", "1", "sí", "si"):
                continue
            try:
                day = datetime.fromisoformat(str(row.get("FechaISO", ""))[:19]).date()
            except ValueError:
                continue
            correct_days.append(day)
        if not correct_days:
            needs[key] = 55
            continue
        recent = sum(1 for d in correct_days if 0 <= (today - d).days <= 6)
        days_since = max(0, (today - max(correct_days)).days)
        needs[key] = max(5, min(100, 40 + 18 * recent - 10 * days_since))
    return needs


def neediest(needs):
    """La necesidad más baja, para que el dragón pida ayuda concreta."""
    key = min(needs, key=lambda k: needs[k])
    return key, NEEDS[key]["ask"]


def daily_request(answers, questions, today=None):
    """La petición del día: primero un fallo debido, si no el área
    que más necesita el dragón dentro de la unidad activa.

    Devuelve dict con question, reason ('review'|'need'|'new') o None
    si ya está todo superado.
    """
    questions = list(questions or [])
    if not questions:
        return None
    by_id = {q["id"]: q for q in questions}
    due, _ = review_schedule(answers, today)
    for qid in due:
        if qid in by_id:
            return {"question": by_id[qid], "reason": "review"}
    passed = {
        str(r.get("MisionId", ""))
        for r in answers or []
        if str(r.get("Correcta", "")).lower() in ("true", "1", "sí", "si")
    }
    pending = [q for q in questions if q["id"] not in passed]
    if not pending:
        return None
    needs = dragon_needs(answers, today)
    area_need = {}
    for key, cfg in NEEDS.items():
        for area in cfg["areas"]:
            area_need[area] = needs[key]
    pending.sort(key=lambda q: area_need.get(q.get("area", ""), 55))
    return {"question": pending[0], "reason": "need"}


# --- Evolución con elección: cada dragón sigue su camino ---
EVOLUTION_PATHS = {
    "ailes": {"label": "🪽 Ailes du vent", "emoji": "🪽",
              "desc": "De grandes ailes pour voler loin et vite."},
    "cristal": {"label": "💎 Cornes de cristal", "emoji": "💎",
                "desc": "Des cornes de cristal qui brillent dans la nuit."},
}
EVOLUTION_CHOICE_XP = 60


def evolution_choice_due(xp, camino):
    """Toca elegir camino al salir del huevo, una sola vez."""
    camino = str(camino or "").strip().lower()
    if camino in ("nan", "none"):
        camino = ""
    return int(xp or 0) >= EVOLUTION_CHOICE_XP and camino not in EVOLUTION_PATHS


def select_missions(questions, answers, seed="", count=5):
    """Elige misiones del banco: primero las no superadas, rotando por alumno.

    Así cada alumno ve una selección distinta y no siempre las mismas;
    las ya superadas solo vuelven cuando se agota el banco.
    """
    import hashlib

    passed = {
        str(row.get("MisionId", ""))
        for row in answers or []
        if str(row.get("Correcta", "")).lower() in ("true", "1", "sí", "si")
    }
    def key(question):
        return hashlib.md5(f"{seed}|{question['id']}".encode()).hexdigest()
    ordered = sorted(questions or [], key=key)
    fresh = [q for q in ordered if q["id"] not in passed]
    done = [q for q in ordered if q["id"] in passed]
    pool = fresh + done
    # Equilibrio por necesidad: cada día hay comida, energía y ánimo.
    groups = {
        "faim": [q for q in pool if q.get("area") == "vocabulaire"],
        "energie": [q for q in pool if q.get("area") == "grammaire"],
        "humeur": [q for q in pool if q.get("area") in ("comprehension", "culture")],
    }
    picked, used = [], set()
    for group in groups.values():
        for question in group[:1]:
            picked.append(question); used.add(question["id"])
    for question in pool:
        if len(picked) >= count:
            break
        if question["id"] not in used:
            picked.append(question); used.add(question["id"])
    return picked[:count]


# Qué necesidad alimenta cada categoría del banco.
AREA_FEEDS = {
    "vocabulaire": "🍎 nourrit la Faim",
    "grammaire": "⚡ donne de l'Énergie",
    "comprehension": "💛 améliore l'Humeur",
    "culture": "💛 améliore l'Humeur",
}
