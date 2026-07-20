"""
procesar_docs.py
Lee los documentos de la carpeta 'documentos/', los divide en fragmentos (chunks),
genera embeddings con OpenAI y guarda un índice FAISS para búsqueda semántica.

Ejecutar: python src/procesar_docs.py
"""

import os
import pickle
import pandas as pd
from pypdf import PdfReader
from openai import OpenAI
import faiss
import numpy as np
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CARPETA_DOCUMENTOS = "documentos"
CARPETA_INDICE = "indice"
MODELO_EMBEDDINGS = "text-embedding-3-small"
TAMANO_CHUNK = 900   # caracteres aproximados por fragmento
SOLAPAMIENTO = 150   # caracteres que se repiten entre fragmentos consecutivos


def leer_pdf(ruta):
    """Extrae todo el texto de un archivo PDF."""
    lector = PdfReader(ruta)
    texto = ""
    for pagina in lector.pages:
        texto += pagina.extract_text() + "\n"
    return texto


def leer_csv(ruta):
    """Convierte cada fila del CSV en una línea de texto legible."""
    df = pd.read_csv(ruta)
    lineas = []
    for _, fila in df.iterrows():
        linea = ", ".join(f"{col}: {fila[col]}" for col in df.columns)
        lineas.append(linea)
    return "\n".join(lineas)


def dividir_en_chunks(texto, tamano=TAMANO_CHUNK, solapamiento=SOLAPAMIENTO):
    """Divide un texto largo en fragmentos más pequeños, con solapamiento
    para no perder contexto entre fragmentos."""
    chunks = []
    inicio = 0
    while inicio < len(texto):
        fin = inicio + tamano
        chunk = texto[inicio:fin].strip()
        if chunk:
            chunks.append(chunk)
        inicio += tamano - solapamiento
    return chunks


def cargar_documentos():
    """Recorre la carpeta de documentos y devuelve una lista de chunks,
    cada uno con su texto y el nombre del archivo de origen."""
    todos_los_chunks = []

    for nombre_archivo in os.listdir(CARPETA_DOCUMENTOS):
        ruta = os.path.join(CARPETA_DOCUMENTOS, nombre_archivo)

        if nombre_archivo.endswith(".pdf"):
            texto = leer_pdf(ruta)
        elif nombre_archivo.endswith(".csv"):
            texto = leer_csv(ruta)
        elif nombre_archivo.endswith(".txt"):
            with open(ruta, "r", encoding="utf-8") as f:
                texto = f.read()
        else:
            continue

        chunks = dividir_en_chunks(texto)
        for chunk in chunks:
            todos_los_chunks.append({
                "texto": chunk,
                "fuente": nombre_archivo
            })

        print(f"Procesado: {nombre_archivo} -> {len(chunks)} fragmentos")

    return todos_los_chunks


def generar_embedding(texto):
    """Llama a la API de OpenAI para obtener el vector de un texto."""
    respuesta = client.embeddings.create(
        model=MODELO_EMBEDDINGS,
        input=texto
    )
    return respuesta.data[0].embedding


def construir_indice(chunks):
    """Genera los embeddings de todos los chunks y arma el índice FAISS."""
    print(f"\nGenerando embeddings para {len(chunks)} fragmentos...")

    vectores = []
    for i, chunk in enumerate(chunks):
        vector = generar_embedding(chunk["texto"])
        vectores.append(vector)
        print(f"  Embedding {i + 1}/{len(chunks)} listo")

    vectores = np.array(vectores).astype("float32")
    dimension = vectores.shape[1]

    indice = faiss.IndexFlatL2(dimension)
    indice.add(vectores)

    return indice, chunks


def guardar_indice(indice, chunks):
    """Guarda el índice FAISS y los metadatos (texto + fuente) en disco."""
    os.makedirs(CARPETA_INDICE, exist_ok=True)
    faiss.write_index(indice, os.path.join(CARPETA_INDICE, "indice.faiss"))
    with open(os.path.join(CARPETA_INDICE, "metadatos.pkl"), "wb") as f:
        pickle.dump(chunks, f)
    print(f"\nÍndice guardado en '{CARPETA_INDICE}/'")


if __name__ == "__main__":
    chunks = cargar_documentos()
    if not chunks:
        print("No se encontraron documentos en la carpeta 'documentos/'.")
    else:
        indice, chunks = construir_indice(chunks)
        guardar_indice(indice, chunks)
        print("\nProceso completo. El agente ya puede usar este índice.")
