# 🌙 Nyx — Agente de IA para Tienda Online

Proyecto desarrollado para el **Challenge AlurAgente** de **Oracle Next Education**.

Nyx es un agente de inteligencia artificial que responde preguntas en lenguaje natural sobre una tienda online ficticia utilizando una base de conocimiento propia mediante la técnica **RAG (Retrieval-Augmented Generation)**.

![Demo de Nyx](assets/demo.gif)

---

# 📋 Descripción del proyecto

Nyx es un asistente virtual de atención al cliente que, antes de responder una consulta, busca información relevante dentro de los documentos de la empresa.

De esta forma puede responder utilizando información real y verificable, reduciendo las posibilidades de generar respuestas inventadas.

El agente cubre cuatro áreas de conocimiento:

* 🛒 **Catálogo de productos**

  * Nombres
  * Categorías
  * Precios
  * Stock
  * Descripciones

* 🚚 **Políticas de envío**

  * Zonas de cobertura
  * Costos
  * Tiempos de entrega

* 🔄 **Políticas de devoluciones**

  * Plazos
  * Garantías
  * Reembolsos

* ❓ **Preguntas frecuentes**

  * Métodos de pago
  * Cuotas
  * Cancelaciones
  * Atención al cliente

---

# 🏗️ Arquitectura

El sistema funciona en dos etapas.

## 1. Preparación del índice (`procesar_docs.py`)

Durante esta etapa:

* Se leen los documentos de la carpeta `documentos/`.
* Se procesan archivos CSV, PDF y TXT.
* Los documentos se dividen en fragmentos (*chunks*).
* Cada fragmento se transforma en un *embedding* mediante OpenAI.
* Los vectores se almacenan en un índice FAISS para búsquedas semánticas.

Este proceso solo debe ejecutarse cuando cambian los documentos.

---

## 2. Consulta del usuario (`agente.py` + `app.py`)

Cuando el usuario realiza una pregunta:

1. La consulta se convierte en un embedding.
2. FAISS recupera los fragmentos más relevantes.
3. Dichos fragmentos se envían al modelo de lenguaje como contexto.
4. El modelo genera una respuesta basada únicamente en esa información.
5. El historial de conversación se mantiene para permitir preguntas de seguimiento.

---

# 🛠️ Tecnologías utilizadas

| Componente         | Tecnología                        |
| ------------------ | --------------------------------- |
| Interfaz           | Streamlit                         |
| Búsqueda vectorial | FAISS                             |
| Embeddings         | OpenAI (`text-embedding-3-small`) |
| Modelo LLM         | OpenAI (`gpt-4o-mini`)            |
| Lectura de PDF     | pypdf                             |
| Manejo de datos    | pandas                            |
| Lenguaje           | Python 3                          |

---

# ⚙️ Instalación

## Requisitos

* Python 3.10 o superior
* API Key de OpenAI con crédito disponible

> **Nota:** La API de OpenAI no es gratuita. Tanto los embeddings como las respuestas consumen crédito.

## 1. Clonar el repositorio

```bash
git clone https://github.com/aradmrzzz/nyx-agente.git
cd nyx-agente
```

## 2. Crear un entorno virtual

```bash
python -m venv venv
```

### Windows

```powershell
venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
source venv/bin/activate
```

## 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 4. Generar el índice

```bash
python src/procesar_docs.py
```

Este paso solo es necesario la primera vez o cuando cambien los documentos.

## 5. Ejecutar la aplicación

```bash
streamlit run src/app.py
```

La aplicación estará disponible en:

```
http://localhost:8501
```

---

# 💬 Ejemplos de uso

### Consulta de producto

**Usuario**

> ¿Cuánto cuesta el smartwatch?

**Nyx**

> El Smartwatch FitPro 3 cuesta **350.000 Gs.**

---

### Consulta de envíos

**Usuario**

> ¿Hacen envíos a Ciudad del Este?

**Nyx**

> Sí. Los envíos a Ciudad del Este tienen un tiempo estimado de **24 a 48 horas hábiles.**

---

### Consulta de devoluciones

**Usuario**

> ¿Cuántos días tengo para devolver un producto?

**Nyx**

> Tenés **10 días corridos** desde la recepción del producto para solicitar un cambio o devolución.

---

### Consulta sobre pagos

**Usuario**

> ¿Puedo pagar en cuotas?

**Nyx**

> Sí. Ofrecemos hasta **6 cuotas sin interés** con tarjetas de bancos adheridos para compras superiores a **300.000 Gs.**

---

## Memoria conversacional

**Usuario**

> ¿Cuánto cuesta el smartwatch?

**Nyx**

> El Smartwatch FitPro 3 cuesta 350.000 Gs.

**Usuario**

> ¿Y tienen otros colores?

**Nyx**

> No dispongo de información sobre otros colores en la documentación disponible.

Este ejemplo demuestra que Nyx mantiene el contexto de la conversación y evita generar información que no se encuentra en la base de conocimiento.

---

# 📁 Estructura del proyecto

```text
nyx-agente/
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── logo.jpg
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
│   ├── procesar_docs.py
│   ├── agente.py
│   └── app.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

# 🔗 Enlaces

* **Repositorio:** https://github.com/aradmrzzz/nyx-agente
* **Demo en vivo:** https://nyx-agente.streamlit.app

---

## 👩‍💻 Autora

**Arami De Amoriza**

Proyecto desarrollado como parte del **Challenge AlurAgente** de **Oracle Next Education**.
