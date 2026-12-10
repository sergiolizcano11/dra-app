"""Misiones del Gremio: preguntas, opciones y explicaciones.

Cada misión es un diccionario con:
- id: código único (se usa para no repetir la misión en la sesión)
- title: título que se ve en la lista
- question: pregunta que se muestra al alumno
- options: lista de respuestas posibles
- correct: posición (0, 1, 2 o 3) de la respuesta correcta en "options"
- xp: puntos que se ganan al acertar
- explanation: explicación que se muestra si se falla

Para añadir una pregunta nueva, se copia un bloque y se cambian los textos.
No hace falta tocar app.py ni la lógica del juego.
"""

MISSIONS = [
    {
        "id": "m_num",
        "title": "🔢 123 Les Nombres",
        "question": "10 stylos = 20€. 1 stylo = ?",
        "options": ["1€", "2€", "5€", "10€"],
        "correct": 1,
        "xp": 20,
        "explanation": "💡 Explication : Pour trouver le prix d'un stylo, il faut diviser le prix total par le nombre d'objets (20 ÷ 10 = 2).",
    },
    {
        "id": "m_fut",
        "title": "🚀 Futur Simple",
        "question": "Demain je ___ (manger)",
        "options": ["mange", "mangerai", "mangerais", "mangeais"],
        "correct": 1,
        "xp": 20,
        "explanation": "💡 Explication : Avec 'Demain', on utilise le futur simple. Le verbe manger à la 1ère personne prend la terminaison -ai (mangerai).",
    },
    {
        "id": "m_part",
        "title": "🍕 Partitifs",
        "question": "Je veux ___ eau",
        "options": ["du", "de la", "de l'", "des"],
        "correct": 2,
        "xp": 20,
        "explanation": "💡 Explication : 'Eau' est un nom féminin commençant par une voyelle. On utilise l'article partitif élidé 'de l''.",
    },
    {
        "id": "m_sport",
        "title": "🏃 Sport",
        "question": "Le sport dans l'eau c'est...",
        "options": ["Le tennis", "Le judo", "La natation", "Le football"],
        "correct": 2,
        "xp": 20,
        "explanation": "💡 Explication : La natation est l'activité sportive qui se pratique en milieu aquatique.",
    },
    {
        "id": "m_imp",
        "title": "📣 Impératif",
        "question": "(Courir) ___ vite !",
        "options": ["Cours", "Courir", "Courez", "Coures"],
        "correct": 0,
        "xp": 20,
        "explanation": "💡 Explication : À l'impératif présent, le verbe courir à la 2e personne du singulier (tu) s'écrit 'Cours' (sans 's' final pour les verbes en -er, mais avec un 's' pour courir).",
    },
    {
        "id": "m_odd",
        "title": "🌍 Quiz ODD",
        "question": "L'ODD 13 concerne...",
        "options": ["La pauvreté", "Le climat", "L'éducation", "La faim"],
        "correct": 1,
        "xp": 20,
        "explanation": "💡 Explication : L'Objectif de Développement Durable numéro 13 est 'Mesures relatives à la lutte contre les changements climatiques'.",
    },
    {
        "id": "m_svt",
        "title": "🌿 SVT (ODD)",
        "question": "Où jeter une bouteille plastique ?",
        "options": ["Poubelle verte", "Poubelle bleue", "Poubelle jaune", "Compost"],
        "correct": 2,
        "xp": 20,
        "explanation": "💡 Explication : Les emballages en plastique se trient et se recyclent dans la poubelle jaune.",
    },
    {
        "id": "m_geo",
        "title": "🗺️ Géo & Hist",
        "question": "Où sont nés les Jeux Olympiques ?",
        "options": ["En Italie", "En France", "En Grèce", "En Espagne"],
        "correct": 2,
        "xp": 20,
        "explanation": "💡 Explication : Les Jeux Olympiques antiques trouvent leur origine en Grèce (à Olympie).",
    },
    {
        "id": "m_math",
        "title": "📐 Maths",
        "question": "100m parcourus en 10s. Quelle est la vitesse ?",
        "options": ["10 m/s", "100 m/s", "1 m/s", "10 km/h"],
        "correct": 0,
        "xp": 20,
        "explanation": "💡 Explication : La vitesse se calcule en divisant la distance par le temps (100m ÷ 10s = 10 m/s).",
    },
    {
        "id": "m_fra",
        "title": "📚 Français",
        "question": "Synonyme de 'Gagner' :",
        "options": ["Perdre", "Échouer", "Remporter", "Finir"],
        "correct": 2,
        "xp": 20,
        "explanation": "💡 Explication : 'Remporter' (une victoire, un prix) est un synonyme direct de gagner.",
    },
]

# Código secreto de la misión especial del Gremio (+100 XP, solo una vez).
SECRET_CODE = "DRAGON"
SECRET_CODE_XP = 100
