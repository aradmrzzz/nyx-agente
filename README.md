# 🌙 Nyx — Agente de IA para Tienda Online

Proyecto desarrollado para el **Challenge AlurAgente** (Oracle Next Education). Nyx es un agente de inteligencia artificial que responde preguntas en lenguaje natural sobre una tienda online ficticia, utilizando información de una base de conocimiento propia (catálogo de productos, políticas de envío, devoluciones y preguntas frecuentes).

## 📋 Descripción del proyecto

Nyx es un asistente virtual de atención al cliente basado en **RAG (Retrieval-Augmented Generation)**. En vez de depender únicamente del conocimiento general de un modelo de lenguaje, el agente busca información relevante dentro de los documentos propios de la tienda antes de generar cada respuesta, lo que le permite responder con datos reales, actualizados y verificables, evitando inventar información que no está en las fuentes.

El agente cubre cuatro áreas de conocimiento:
- 🛒 **Catálogo de productos** — nombres, categorías, precios, stock y descripciones
- 🚚 **Política de envíos** — zonas de cobertura, tiempos de entrega, costos
- 🔄 **Política de devoluciones** — plazos, garantías, proceso de reembolso
- ❓ **Preguntas frecuentes** — pagos, cuotas, atención al cliente, cancelaciones

## 🏗️ Arquitectura

El sistema funciona en dos etapas: una etapa de preparación (offline, se corre una sola vez) y una etapa de consulta (online, se ejecuta en cada pregunta del usuario).

**Etapa de preparación — `procesar_docs.py`**
1. Se leen los documentos de la carpeta `documentos/` (CSV, PDF y TXT).
2. Cada documento se divide en fragmentos (*chunks*) de aproximadamente 900 caracteres, con solapamiento entre fragmentos consecutivos para no perder contexto en los bordes.
3. Cada fragmento se convierte en un vector numérico (*embedding*) mediante la API de OpenAI.
4. Todos los vectores se indexan con **FAISS**, una librería de búsqueda por similitud, y se guardan en disco junto con el texto original de cada fragmento.

**Etapa de consulta — `agente.py` + `app.py`**
1. El usuario escribe una pregunta en la interfaz de chat.
2. La pregunta se convierte también en un vector (embedding).
3. FAISS compara ese vector contra el índice y devuelve los fragmentos de texto más relevantes.
4. Esos fragmentos se arman como contexto y se envían junto con la pregunta a un modelo de lenguaje (GPT), con instrucciones explícitas de responder solo en base a ese contexto.
5. El modelo genera la respuesta, que se muestra en la interfaz junto con la fuente del documento utilizado.
6. El historial de la conversación se guarda en la sesión, permitiendo preguntas de seguimiento con contexto (por ejemplo, "¿y tienen otros colores?" después de haber preguntado por un producto puntual).

## 🛠️ Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Interfaz de usuario | Streamlit |
| Búsqueda semántica / vectorial | FAISS (Facebook AI Similarity Search) |
| Generación de embeddings | OpenAI (`text-embedding-3-small`) |
| Generación de respuestas | OpenAI (`gpt-4o-mini`) |
| Lectura de PDF | pypdf |
| Manejo de datos tabulares | pandas |
| Lenguaje | Python 3 |

## ⚙️ Instrucciones de ejecución

### Requisitos previos
- Python 3.10 o superior
- Una API key de OpenAI con crédito disponible ([platform.openai.com](https://platform.openai.com/api-keys))

### 1. Clonar el repositorio
```bash
git clone https://github.com/aradmrzzz/nyx-agente.git
cd nyx-agente
```

### 2. Crear y activar un entorno virtual
```bash
python -m venv venv
```
En Windows (PowerShell):
```bash
venv\Scripts\Activate.ps1
```
En Linux/Mac:
```bash
source venv/bin/activate
```

### 3. Instalar las dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar la API key
Crear un archivo `.env` en la raíz del proyecto con el siguiente contenido:
```
OPENAI_API_KEY=tu_clave_de_openai_aqui
```

### 5. Generar el índice de búsqueda
Este paso procesa los documentos y genera el índice vectorial (solo es necesario correrlo una vez, o cada vez que se modifiquen los documentos):
```bash
python src/procesar_docs.py
```

### 6. Ejecutar la aplicación
```bash
streamlit run src/app.py
```
La aplicación se abre automáticamente en el navegador, en `http://localhost:8501`.

## 💬 Ejemplos de preguntas y respuestas

**Pregunta:** ¿Cuánto cuesta el smartwatch?
**Respuesta:** El Smartwatch FitPro 3 cuesta 350.000 Gs. Si necesitas más información, no dudes en preguntar.

**Pregunta:** ¿Hacen envíos a Ciudad del Este?
**Respuesta:** Sí, realizamos envíos a Ciudad del Este. Los tiempos de entrega son de 24 a 48 horas hábiles.

**Pregunta:** ¿Cuántos días tengo para devolver un producto?
**Respuesta:** Tenés 10 días corridos desde la fecha de recepción del producto para solicitar una devolución o cambio, siempre que el artículo esté en su empaque original, sin uso y con todos sus accesorios.

**Pregunta:** ¿Puedo pagar en cuotas sin interés?
**Respuesta:** Sí, con tarjetas de crédito de bancos adheridos ofrecemos hasta 6 cuotas sin interés en compras superiores a 300.000 guaraníes.

**Pregunta de seguimiento (con memoria de sesión):**
> Usuario: ¿Cuánto cuesta el smartwatch?
> Nyx: El Smartwatch FitPro 3 cuesta 350.000 Gs...
> Usuario: ¿y tienen otros colores?
> Nyx: Lamentablemente, no tengo información sobre la disponibilidad de otros colores para los productos. Te sugiero contactar al soporte de la tienda para obtener más detalles.

Este último ejemplo demuestra dos comportamientos clave del agente: mantiene el contexto de la conversación (entendió que la pregunta se refería al smartwatch mencionado antes) y no inventa información que no está en sus documentos fuente.

## 📁 Estructura del proyecto

```
nyx-agente/
├── .streamlit/
│   └── config.toml          # Configuración de tema visual
├── assets/
│   └── logo.jpg              # Logo de la marca
├── documentos/                # Base de conocimiento del agente
│   ├── catalogo_productos.csv
│   ├── politica_envios.pdf
│   ├── politica_devoluciones.pdf
│   └── preguntas_frecuentes.pdf
├── indice/                    # Índice FAISS generado (no se versiona)
├── src/
│   ├── procesar_docs.py       # Chunking + embeddings + construcción del índice
│   ├── agente.py               # Lógica de búsqueda y generación de respuestas
│   └── app.py                    # Interfaz de chat en Streamlit
├── .env                        # API key (no se versiona)
├── .gitignore
├── requirements.txt
└── README.md
```

## 🔗 Enlaces

- **Repositorio:** https://github.com/aradmrzzz/nyx-agente
- **Demo en vivo:** https://nyx-agente.streamlit.app/

---
*Proyecto desarrollado como parte del Challenge AlurAgente de Oracle Next Education.*
