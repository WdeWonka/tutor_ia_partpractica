"""
indexer.py — Fase sdd-init
Ingiere documentos del curso (PDF, .pl, .txt) y los almacena en ChromaDB.
Responsabilidad única: SOLO indexa, nunca genera respuestas.
"""

import os
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma                    # ← actualizado
from langchain_ollama import OllamaEmbeddings


# ── Configuración ──────────────────────────────────────────────
DOCS_PATH     = "./docs"
CHROMA_PATH   = "./chroma_store"
CHUNK_SIZE    = 500
CHUNK_OVERLAP = 50
EMBED_MODEL   = "nomic-embed-text"


def load_pdf(path: str) -> str:
    """Extrae texto de un PDF usando pypdf."""
    try:
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted
        return text
    except Exception as e:
        print(f"[ERROR] No se pudo leer {path}: {e}")
        return ""


def load_text(path: str) -> str:
    """Lee archivos .txt o .pl como texto plano."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"[ERROR] No se pudo leer {path}: {e}")
        return ""


def load_documents(docs_path: str) -> list[dict]:
    """
    Recorre la carpeta docs/ y carga todos los documentos soportados.
    Retorna lista de dicts con {content, source}.
    """
    documents = []
    supported = (".pdf", ".txt", ".pl")

    for filename in os.listdir(docs_path):
        if not filename.endswith(supported):
            continue

        filepath = os.path.join(docs_path, filename)
        print(f"[INFO] Cargando: {filename}")

        if filename.endswith(".pdf"):
            content = load_pdf(filepath)
        else:
            content = load_text(filepath)

        if content.strip():
            documents.append({"content": content, "source": filename})

    return documents


def chunk_documents(documents: list[dict]) -> tuple[list[str], list[dict]]:
    """
    Divide los documentos en chunks con solapamiento.
    Retorna textos y metadatos separados para ChromaDB.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " "]
    )

    texts: list[str] = []
    metadatas: list[dict] = []

    for doc in documents:
        chunks = splitter.split_text(doc["content"])
        for chunk in chunks:
            texts.append(chunk)
            metadatas.append({"source": doc["source"]})

    return texts, metadatas


def index_documents() -> None:
    """
    Pipeline completo de indexación:
    1. Carga documentos
    2. Fragmenta en chunks
    3. Genera embeddings locales con Ollama
    4. Persiste en ChromaDB
    """
    print("\n🔍 Iniciando indexación de documentos...\n")

    # 1. Cargar documentos
    documents = load_documents(DOCS_PATH)
    if not documents:
        print("[ADVERTENCIA] No se encontraron documentos en ./docs")
        return

    print(f"[INFO] Documentos cargados: {len(documents)}")

    # 2. Fragmentar
    texts, metadatas = chunk_documents(documents)
    print(f"[INFO] Total de chunks generados: {len(texts)}")

    # 3. Embeddings locales con Ollama
    print(f"[INFO] Generando embeddings con {EMBED_MODEL}...")
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)

    # 4. Persistir en ChromaDB
    print(f"[INFO] Almacenando en ChromaDB en {CHROMA_PATH}...")
    try:
        Chroma.from_texts(
            texts=texts,
            embedding=embeddings,
            metadatas=metadatas,
            persist_directory=CHROMA_PATH
        )
        print(f"\n✅ Indexación completa.")
        print(f"   Documentos procesados : {len(documents)}")
        print(f"   Chunks almacenados    : {len(texts)}")
        print(f"   Vector store          : {CHROMA_PATH}\n")
    except Exception as e:
        print(f"[ERROR] Fallo al persistir en ChromaDB: {e}")


if __name__ == "__main__":
    index_documents()
