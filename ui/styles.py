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

Animación: la imagen real respira, se balancea como si moviera la
cabeza, desprende partículas de su elemento y cada pocos segundos
lanza un soplo de fuego, agua u hojas. Cuando la etapa cambia,
app.py añade la clase "dragon-evolve" para un brillo dorado corto.
No se usan GIF: el movimiento lo hace el CSS y se desactiva si el
aparato pide reducir el movimiento.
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

    /* Títulos sobre el fondo morado: claros y con sombra. Dentro de
       tarjetas claras siguen oscuros por las reglas de .solid-panel. */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #fff7df; text-shadow: 0 2px 8px rgba(10,6,24,.65);
    }
    .solid-panel h1, .solid-panel h2, .solid-panel h3,
    .stForm h1, .stForm h2, .stForm h3,
    div[data-testid="stExpander"] h1, div[data-testid="stExpander"] h2,
    div[data-testid="stExpander"] h3 {
        color: var(--text); text-shadow: none;
    }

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

    /* Escena viva del dragón: respiración, cabeza, partículas y soplo. */
    .dragon-scene {
        position: relative; width: min(275px, 78vw); aspect-ratio: 1 / 1;
        margin: 10px auto 2px; overflow: visible;
    }
    /* Sombra suave en el suelo del hábitat, sin tarjeta ni marco. */
    .dragon-scene::after {
        content: ""; position: absolute; left: 18%; right: 18%; bottom: 3%;
        height: 9%; border-radius: 50%; z-index: 0;
        background: radial-gradient(ellipse at center, rgba(10,6,24,.5), rgba(10,6,24,0) 70%);
    }
    .dragon-stage {
        position: absolute; inset: 0; margin: auto; z-index: 1;
        width: 94%; height: 94%;
        background-color: transparent;
        background-size: contain; background-repeat: no-repeat; background-position: center;
        border: none; border-radius: 0; box-shadow: none;
        filter: drop-shadow(0 10px 14px rgba(10,6,24,.35));
        transform-origin: 38% 36%;
        animation: dragon-life 5.2s infinite ease-in-out;
        will-change: transform, filter;
    }
    .scene-egg .dragon-stage { animation: egg-rock 3.6s infinite ease-in-out; }
    .glow-feu { filter: drop-shadow(0 10px 18px rgba(255,69,0,.55)); }
    .glow-eau { filter: drop-shadow(0 10px 18px rgba(0,150,255,.55)); }
    .glow-plante { filter: drop-shadow(0 10px 18px rgba(50,180,80,.55)); }

    /* Respira, mira a un lado y agacha la cabeza justo antes de soplar. */
    @keyframes dragon-life {
        0%, 100% { transform: translateY(0) rotate(-.7deg) scale(1); }
        18% { transform: translateY(-7px) rotate(.8deg) scale(1.018); }
        36% { transform: translateY(-2px) rotate(-1.4deg) scale(1.006); }
        54% { transform: translateY(-10px) rotate(1.1deg) scale(1.022); }
        68% { transform: translateY(-4px) rotate(-.4deg) scale(1.01); }
        76% { transform: translate(-7px, 5px) rotate(-3deg) scale(1.025); }
        84% { transform: translate(-3px, 1px) rotate(-1.2deg) scale(1.015); }
    }
    @keyframes egg-rock {
        0%, 100% { transform: rotate(-2deg) translateY(0); }
        25% { transform: rotate(2.4deg) translateY(-4px); }
        55% { transform: rotate(-1.4deg) translateY(-1px); }
        78% { transform: rotate(3deg) translateY(-6px) scale(1.012); }
    }

    /* Soplo elemental sincronizado con el gesto de la cabeza. */
    .dragon-breath {
        position: absolute; left: -4%; top: 35%; width: 42%; height: 22%;
        opacity: 0; pointer-events: none; z-index: 3;
        transform-origin: 100% 50%;
        clip-path: polygon(100% 42%, 62% 18%, 18% 0, 0 28%, 12% 55%, 0 82%, 34% 100%, 72% 78%, 100% 62%);
        filter: blur(1px) drop-shadow(0 0 12px rgba(255,190,70,.55));
        animation: dragon-breath 5.2s infinite ease-out;
    }
    .scene-egg .dragon-breath { display: none; }
    .breath-feu { background: radial-gradient(circle at 88% 50%, #fff7ae 0 8%, #ffb02e 28%, #ff5a1f 58%, rgba(190,30,10,0) 78%); }
    .breath-eau {
        background: radial-gradient(circle at 88% 50%, #ffffff 0 7%, #aee9ff 30%, #2aa7e8 60%, rgba(20,100,220,0) 80%);
        filter: blur(.5px) drop-shadow(0 0 12px rgba(80,190,255,.65));
    }
    .breath-plante {
        background: radial-gradient(circle at 88% 50%, #f4ffd2 0 8%, #a8e063 32%, #2f9e44 62%, rgba(20,120,50,0) 80%);
        filter: blur(.5px) drop-shadow(0 0 12px rgba(110,220,110,.6));
    }
    @keyframes dragon-breath {
        0%, 72% { opacity: 0; transform: scaleX(.25) scaleY(.55); }
        78% { opacity: .96; transform: scaleX(1.08) scaleY(1.08); }
        86% { opacity: .72; transform: scaleX(1.22) scaleY(1.22) translateX(-4%); }
        94%, 100% { opacity: 0; transform: scaleX(1.35) scaleY(1.35) translateX(-8%); }
    }
    .dragon-scene:hover .dragon-breath { animation-duration: 2.6s; }
    .dragon-scene:hover .dragon-stage { filter: brightness(1.06) drop-shadow(0 10px 16px rgba(10,6,24,.4)); }

    /* Partículas propias de cada familia. */
    .particle { position: absolute; z-index: 4; pointer-events: none; opacity: 0; }
    .scene-feu .particle {
        width: 9px; height: 9px; border-radius: 50% 50% 50% 0;
        background: radial-gradient(circle, #fff3a6, #ff8a1e 55%, #d63c14);
        box-shadow: 0 0 12px rgba(255,120,30,.85);
        animation: ember-rise 3.4s infinite ease-in;
    }
    .scene-eau .particle {
        width: 13px; height: 13px; border-radius: 50%;
        border: 2px solid rgba(160,225,255,.95);
        background: radial-gradient(circle at 32% 28%, rgba(255,255,255,.95), rgba(120,205,255,.18) 55%);
        box-shadow: inset 0 0 8px rgba(90,190,255,.45);
        animation: bubble-rise 4.2s infinite ease-in-out;
    }
    .scene-plante .particle {
        width: 16px; height: 10px; border-radius: 100% 0 100% 0;
        background: linear-gradient(135deg, #b7e26b, #2f9e44);
        box-shadow: 0 3px 8px rgba(30,120,50,.35);
        animation: leaf-swirl 4.8s infinite ease-in-out;
    }
    .p1 { left: 12%; bottom: 12%; animation-delay: 0s !important; }
    .p2 { left: 24%; bottom: 7%; animation-delay: .7s !important; transform: scale(.75); }
    .p3 { left: 38%; bottom: 10%; animation-delay: 1.3s !important; }
    .p4 { left: 55%; bottom: 6%; animation-delay: .35s !important; transform: scale(1.15); }
    .p5 { left: 68%; bottom: 12%; animation-delay: 1.8s !important; }
    .p6 { left: 82%; bottom: 8%; animation-delay: 1s !important; transform: scale(.8); }
    .p7 { left: 18%; bottom: 28%; animation-delay: 2.2s !important; }
    .p8 { left: 76%; bottom: 30%; animation-delay: 2.6s !important; }
    .p9 { left: 46%; bottom: 4%; animation-delay: 2.9s !important; transform: scale(.7); }
    .p10 { left: 90%; bottom: 22%; animation-delay: .15s !important; }
    @keyframes ember-rise {
        0% { opacity: 0; transform: translateY(0) rotate(45deg) scale(.7); }
        18% { opacity: 1; }
        100% { opacity: 0; transform: translate(-18px, -190px) rotate(190deg) scale(1.15); }
    }
    @keyframes bubble-rise {
        0% { opacity: 0; transform: translateY(0) scale(.65); }
        20% { opacity: .95; }
        55% { transform: translate(12px, -105px) scale(1); }
        100% { opacity: 0; transform: translate(-10px, -205px) scale(1.18); }
    }
    @keyframes leaf-swirl {
        0% { opacity: 0; transform: translateY(-150px) rotate(0deg); }
        18% { opacity: 1; }
        55% { transform: translate(24px, -62px) rotate(190deg); }
        100% { opacity: 0; transform: translate(-16px, 24px) rotate(360deg); }
    }

    /* Brillo dorado al cambiar de etapa. */
    .dragon-evolve { animation: evolve-glow 1.6s ease-out, dragon-life 5.2s 1.6s infinite ease-in-out; }
    @keyframes evolve-glow {
        0% { filter: brightness(1); transform: scale(.96); }
        45% { filter: brightness(1.45) drop-shadow(0 0 34px rgba(255,210,80,.95)); transform: scale(1.06) rotate(1deg); }
        100% { filter: brightness(1); transform: scale(1); }
    }
    @media (prefers-reduced-motion: reduce) {
        .dragon-stage, .dragon-evolve, .dragon-breath, .particle { animation: none !important; }
        .dragon-breath { display: none; }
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

    #MainMenu {visibility: hidden;} footer {visibility: hidden;}
    /* No ocultar el header entero: dentro va el botón que abre la barra
       lateral, donde están el idioma y el espacio del profesor. */
    header[data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stToolbar"] { visibility: hidden; }
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    [data-testid="stExpandSidebarButton"],
    button[kind="header"],
    header[data-testid="stHeader"] button {
        visibility: visible !important; opacity: 1 !important;
        color: #fff !important; background: rgba(23,19,33,.65) !important;
        border: 2px solid rgba(212,175,55,.8) !important; border-radius: 10px;
        z-index: 1000001 !important;
    }

    /* Tamagotchi: accesorios de la boutique sobre el dragón. */
    .dragon-accessory {
        position: absolute; z-index: 4; pointer-events: none;
        font-size: clamp(2rem, 12vw, 3.2rem); line-height: 1;
        filter: drop-shadow(0 4px 6px rgba(10,6,24,.45));
        animation: dragon-life 5.2s infinite ease-in-out;
    }
    .dragon-path { position:absolute; z-index:4; pointer-events:none;
        filter: drop-shadow(0 4px 8px rgba(10,6,24,.45)); }
    /* Posición por etapa: el ala va en la espalda, no sobre la cara. */
    .path-ailes { top:34%; left:66%; transform:translateX(-50%) rotate(12deg);
        font-size:3.4rem; opacity:.95; }
    .scene-young .path-ailes, .scene-adult .path-ailes,
    .scene-legendary .path-ailes { top:26%; left:70%; font-size:4rem; }
    .path-cristal { top:6%; left:50%; transform:translateX(-50%);
        font-size:2.2rem; }
    .scene-young .path-cristal, .scene-adult .path-cristal,
    .scene-legendary .path-cristal { top:2%; }

    .acc-tete { top: 2%; left: 50%; transform: translateX(-50%); }
    .acc-yeux { top: 24%; left: 50%; transform: translateX(-50%); }
    .acc-cou { top: 52%; left: 50%; transform: translateX(-50%); }
    /* Accesorios centrados sobre la cabeza del bebé, no de la escena. */
    .scene-baby .acc-tete { top:10%; left:47%; }
    .scene-baby .acc-yeux { top:34%; left:47%; }
    .scene-baby .acc-cou { top:58%; left:47%; }

    .scene-egg .dragon-accessory { animation: egg-rock 3.6s infinite ease-in-out; }

    /* Áreas fortalecidas, racha, medallas y objetivo de clase. */
    .area-row { margin: 8px 0; }
    .area-label { display: flex; justify-content: space-between; font-weight: 800; color: var(--text); }
    .area-bar { height: 14px; border-radius: 999px; background: #e8dcc0; border: 2px solid rgba(23,19,33,.35); overflow: hidden; }
    .area-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #2e9e6b, #7ed957); }
    .tamagotchi-badges { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin: 10px 0; }
    .tamagotchi-badges span {
        background: #fff3d6; border: 2px solid var(--card-border); color: var(--text);
        border-radius: 999px; padding: 6px 12px; font-weight: 800;
    }
    .boutique-item { text-align: center; padding: 14px 8px; }
    .boutique-item .emoji { font-size: 2.6rem; line-height: 1.1; }
    .boutique-item .name { font-weight: 800; color: var(--text); }
    .boutique-item .price { font-weight: 700; color: #6b4e00; }

    /* Accesibilidad: foco visible y botones cómodos en móvil. */
    .stButton > button, .stFormSubmitButton > button { min-height: 52px; }
    .stButton > button:focus-visible, .stFormSubmitButton > button:focus-visible,
    div[role="radiogroup"] label:focus-within {
        outline: 3px solid #1b4fd8 !important; outline-offset: 2px;
    }
    .next-stage { color: var(--text) !important; font-weight: 800; }

    /* --- Escena viva: hábitat por familia y momento del día --- */
    .dragon-scene {
        width: min(340px, 92vw); border-radius: 26px; overflow: hidden;
        border: 3px solid rgba(255,225,150,.85);
        box-shadow: 0 18px 38px rgba(8,5,35,.45);
    }
    .dragon-scene .sky { position: absolute; inset: 0; z-index: 0; }
    .dragon-scene .ground {
        position: absolute; left: -10%; right: -10%; bottom: -14%; height: 34%;
        border-radius: 50% 50% 0 0; z-index: 0;
    }
    .dragon-scene .sunmoon {
        position: absolute; top: 7%; right: 9%; width: 44px; height: 44px;
        border-radius: 50%; z-index: 0;
    }
    .habitat-feu .sky { background: linear-gradient(180deg,#3b1d5e,#8a2f4b 55%,#e06a3b); }
    .habitat-feu .ground { background: radial-gradient(ellipse at 50% 0,#5a2a1a,#2a1410 75%); }
    .habitat-eau .sky { background: linear-gradient(180deg,#123a6e,#1f6f9e 55%,#7fd4e8); }
    .habitat-eau .ground { background: radial-gradient(ellipse at 50% 0,#1d7f8c,#0d3f57 78%); }
    .habitat-plante .sky { background: linear-gradient(180deg,#1e4d3a,#3f8f5a 55%,#b7e26b); }
    .habitat-plante .ground { background: radial-gradient(ellipse at 50% 0,#2f7a3d,#173d24 78%); }
    .tod-matin .sunmoon { background: radial-gradient(circle,#fff7cf,#ffd97a); box-shadow:0 0 26px 8px rgba(255,217,122,.65); }
    .tod-jour .sunmoon { background: radial-gradient(circle,#ffffff,#ffe98a); box-shadow:0 0 30px 10px rgba(255,233,138,.75); }
    .tod-crepuscule .sunmoon { background: radial-gradient(circle,#ffe3b3,#ff9a5c); box-shadow:0 0 26px 8px rgba(255,154,92,.65); top:16%; }
    .tod-nuit .sky { filter: brightness(.62) saturate(.85); }
    .tod-nuit .sunmoon { background: radial-gradient(circle at 38% 34%,#ffffff,#cfd8ff 70%); box-shadow:0 0 22px 6px rgba(207,216,255,.55); }
    .dragon-scene .stars {
        position:absolute; inset:0; z-index:0; opacity:0;
        background:
          radial-gradient(circle at 14% 16%,#fff 0 1.6px,transparent 2.6px),
          radial-gradient(circle at 34% 9%,#fff 0 1.2px,transparent 2px),
          radial-gradient(circle at 58% 20%,#fff 0 1.5px,transparent 2.4px),
          radial-gradient(circle at 80% 12%,#fff 0 1.2px,transparent 2px),
          radial-gradient(circle at 68% 32%,#fff 0 1px,transparent 1.8px);
    }
    .tod-nuit .stars, .tod-crepuscule .stars { opacity:.95; }
    .dragon-stage { width: 76%; height: 76%; bottom: 4%; top: auto; }
    .need-faim { background: linear-gradient(90deg,#e4572e,#f2a541); }
    .need-energie { background: linear-gradient(90deg,#2e86e4,#41c7f2); }
    .need-humeur { background: linear-gradient(90deg,#d6336c,#f2c541); }

    .speech-bubble {
        position: relative; max-width: 430px; margin: 12px auto 2px;
        background: #fff; color: var(--text); font-weight: 700;
        border: 2px solid var(--card-border); border-radius: 18px;
        padding: 10px 16px; text-align: center;
        box-shadow: 0 8px 20px rgba(8,5,35,.25);
    }
    .speech-bubble::after {
        content:""; position:absolute; left:50%; bottom:-12px; margin-left:-9px;
        border: 9px solid transparent; border-top-color:#fff; border-bottom:0;
    }
    .evolution-ceremony {
        text-align:center; font-family:'Bangers',cursive; letter-spacing:2px;
        font-size: clamp(1.7rem,6vw,2.5rem); color:#7f1d1d;
        animation: ceremony-pop 1.6s ease-out;
    }
    @keyframes ceremony-pop {
        0% { transform: scale(.6); opacity:0; }
        55% { transform: scale(1.12); opacity:1; }
        100% { transform: scale(1); opacity:1; }
    }
    /* Mapa del viaje por unidades */
    .journey { display:flex; align-items:flex-start; justify-content:center; gap:0; margin:14px 0 4px; flex-wrap:wrap; }
    .journey-node { text-align:center; width:118px; position:relative; padding:0 4px; }
    .journey-node .dot {
        width:58px; height:58px; margin:0 auto; border-radius:50%;
        display:flex; align-items:center; justify-content:center;
        font-size:1.55rem; border:3px solid #171321; background:#e8dcc0;
    }
    .journey-node.done .dot { background:linear-gradient(180deg,#ffe27a,#d4af37); }
    .journey-node.current .dot { background:#fff; box-shadow:0 0 0 5px rgba(212,175,55,.55); animation: ceremony-pop 1.2s ease-out; }
    .journey-node.locked { opacity:.55; }
    .journey-node .label { font-weight:800; font-size:.8rem; color:var(--text); margin-top:5px; line-height:1.2; }
    .journey-node .progress { font-weight:700; font-size:.78rem; color:#6b4e00; }
    .journey-link { flex:0 0 26px; height:5px; margin-top:27px; border-radius:99px; background:repeating-linear-gradient(90deg,#c99a2c 0 6px,transparent 6px 12px); }
    /* Huevos de familia en entrada y adopción */
    .egg-row { display:flex; justify-content:center; gap:14px; margin:6px 0 2px; }
    .egg-row .egg {
        width:86px; height:86px; background-size:contain; background-repeat:no-repeat;
        background-position:center; animation: egg-rock 3.6s infinite ease-in-out;
        filter: drop-shadow(0 8px 10px rgba(8,5,35,.45));
    }
    .egg-row .egg:nth-child(2) { animation-delay:.7s; }
    .egg-row .egg:nth-child(3) { animation-delay:1.3s; }
    .family-card { text-align:center; padding:12px 6px; }
    .family-card .egg { width:104px; height:104px; margin:0 auto; background-size:contain; background-repeat:no-repeat; background-position:center; }
    .family-card .name { font-weight:900; color:var(--text); margin-top:4px; }
    .family-card .desc { font-weight:600; color:var(--muted); font-size:.86rem; }
    /* Letra grande opcional y movimiento reducido en lo nuevo */
    .font-large, .font-large p, .font-large label, .font-large .stMarkdown p { font-size:1.16rem !important; }
    @media (prefers-reduced-motion: reduce) {
        .egg-row .egg, .evolution-ceremony, .journey-node.current .dot { animation:none !important; }
    }
</style>
"""

def apply_styles(dragon_images=None):
    """Aplica el CSS general.

    Las imágenes ya no se incrustan todas aquí: cada escena lleva solo
    la suya como fondo en línea (ver core/game.py), así la página pesa
    mucho menos en cada recarga. El parámetro se conserva por
    compatibilidad con llamadas antiguas.
    """
    st.markdown(MAIN_CSS, unsafe_allow_html=True)
