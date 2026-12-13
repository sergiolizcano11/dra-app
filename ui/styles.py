"""Apariencia de la app: hábitat al atardecer y tarjetas tipo guarida.

Todo el diseño vive aquí: fondo, colores, botones, tarjetas, barra de
XP y animación del dragón. Para cambiar el aspecto se edita este
archivo; la lógica del juego y los textos no se tocan.

La revisión visual de diciembre de 2026 responde a dos observaciones
de Sergio al probar Streamlit: el fondo era demasiado plano para
adolescentes y algunos textos apenas se leían sin pulsar. Por eso el
fondo ahora es un hábitat al atardecer (degradado azul-violeta,
estrellas y siluetas de montañas hechas con CSS) y las tarjetas son
claras, con borde dorado y texto oscuro fuerte también sin pulsar,
al pasar por encima y al seleccionar.

Animación: la imagen real del dragón flota suavemente y, cuando la
etapa cambia, app.py añade la clase "dragon-evolve" para un brillo
dorado corto. No se usan GIF: el movimiento lo hace el CSS.
"""

import streamlit as st

MAIN_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bangers&family=Poppins:wght@400;600;700;900&display=swap');

    :root {
        --primary: #7f1d1d;
        --accent: #d4af37;
        --text: #171321;
        --muted: #453b57;
        --card-bg: #fffaf0;
        --card-border: #c99a2c;
    }

    /* Hábitat al atardecer: cielo, estrellas y montañas sin imagen externa. */
    .stApp {
        color: var(--text);
        font-family: 'Poppins', sans-serif;
        background:
            radial-gradient(circle at 12% 12%, rgba(255,255,255,.95) 0 1.5px, transparent 2.5px),
            radial-gradient(circle at 28% 7%, rgba(255,255,255,.8) 0 1px, transparent 2px),
            radial-gradient(circle at 72% 10%, rgba(255,255,255,.9) 0 1.5px, transparent 2.5px),
            radial-gradient(circle at 88% 18%, rgba(255,255,255,.75) 0 1px, transparent 2px),
            radial-gradient(circle at 55% 5%, rgba(255,255,255,.7) 0 1px, transparent 2px),
            linear-gradient(165deg, #17153f 0%, #34256e 38%, #7c3f7d 68%, #d97757 100%);
        background-attachment: fixed;
    }
    .stApp::before, .stApp::after {
        content: ""; position: fixed; left: 0; right: 0; bottom: 0;
        pointer-events: none; z-index: 0;
    }
    .stApp::before {
        height: 34vh; opacity: .38;
        background: linear-gradient(160deg, transparent 0 42%, #211a4d 43% 58%, transparent 59%),
                    linear-gradient(20deg, transparent 0 48%, #2b2160 49% 66%, transparent 67%);
    }
    .stApp::after {
        height: 22vh; opacity: .5;
        background: linear-gradient(170deg, transparent 0 45%, #120f33 46% 100%),
                    linear-gradient(12deg, transparent 0 52%, #19133f 53% 100%);
    }
    [data-testid="stAppViewContainer"] > .main { position: relative; z-index: 1; }
    .block-container { max-width: 860px; padding-top: 1.4rem; padding-bottom: 3rem; }

    /* Tarjetas tipo guarida: claras y legibles sobre el fondo oscuro. */
    .stForm, div[data-testid="stExpander"], .solid-panel {
        background: linear-gradient(180deg, #fffdf7, var(--card-bg));
        border: 2px solid var(--card-border);
        border-top: 8px solid var(--accent);
        border-radius: 20px;
        padding: 22px;
        box-shadow: 0 14px 34px rgba(8, 5, 35, .38);
        margin-bottom: 24px;
        color: var(--text);
    }
    div[data-testid="stExpander"] details { color: var(--text); }
    div[data-testid="stExpander"] summary {
        color: var(--text) !important; font-weight: 700; font-size: 1.05rem;
    }
    div[data-testid="stExpander"] summary:hover { color: var(--primary) !important; }

    .hero-header {
        background: linear-gradient(135deg, rgba(127,29,29,.96), rgba(124,63,125,.94) 58%, rgba(217,119,87,.96));
        padding: 30px 20px 26px;
        border-radius: 24px;
        color: white;
        text-align: center;
        margin-bottom: 26px;
        border: 2px solid rgba(255, 225, 150, .9);
        box-shadow: 0 16px 36px rgba(8, 5, 35, .42);
    }
    .hero-header h1 {
        font-family: 'Bangers', cursive;
        font-size: clamp(2.4rem, 8vw, 3.6rem);
        letter-spacing: 2px;
        text-shadow: 3px 3px 0 rgba(23,19,33,.85);
        color: #fff !important;
        margin-bottom: 5px;
    }
    .hero-header p { color: #fff !important; font-weight: 700; }

    /* Texto oscuro fuerte en tarjetas y controles, también sin pulsar. */
    .stForm h1, .stForm h2, .stForm h3, .stForm p, .stForm label,
    .solid-panel h1, .solid-panel h2, .solid-panel h3, .solid-panel p,
    div[data-testid="stExpander"] h1, div[data-testid="stExpander"] h2,
    div[data-testid="stExpander"] h3, div[data-testid="stExpander"] p,
    div[data-testid="stExpander"] label, .stMarkdown, .stMarkdown p {
        color: var(--text) !important;
    }
    /* Encabezados sueltos sobre el cielo oscuro. */
    .main > div > div > div > h3, .main [data-testid="stHeading"] h3 {
        color: #fff7df !important; text-shadow: 0 2px 8px rgba(0,0,0,.55);
    }

    /* Campos y opciones: fondo claro y texto oscuro en todos los estados. */
    .stTextInput input, .stTextArea textarea,
    div[data-baseweb="select"] > div, div[data-baseweb="input"] {
        background: #fff !important; color: var(--text) !important;
        border: 2px solid #8a7a5c !important; border-radius: 12px !important;
        font-weight: 600;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: #6b5f7a !important; opacity: 1;
    }
    div[role="radiogroup"] label, div[role="radiogroup"] label p,
    .stRadio label, .stRadio label p {
        color: var(--text) !important; font-weight: 600;
    }
    div[role="radiogroup"] label {
        background: #fff; border: 2px solid #d8c9a3; border-radius: 12px;
        padding: .45rem .7rem; margin: .2rem .25rem .2rem 0;
    }
    div[role="radiogroup"] label:hover { border-color: var(--accent); background: #fff7df; }
    div[role="radiogroup"] label:has(input:checked) {
        border-color: var(--primary); background: #ffe9c9;
        box-shadow: 0 0 0 2px rgba(212,175,55,.45);
    }

    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(180deg, #ffe27a, var(--accent));
        color: #171321 !important;
        border: 2px solid #171321;
        border-bottom: 5px solid #171321;
        border-radius: 14px;
        padding: 12px;
        font-family: 'Bangers', cursive;
        font-size: 1.25rem;
        letter-spacing: 1px;
        text-transform: uppercase;
        width: 100%;
        transition: transform .12s ease, filter .12s ease;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover {
        filter: brightness(1.08); transform: translateY(-2px); color: #171321 !important;
    }
    .stButton > button:focus-visible, .stFormSubmitButton > button:focus-visible {
        outline: 3px solid #fff; outline-offset: 2px;
    }

    /* Barra lateral: violeta oscuro, texto claro y campos legibles. */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #211a4d, #3b2568);
        border-right: 2px solid rgba(212,175,55,.65);
    }
    section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] summary {
        color: #fff7df !important;
    }
    section[data-testid="stSidebar"] .stForm,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] {
        background: rgba(255,250,240,.97); border-top-width: 2px;
    }
    section[data-testid="stSidebar"] div[data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] p,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] label {
        color: var(--text) !important;
    }

    /* Dragón en su hábitat, con tamaño adaptable al móvil. */
    .dragon-stage {
        width: min(300px, 82vw); aspect-ratio: 1 / 1;
        margin: 18px auto 8px;
        background-color: #fffdf7;
        background-size: contain; background-repeat: no-repeat; background-position: center;
        border: 3px solid var(--accent); border-radius: 28px;
        box-shadow: 0 18px 38px rgba(23,19,33,.28), inset 0 0 0 6px rgba(255,244,214,.8);
        animation: float 4s infinite ease-in-out;
    }
    .glow-feu { box-shadow: 0 18px 42px rgba(255,69,0,.42), inset 0 0 0 6px rgba(255,225,190,.9); }
    .glow-eau { box-shadow: 0 18px 42px rgba(0,150,255,.40), inset 0 0 0 6px rgba(205,240,255,.9); }
    .glow-plante { box-shadow: 0 18px 42px rgba(50,180,80,.40), inset 0 0 0 6px rgba(220,255,215,.9); }

    @keyframes float {
        0%, 100% { transform: translateY(0) rotate(-.6deg); }
        50% { transform: translateY(-12px) rotate(.6deg); }
    }
    /* Brillo dorado y partículas visuales al cambiar de etapa. */
    .dragon-evolve { animation: evolve-glow 1.6s ease-out, float 4s 1.6s infinite ease-in-out; }
    @keyframes evolve-glow {
        0% { filter: brightness(1); transform: scale(.96); }
        45% { filter: brightness(1.45) drop-shadow(0 0 34px rgba(255,210,80,.95)); transform: scale(1.05) rotate(1deg); }
        100% { filter: brightness(1); transform: scale(1); }
    }
    @media (prefers-reduced-motion: reduce) {
        .dragon-stage, .dragon-evolve { animation: none; }
    }

    .next-stage {
        text-align: center; color: var(--muted) !important;
        font-weight: 700; margin-top: .65rem;
    }
    .xp-container {
        background: #fff; border-radius: 999px; height: 30px; position: relative;
        border: 2px solid #171321; margin-top: 15px; overflow: hidden;
        box-shadow: inset 0 2px 5px rgba(0,0,0,.16);
    }
    .xp-fill {
        background: linear-gradient(90deg, #f6c945, #e06a3b, #7f1d1d);
        height: 100%; width: 0%; transition: width .8s ease; border-radius: 999px;
    }
    .xp-text {
        position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
        font-weight: 900; font-size: .88rem; color: #171321;
        text-shadow: 0 1px 0 rgba(255,255,255,.85); white-space: nowrap;
    }

    #game-question {
        font-size: 1.35rem !important; line-height: 1.45;
        color: var(--text) !important; background: #fff3d6;
        padding: 16px; border-radius: 14px; border: 2px solid var(--card-border);
        margin-bottom: 15px; font-weight: 700;
    }
    div[data-testid="stAlert"] { border-radius: 14px; border: 2px solid rgba(23,19,33,.25); }
    div[data-testid="stAlert"] p { color: var(--text) !important; font-weight: 600; }

    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
</style>
"""

_IMAGE_CLASSES = [
    "egg-feu", "egg-eau", "egg-plante",
    "baby-feu", "baby-eau", "baby-plante",
    "young-feu", "young-eau", "young-plante",
    "adult-feu", "adult-eau", "adult-plante",
    "legendary-feu", "legendary-eau", "legendary-plante",
]
_IMAGE_KEYS = [
    "egg_feu", "egg_eau", "egg_plante",
    "baby_feu", "baby_eau", "baby_plante",
    "young_feu", "young_eau", "young_plante",
    "adult_feu", "adult_eau", "adult_plante",
    "legendary_feu", "legendary_eau", "legendary_plante",
]


def apply_styles(dragon_images):
    """Aplica el CSS general y conecta cada imagen con su clase CSS."""
    st.markdown(MAIN_CSS, unsafe_allow_html=True)
    rules = "\n".join(
        f".{css_class} {{ background-image: url('{dragon_images[key]}'); }}"
        for css_class, key in zip(_IMAGE_CLASSES, _IMAGE_KEYS)
    )
    st.markdown(f"<style>{rules}</style>", unsafe_allow_html=True)
