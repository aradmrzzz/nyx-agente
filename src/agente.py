"""
agente.py
Contiene la lógica principal del agente: dado un índice FAISS ya construido,
busca los fragmentos más relevantes para una pregunta y genera una respuesta
en lenguaje natural usando GPT.
"""

import os
import pickle
import faiss
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CARPETA_INDICE = "indice"
MODELO_EMBEDDINGS = "text-embedding-3-small"
MODELO_CHAT = "gpt-4o-mini"
CANTIDAD_FRAGMENTOS_A_BUSCAR = 6  # cuántos fragmentos relevantes se recuperan por pregunta

PROMPT_SISTEMA = """Sos el asistente virtual de la tienda online Nyx, una tienda de venta de artículos variados.
Respondé las preguntas del cliente ÚNICAMENTE usando la información del contexto que se te proporciona.
Si la respuesta no está en el contexto, decí amablemente que no tenés esa información y sugerí contactar
al soporte de la tienda. No inventes datos, precios ni políticas que no estén en el contexto.

Prestá especial atención cuando el contexto mencione distintos valores según la ciudad, zona, categoría
de producto o monto de compra (por ejemplo, plazos de envío distintos para distintas ciudades, o precios
distintos según el producto). Antes de responder, identificá específicamente a qué ciudad/categoría/caso
se refiere la pregunta del cliente, y usá el valor que corresponda exactamente a ese caso, sin mezclarlo
con otros valores mencionados en el mismo párrafo para casos diferentes.

Respondé de forma clara, amable y concisa, en español."""


def cargar_indice():
    """Carga el índice FAISS y los metadatos guardados por procesar_docs.py.
    Si el índice no existe todavía (por ejemplo, en un deploy nuevo donde la
    carpeta 'indice/' no se subió a GitHub), lo genera automáticamente antes
    de cargarlo."""
    ruta_indice = os.path.join(CARPETA_INDICE, "indice.faiss")
    ruta_metadatos = os.path.join(CARPETA_INDICE, "metadatos.pkl")

    if not os.path.exists(ruta_indice) or not os.path.exists(ruta_metadatos):
        import procesar_docs
        chunks_nuevos = procesar_docs.cargar_documentos()
        indice_nuevo, chunks_nuevos = procesar_docs.construir_indice(chunks_nuevos)
        procesar_docs.guardar_indice(indice_nuevo, chunks_nuevos)

    indice = faiss.read_index(ruta_indice)
    with open(ruta_metadatos, "rb") as f:
        chunks = pickle.load(f)

    return indice, chunks


def generar_embedding_pregunta(pregunta):
    """Convierte la pregunta del usuario en un vector."""
    respuesta = client.embeddings.create(
        model=MODELO_EMBEDDINGS,
        input=pregunta
    )
    return respuesta.data[0].embedding


def buscar_fragmentos_relevantes(pregunta, indice, chunks, cantidad=CANTIDAD_FRAGMENTOS_A_BUSCAR):
    """Busca en el índice FAISS los fragmentos más parecidos a la pregunta."""
    vector_pregunta = generar_embedding_pregunta(pregunta)
    vector_pregunta = np.array([vector_pregunta]).astype("float32")

    distancias, indices_resultado = indice.search(vector_pregunta, cantidad)

    fragmentos_encontrados = []
    for idx in indices_resultado[0]:
        if idx != -1:
            fragmentos_encontrados.append(chunks[idx])

    return fragmentos_encontrados


def armar_contexto(fragmentos):
    """Junta los fragmentos recuperados en un solo bloque de texto para el prompt."""
    partes = []
    for fragmento in fragmentos:
        partes.append(f"[Fuente: {fragmento['fuente']}]\n{fragmento['texto']}")
    return "\n\n".join(partes)


def generar_respuesta(pregunta, historial=None):
    """
    Función principal del agente: busca contexto relevante y genera la respuesta.
    'historial' es una lista opcional de mensajes previos (para mantener memoria
    de sesión), con formato [{"role": "user"/"assistant", "content": "..."}].

    Devuelve un diccionario con la respuesta generada y la lista de documentos
    fuente que se usaron como contexto (sin repetidos, en orden de relevancia).
    """
    indice, chunks = cargar_indice()

    # Para preguntas de seguimiento ("¿y cuánto stock hay?"), la pregunta sola
    # suele ser demasiado genérica para la búsqueda semántica. Se combina con
    # el mensaje anterior del usuario (si existe) solo para buscar en el
    # índice, sin alterar la pregunta original que se le muestra al modelo.
    consulta_busqueda = pregunta
    if historial:
        mensajes_usuario_previos = [m["content"] for m in historial if m["role"] == "user"]
        if mensajes_usuario_previos:
            consulta_busqueda = f"{mensajes_usuario_previos[-1]} {pregunta}"

    fragmentos = buscar_fragmentos_relevantes(consulta_busqueda, indice, chunks)
    contexto = armar_contexto(fragmentos)

    mensajes = [{"role": "system", "content": PROMPT_SISTEMA}]

    if historial:
        # Se manda solo role/content a la API; el campo 'fuentes' es solo
        # para mostrar en la interfaz y no debe llegar a OpenAI.
        for m in historial:
            mensajes.append({"role": m["role"], "content": m["content"]})

    mensajes.append({"role": "user",
        "content": f"Contexto:\n{contexto}\n\nPregunta del cliente: {pregunta}"
    })

    respuesta = client.chat.completions.create(
        model=MODELO_CHAT,
        messages=mensajes,
        temperature=0
    )

    fuentes_usadas = []
    for f in fragmentos:
        if f["fuente"] not in fuentes_usadas:
            fuentes_usadas.append(f["fuente"])

    return {
        "respuesta": respuesta.choices[0].message.content,
        "fuentes": fuentes_usadas
    }


if __name__ == "__main__":
    # Prueba rápida por consola, sin necesidad de levantar Streamlit
    print("Agente Nyx listo. Escribí 'salir' para terminar.\n")
    while True:
        pregunta = input("Vos: ")
        if pregunta.lower() == "salir":
            break
        resultado = generar_respuesta(pregunta)
        print(f"Nyx: {resultado['respuesta']}")
        print(f"(Fuentes: {', '.join(resultado['fuentes'])})\n")
