# 🎓 Tutor Inteligente de IA — RAG MVP

**Asignatura:** Inteligencia Artificial
**Metodología:** SDD (Spec-Driven Development)
**Arquitectura:** RAG (Retrieval-Augmented Generation)
**Modelos:** `nomic-embed-text` (embeddings) + `llama3.2:3b` (respuestas) via Ollama

---

## 📁 Estructura del Proyecto

tutor_ia/
├── src/
│ ├── indexer.py # Fase sdd-init: ingesta y vectorización
│ └── retriever.py # Fase sdd-apply: consulta y generación
├── docs/ # Coloca aquí tus documentos del curso
│ └── (PDF, .txt, .pl)
├── chroma_store/ # Generado automáticamente al indexar
├── requirements.txt
└── README.md

---

## ⚙️ Requisitos

- Python 3.11+
- Ollama instalado y corriendo
- Modelos descargados: `nomic-embed-text` y `llama3.2:3b`

---

## 🚀 Instalación paso a paso

### 1. Clonar/descomprimir el proyecto

cd tutor_ia

### 2. Crear entorno virtual

python3 -m venv venv
source venv/bin/activate

### 3. Instalar dependencias

pip install -r requirements.txt

### 4. Iniciar Ollama (en una terminal separada)

ollama serve

### 5. Descargar los modelos necesarios

ollama pull llama3.2:3b
ollama pull nomic-embed-text

### 6. Colocar documentos del curso en ./docs/

cp /ruta/a/guia_didactica.pdf ./docs/
cp /ruta/a/notas.txt ./docs/

---

## 📥 Indexar documentos (sdd-init)

python src/indexer.py

Salida esperada:
🔍 Iniciando indexación de documentos...
[INFO] Cargando: material_ia.txt
[INFO] Documentos cargados: 1
[INFO] Total de chunks generados: 70
[INFO] Generando embeddings con nomic-embed-text...
[INFO] Almacenando en ChromaDB en ./chroma_store...
✅ Indexación completa.
Documentos procesados : 1
Chunks almacenados : 70
Vector store : ./chroma_store

⚠️ Si cambias o agregas documentos en ./docs/, borra ./chroma_store/ y vuelve a indexar:
rm -rf ./chroma_store
python src/indexer.py

---

## 💬 Chatear con el Tutor (sdd-apply)

python src/retriever.py

Sesión real de ejemplo:
🎓 Tutor Inteligente de IA — powered by Ollama + ChromaDB
=======================================================
Escribe tu pregunta o 'salir' para terminar.

📚 Tu pregunta: de que trata la semana 7?

⏳ Buscando en los documentos del curso...

[DEBUG] score=0.5700 | fuente=material_ia.txt
[DEBUG] score=0.5956 | fuente=material_ia.txt
[DEBUG] score=0.7496 | fuente=material_ia.txt

🤖 Respuesta:
La semana 7 del curso se divide en dos temas:

1. "LA ANATOMÍA DE UN PROBLEMA" y
2. "BÚSQUEDA CIEGA (NO INFORMADA)".
   En relación con la pregunta, la respuesta es que trata sobre
   el tema de la búsqueda ciega (no informada).

## 📄 Fuentes: material_ia.txt

📚 Tu pregunta: salir
👋 ¡Hasta luego!

💡 Los scores [DEBUG] indican qué tan relevantes son los chunks recuperados.
Valores menores a ~0.75 indican buena similitud semántica con tu pregunta.

---

## 🏗️ Arquitectura (Clean Architecture)

┌─────────────────────────────────────┐
│ INTERFAZ (Terminal CLI) │
├─────────────────────────────────────┤
│ APLICACIÓN (indexer / retriever) │
├─────────────────────────────────────┤
│ DOMINIO (Query, AnswerResponse) │
├─────────────────────────────────────┤
│ INFRAESTRUCTURA (ChromaDB, Ollama) │
└─────────────────────────────────────┘

---

## 🔒 Principios SOLID aplicados

S — indexer.py solo indexa; retriever.py solo consulta
O — Agregar nuevo vector store sin modificar código existente
L — ChromaDB intercambiable por cualquier otro vector store
I — Funciones de indexación y consulta completamente separadas
D — Dependencias inyectadas via configuración, no hardcodeadas

---

## 🛠️ Stack Tecnológico

Lenguaje : Python 3.12+
Orquestación RAG : LangChain + langchain-chroma
Embeddings : nomic-embed-text via Ollama
Vector Store : ChromaDB local
LLM : llama3.2:3b via Ollama
Parser PDF : pypdf
Interfaz : CLI (Terminal)
