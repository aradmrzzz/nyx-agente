"""
app.py
Interfaz de chat en Streamlit para el agente Nyx.
Ejecutar: streamlit run src/app.py
"""

import os
import time
import streamlit as st
from agente import generar_respuesta

st.set_page_config(
    page_title="Nyx | Asistente Virtual",
    page_icon="🌙",
    layout="centered"
)

# --- Estilos propios de la marca Nyx ---
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    .stApp {
        background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 50%, #16213e 100%);
        font-family: 'Inter', sans-serif;
    }

    /* ===== Sidebar: cielo nocturno ===== */
    section[data-testid="stSidebar"] {
        background:
            radial-gradient(1.5px 1.5px at 20px 30px, rgba(233,228,255,0.5), transparent),
            radial-gradient(1.5px 1.5px at 90px 90px, rgba(233,228,255,0.35), transparent),
            radial-gradient(1px 1px at 150px 40px, rgba(233,228,255,0.4), transparent),
            radial-gradient(1px 1px at 55px 140px, rgba(233,228,255,0.3), transparent),
            radial-gradient(1.5px 1.5px at 190px 170px, rgba(233,228,255,0.45), transparent),
            radial-gradient(1px 1px at 120px 220px, rgba(233,228,255,0.3), transparent),
            #0c0a1e;
        background-repeat: repeat;
        background-size: 220px 260px;
        border-right: 1px solid #241f42;
    }
    section[data-testid="stSidebar"] > div {
        padding-top: 1.5rem;
    }

    /* Logo: halo suave, sin borde duro */
    section[data-testid="stSidebar"] [data-testid="stImage"] {
        display: flex;
        justify-content: center;
    }
    section[data-testid="stSidebar"] img {
        display: block;
        margin: 0 auto 4px auto;
        border-radius: 50%;
        box-shadow: 0 0 0 1px rgba(201,182,255,0.25), 0 0 32px rgba(201,182,255,0.25);
    }

    /* Wordmark NYX: serif elegante, espaciado tipo celestial */
    .nyx-wordmark {
        text-align: center;
        font-family: 'Cormorant Garamond', serif;
        font-size: 2.1rem;
        font-weight: 600;
        letter-spacing: 0.35em;
        color: #ece7ff;
        margin: 6px 0 2px 0;
        padding-left: 0.35em; /* compensa el letter-spacing para centrar bien */
    }
    .nyx-subtitulo {
        text-align: center;
        color: #857fb0;
        font-size: 0.78rem;
        letter-spacing: 0.03em;
        margin-bottom: 22px;
    }

    /* Divisor decorativo con estrella, en vez de <hr> */
    .nyx-divisor {
        display: flex;
        align-items: center;
        text-align: center;
        color: #4a4372;
        font-size: 0.7rem;
        margin: 20px 0 14px 0;
    }
    .nyx-divisor::before, .nyx-divisor::after {
        content: "";
        flex: 1;
        border-bottom: 1px solid #292350;
    }
    .nyx-divisor span { padding: 0 10px; color: #6d63a8; }

    /* Lista de capacidades: filas limpias, sin caja */
    .nyx-lista-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 7px 4px;
        font-size: 0.88rem;
        color: #d6d1f0;
        border-left: 2px solid transparent;
    }
    .nyx-lista-item .icono {
        font-size: 0.95rem;
        opacity: 0.9;
    }

    .nyx-eyebrow {
        text-align: center;
        color: #9a8fd6;
        font-size: 0.7rem;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    /* Botón reiniciar: estilo 'ghost' en vez de gris sólido */
    section[data-testid="stSidebar"] button {
        background-color: transparent !important;
        border: 1px solid #322b52 !important;
        color: #c9b6ff !important;
        border-radius: 8px !important;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] button:hover {
        border-color: #a78bfa !important;
        color: #ece7ff !important;
        background-color: rgba(167,139,250,0.08) !important;
    }

    .nyx-disclaimer {
        text-align: center;
        color: #5c5480;
        font-size: 0.7rem;
        margin-top: 18px;
        line-height: 1.4;
    }

    /* ===== Contenido principal ===== */
    h1 {
        background: linear-gradient(90deg, #a78bfa, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        text-align: center;
        font-size: 3rem !important;
    }
    [data-testid="stChatMessage"] {
        border-radius: 14px;
        padding: 4px 8px;
    }
    .stChatInput textarea {
        border-radius: 12px !important;
    }
    .fuente-caption {
        color: #9b8fb5;
        font-size: 0.75rem;
        margin-top: -8px;
    }
</style>
""", unsafe_allow_html=True)

# Nombres de archivo -> etiquetas más lindas para mostrar como fuente
NOMBRES_FUENTES = {
    "catalogo_productos.csv": "Catálogo de productos",
    "politica_envios.txt": "Política de envíos",
    "politica_envios.pdf": "Política de envíos",
    "politica_devoluciones.txt": "Política de devoluciones",
    "politica_devoluciones.pdf": "Política de devoluciones",
    "preguntas_frecuentes.txt": "Preguntas frecuentes",
    "preguntas_frecuentes.pdf": "Preguntas frecuentes",
}

PREGUNTAS_SUGERIDAS = [
    "¿Cuáles son sus políticas de envío?",
    "¿Cómo hago una devolución?",
    "¿Qué productos tienen disponibles?",
    "¿Qué métodos de pago aceptan?",
]

# --- Inicializar estado de sesión ---
if "historial" not in st.session_state:
    st.session_state.historial = []
if "pregunta_pendiente" not in st.session_state:
    st.session_state.pregunta_pendiente = None


def escribir_con_efecto(texto):
    """Muestra el texto simulando que se está escribiendo en tiempo real."""
    placeholder = st.empty()
    texto_parcial = ""
    for palabra in texto.split(" "):
        texto_parcial += palabra + " "
        placeholder.markdown(texto_parcial + "▌")
        time.sleep(0.03)
    placeholder.markdown(texto_parcial)


# --- Sidebar ---
with st.sidebar:
    ruta_logo = os.path.join(os.path.dirname(__file__), "..", "assets", "logo.jpg")
    if os.path.exists(ruta_logo):
        col_izq, col_centro, col_der = st.columns([1, 2, 1])
        with col_centro:
            st.image(ruta_logo, width=150)

    st.markdown('<p class="nyx-wordmark">NYX</p>', unsafe_allow_html=True)
    st.markdown('<p class="nyx-subtitulo">Tienda online de artículos variados</p>', unsafe_allow_html=True)

    st.markdown('<div class="nyx-divisor"><span>✦</span></div>', unsafe_allow_html=True)

    st.markdown('<p class="nyx-eyebrow">Puedo ayudarte con</p>', unsafe_allow_html=True)
    capacidades = [
        ("🛒", "Catálogo de productos"),
        ("🚚", "Envíos y tiempos de entrega"),
        ("🔄", "Devoluciones y garantías"),
        ("❓", "Preguntas frecuentes"),
    ]
    for icono, texto in capacidades:
        st.markdown(
            f'<div class="nyx-lista-item"><span class="icono">{icono}</span><span>{texto}</span></div>',
            unsafe_allow_html=True
        )

    st.markdown('<div class="nyx-divisor"><span>✦</span></div>', unsafe_allow_html=True)

    if st.button("Reiniciar conversación", use_container_width=True):
        st.session_state.historial = []
        st.rerun()

    st.markdown(
        '<p class="nyx-disclaimer">Nyx es un agente de IA y puede cometer errores.</p>',
        unsafe_allow_html=True
    )

# --- Encabezado ---
st.title("Nyx")
st.markdown(
    '<p style="text-align:center; color:#9b8fb5; margin-top:-10px;">✨ Asistente Virtual de Atención al Cliente</p>',
    unsafe_allow_html=True
)
st.divider()

# --- Mensaje de bienvenida + preguntas sugeridas (solo si no hay conversación) ---
if not st.session_state.historial:
    with st.chat_message("assistant", avatar="🌙"):
        st.write("¡Hola! Soy Nyx, tu asistente virtual. Preguntame sobre nuestros productos, envíos, devoluciones o cualquier duda que tengas 🛍️")

    st.write("**Preguntas frecuentes para empezar:**")
    columnas = st.columns(2)
    for i, sugerida in enumerate(PREGUNTAS_SUGERIDAS):
        with columnas[i % 2]:
            if st.button(sugerida, use_container_width=True, key=f"sugerida_{i}"):
                st.session_state.pregunta_pendiente = sugerida
                st.rerun()

# --- Mostrar el historial de mensajes ya existente ---
for mensaje in st.session_state.historial:
    avatar = "🌙" if mensaje["role"] == "assistant" else None
    with st.chat_message(mensaje["role"], avatar=avatar):
        st.write(mensaje["content"])
        if mensaje["role"] == "assistant" and mensaje.get("fuentes"):
            etiquetas = [NOMBRES_FUENTES.get(f, f) for f in mensaje["fuentes"]]
            st.markdown(f"<p class='fuente-caption'>📄 Fuente: {', '.join(etiquetas)}</p>", unsafe_allow_html=True)

# --- Caja de entrada de texto para la pregunta del usuario ---
pregunta_escrita = st.chat_input("Escribí tu pregunta aquí...")

# Si se tocó un botón de pregunta sugerida, se usa esa; si no, la que se escribió
pregunta = st.session_state.pregunta_pendiente or pregunta_escrita
st.session_state.pregunta_pendiente = None

if pregunta:
    with st.chat_message("user"):
        st.write(pregunta)

    with st.chat_message("assistant", avatar="🌙"):
        with st.spinner("Escribiendo..."):
            resultado = generar_respuesta(pregunta, historial=st.session_state.historial)

        escribir_con_efecto(resultado["respuesta"])

        if resultado["fuentes"]:
            etiquetas = [NOMBRES_FUENTES.get(f, f) for f in resultado["fuentes"]]
            st.markdown(f"<p class='fuente-caption'>📄 Fuente: {', '.join(etiquetas)}</p>", unsafe_allow_html=True)

    st.session_state.historial.append({"role": "user", "content": pregunta})
    st.session_state.historial.append({
        "role": "assistant",
        "content": resultado["respuesta"],
        "fuentes": resultado["fuentes"]
    })
