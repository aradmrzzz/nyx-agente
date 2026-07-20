# 🌙 Nyx — Agente de IA para Tienda Online

> Agente de Inteligencia Artificial basado en **Retrieval-Augmented Generation (RAG)** para responder consultas sobre una tienda online utilizando una base de conocimiento propia.

---

## 📷 Demo

![Demo de Nyx](./assets/demo.png)

---

# 📑 Tabla de contenidos

* [Descripción](#-descripción-del-proyecto)
* [Características](#-características)
* [Arquitectura](#-arquitectura)
* [Tecnologías](#-tecnologías-utilizadas)
* [Instalación](#-instalación)
* [Ejecutar el proyecto](#-ejecutar-el-proyecto)
* [Ejemplos de uso](#-ejemplos-de-uso)
* [Memoria conversacional](#-memoria-conversacional)
* [Estructura del proyecto](#-estructura-del-proyecto)
* [Limitaciones](#-limitaciones)
* [Mejoras futuras](#-mejoras-futuras)
* [Enlaces](#-enlaces)
* [Autora](#-autora)

---

# 📋 Descripción del proyecto

Nyx es un asistente virtual desarrollado para el **Challenge AlurAgente** de **Oracle Next Education**.

Su objetivo es responder consultas en lenguaje natural sobre una tienda online ficticia utilizando una base de conocimiento propia, evitando generar respuestas inventadas.

A diferencia de un chatbot tradicional, Nyx implementa la arquitectura **Retrieval-Augmented Generation (RAG)**, recuperando primero la información relevante desde documentos internos antes de generar una respuesta.

Esto permite ofrecer respuestas:

* ✅ Basadas en documentos reales.
* ✅ Más precisas.
* ✅ Consistentes.
* ✅ Explicables.
* ✅ Con contexto conversacional.

---

# ✨ Características

* 🤖 Agente conversacional basado en IA.
* 📚 Recuperación de información mediante RAG.
* 🔎 Búsqueda semántica utilizando FAISS.
* 🧠 Memoria conversacional para preguntas de seguimiento.
* 📄 Consulta de documentos PDF, CSV y TXT.
* 💬 Interfaz web desarrollada con Streamlit.
* 🚫 Evita responder con información que no existe en la base documental.

---

# 🏗️ Arquitectura

El sistema trabaja en dos etapas.

## 1️⃣ Construcción del índice

```
Documentos

      │

      ▼

División en Chunks

      │

      ▼

Embeddings

      │

      ▼

Índice FAISS
```

Durante esta etapa:

* Se cargan los documentos.
* Se dividen en fragmentos.
* Cada fragmento se convierte en un embedding.
* Los vectores se almacenan en FAISS.

Este proceso solo debe ejecutarse cuando cambian los documentos.

---

## 2️⃣ Consulta del usuario

```
Usuario

    │

    ▼

Pregunta

    │

    ▼

Embedding

    │

    ▼

FAISS

    │

    ▼

Fragmentos relevantes

    │

    ▼

Modelo LLM

    │

    ▼

Respuesta
```

Cuando un usuario realiza una consulta:

1. La pregunta se convierte en un embedding.
2. FAISS recupera los fragmentos más relevantes.
3. Dichos fragmentos forman el contexto enviado al modelo.
4. El modelo genera una respuesta únicamente con la información recuperada.
5. El historial de conversación permite responder preguntas relacionadas con consultas anteriores.

---

# 🛠️ Tecnologías utilizadas

| Componente            | Tecnología             |
| --------------------- | ---------------------- |
| Lenguaje              | Python 3               |
| Interfaz              | Streamlit              |
| IA Generativa         | OpenAI                 |
| Embeddings            | text-embedding-3-small |
| Modelo de lenguaje    | GPT-4o Mini            |
| Vector Store          | FAISS                  |
| Lectura PDF           | pypdf                  |
| Manipulación de datos | pandas                 |

---

# ⚙️ Instalación

## Requisitos

* Python 3.10 o superior
* API Key de OpenAI

---

## Clonar el repositorio

```bash
git clone https://github.com/aradmrzzz/nyx-agente.git

cd nyx-agente
```

---

## Crear entorno virtual

### Windows

```powershell
python -m venv venv

venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python -m venv venv

source venv/bin/activate
```

---

## Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# 🚀 Ejecutar el proyecto

## Construir el índice

```bash
python src/procesar_docs.py
```

Este paso solo es necesario la primera vez o cuando cambien los documentos.

---

## Ejecutar la aplicación

```bash
streamlit run src/app.py
```

La aplicación estará disponible en:

```
http://localhost:8501
```

---

# 💬 Ejemplos de uso

### Consulta de productos

**Usuario**

> ¿Cuánto cuesta el smartwatch?

**Nyx**

> El Smartwatch FitPro 3 cuesta **350.000 Gs.**

---

### Consulta de envíos

**Usuario**

> ¿Realizan envíos a Ciudad del Este?

**Nyx**

> Sí. El tiempo estimado de entrega es de **24 a 48 horas hábiles.**

---

### Consulta de devoluciones

**Usuario**

> ¿Cuántos días tengo para devolver un producto?

**Nyx**

> Disponés de **10 días corridos** desde la recepción del producto.

---

### Consulta sobre pagos

**Usuario**

> ¿Puedo pagar en cuotas?

**Nyx**

> Sí. Se ofrecen hasta **6 cuotas sin interés** con tarjetas adheridas para compras superiores a **300.000 Gs.**

---

# 🧠 Memoria conversacional

**Usuario**

> ¿Cuánto cuesta el smartwatch?

**Nyx**

> El Smartwatch FitPro 3 cuesta 350.000 Gs.

**Usuario**

> ¿Y tienen otros colores?

**Nyx**

> No encontré información sobre otros colores en los documentos disponibles.

Este ejemplo demuestra que el agente:

* conserva el contexto de la conversación,
* interpreta correctamente preguntas de seguimiento,
* evita inventar información inexistente.

---

# 📁 Estructura del proyecto

```text
nyx-agente/
│
├── assets/
│   ├── logo.jpg
│   └── demo.png
│
├── documentos/
│   ├── catalogo_productos.csv
│   ├── politica_envios.pdf
│   ├── politica_devoluciones.pdf
│   └── preguntas_frecuentes.pdf
│
├── indice/
│
├── src/
│   ├── agente.py
│   ├── app.py
│   └── procesar_docs.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

# 🔗 Enlaces

**Repositorio**

https://github.com/aradmrzzz/nyx-agente

**Demo**

https://nyx-agente.streamlit.app

---

# 👩‍💻 Autora

**Arami De Amoriza**

Proyecto desarrollado como parte del **Challenge AlurAgente** del programa **Oracle Next Education**.

