"""
diagnostico.py
Muestra el texto exacto de todos los fragmentos guardados en el índice,
para verificar si el contenido se extrajo correctamente de los PDF.

Ejecutar: python src/diagnostico.py
"""

import pickle
import os

CARPETA_INDICE = "indice"

with open(os.path.join(CARPETA_INDICE, "metadatos.pkl"), "rb") as f:
    chunks = pickle.load(f)

for i, chunk in enumerate(chunks):
    print(f"--- Fragmento {i} | Fuente: {chunk['fuente']} ---")
    print(chunk["texto"])
    print()
    if chunk["fuente"] == "politica_envios.pdf":
        print(">>> VERSIÓN CRUDA (repr) para detectar caracteres ocultos:")
        print(repr(chunk["texto"]))
        print()
