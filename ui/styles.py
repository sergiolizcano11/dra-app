"""Apariencia de la app: estilo "cómic / fantasía" (CSS).

Todo el diseño vive aquí: colores, botones, tarjetas, la barra de XP
y la animación del dragón. Para cambiar el aspecto, se edita este
archivo; la lógica del juego y los textos no se tocan.

Animación del dragón: las imágenes reales (PNG) del huevo y el bebé
flotan suavemente (suben y bajan con un leve balanceo) y al evolucionar
brillan un momento con la clase "dragon-evolve". No se usan GIF: el
movimiento lo hace el CSS sobre la imagen, que pesa mucho menos.

NOTA: este archivo sustituye al ui/styles.py anterior, que pertenecía
a otra versión de la app (Firebase y st.session_state.user) y que
app.py nunca usaba. Ese contenido antiguo no se ha perdido: sigue
visible en la rama main.
"""

import streamlit as st

MAIN_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bangers&family=Poppins:wght@400;700;900&display=swap');

    :root {
        --primary: #8B0000;
        --accent: #D4AF37;
        --text: #1A1A1A;
        --card-bg: #FFFFFF;
    }

    .stApp {
        background-color: #F0F4F8;
        background-image: radial-gradient(#d0d9e5 1.5px, transparent 1.5px);
        background-size: 24px 24px;
        font-family: 'Poppins', sans-serif;
    }

    .stApp::before {
        content: ""; position: absolute; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(255, 255, 255, 0.6);
        z-index: -1;
    }

    .css-1r6slb0, .stDataFrame, .stForm, div[data-testid="stExpander"], .solid-panel {
        background: var(--card-bg);
        border-radius: 16px;
        padding: 22px;
        border: 2px solid #1A1A1A;
        box-shadow: 4px 4px 0px rgba(0,0,0,0.8);
        margin-bottom: 25px;
        color: var(--text);
    }

    .hero-header {
        background: linear-gradient(135deg, #8B0000, #D4AF37);
        padding: 30px 20px;
        border-radius: 0 0 25px 25px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        border-bottom: 4px solid #1A1A1A;
        box-shadow: 0 8px 0 rgba(0,0,0,0.15);
    }
    .hero-header h1 {
        font-family: 'Bangers', cursive;
        font-size: 3rem;
        letter-spacing: 2px;
        text-shadow: 3px 3px 0px #1A1A1A;
        color: white !important;
        margin-bottom: 5px;
    }

    h1, h2, h3, h4, p, label, .stMarkdown {
        color: var(--text) !important;
    }

    .stButton > button {
        background: var(--accent);
        color: #1A1A1A;
        border-radius: 12px;
        border: 2px solid #1A1A1A;
        border-bottom: 5px solid #1A1A1A;
        padding: 12px;
        font-family: 'Bangers', cursive;
        font-size: 1.3rem;
        letter-spacing: 1px;
        text-transform: uppercase;
        width: 100%;
        transition: all 0.1s;
    }

    .stButton > button:hover {
        background: #ffe65c;
        transform: translateY(-2px);
    }

    .dragon-egg, .dragon-baby {
        width: 180px;
        height: 180px;
        margin: 20px auto;
        background-size: contain;
        background-repeat: no-repeat;
        background-position: center;
        animation: float 4s infinite ease-in-out;
    }

    .dragon-emoji {
        font-size: 7rem;
        text-align: center;
        margin: 20px auto;
        animation: float 4s infinite ease-in-out;
    }

    .glow-feu { filter: drop-shadow(0px 10px 15px rgba(255, 69, 0, 0.5)); }
    .glow-eau { filter: drop-shadow(0px 10px 15px rgba(0, 191, 255, 0.5)); }
    .glow-plante { filter: drop-shadow(0px 10px 15px rgba(50, 205, 50, 0.5)); }

    @keyframes float {
        0%, 100% { transform: translateY(0) rotate(-1deg); }
        50% { transform: translateY(-14px) rotate(1deg); }
    }

    /* Brillo corto al evolucionar: se usa añadiendo la clase dragon-evolve. */
    .dragon-evolve { animation: evolve-glow 1.2s ease-out; }
    @keyframes evolve-glow {
        0% { filter: brightness(1) drop-shadow(0 0 0 rgba(212, 175, 55, 0)); }
        50% { filter: brightness(1.35) drop-shadow(0 0 25px rgba(212, 175, 55, 0.9)); }
        100% { filter: brightness(1) drop-shadow(0 0 0 rgba(212, 175, 55, 0)); }
    }

    .xp-container { background: #FFFFFF; border-radius: 12px; height: 28px; position: relative; border: 2px solid #1A1A1A; margin-top: 15px; overflow: hidden; box-shadow: inset 0 2px 4px rgba(0,0,0,0.1); }
    .xp-fill { background: linear-gradient(90deg, #D4AF37, #8B0000); height: 100%; width: 0%; transition: width 0.8s; border-radius: 8px;}
    .xp-text { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); font-family: 'Poppins', sans-serif; font-weight: 900; font-size: 0.85rem; color: #1A1A1A;}

    #game-question {
        font-size: 1.4rem !important;
        color: #1A1A1A !important;
        background: #fdf5e6;
        padding: 15px;
        border-radius: 10px;
        border: 2px solid #1A1A1A;
        margin-bottom: 15px;
        font-weight: bold;
    }

    #MainMenu {visibility: hidden;} footer {visibility: hidden;} header {visibility: hidden;}
</style>
"""


def apply_styles(dragon_images):
    """Aplica el CSS general y conecta cada imagen con su clase CSS.

    dragon_images es el diccionario que devuelve ui.images.load_dragon_images().
    """
    st.markdown(MAIN_CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
<style>
    .egg-feu {{ background-image: url('{dragon_images["egg_feu"]}'); }}
    .egg-eau {{ background-image: url('{dragon_images["egg_eau"]}'); }}
    .egg-plante {{ background-image: url('{dragon_images["egg_plante"]}'); }}
    .baby-feu {{ background-image: url('{dragon_images["baby_feu"]}'); }}
    .baby-eau {{ background-image: url('{dragon_images["baby_eau"]}'); }}
    .baby-plante {{ background-image: url('{dragon_images["baby_plante"]}'); }}
</style>
""",
        unsafe_allow_html=True,
    )
