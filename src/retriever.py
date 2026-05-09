# retriever.py corregido

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from dataclasses import dataclass

CHROMA_PATH  = "./chroma_store"
EMBED_MODEL  = "nomic-embed-text"   # ⚠️ DEBE ser el mismo que usaste en indexer.py
OLLAMA_MODEL = "llama3.2:3b"
TOP_K        = 3
MIN_SCORE    = 0.7   # ChromaDB usa distancia coseno: menor = más similar; filtra > este valor


@dataclass
class Query:
    text: str
    top_k: int = TOP_K


@dataclass
class AnswerResponse:
    answer: str
    sources: list[str]


def load_vectorstore() -> Chroma:
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    try:
        db = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=embeddings
        )
        return db
    except Exception as e:
        raise RuntimeError(f"[ERROR] No se pudo cargar ChromaDB: {e}")

def retrieve_chunks(db: Chroma, query: Query) -> tuple[list[str], list[str]]:
    try:
        results = db.similarity_search_with_score(query.text, k=query.top_k)
        texts: list[str] = []
        sources: list[str] = []

        for doc, score in results:
            print(f"  [DEBUG] score={score:.4f} | fuente={doc.metadata.get('source', '?')}")
            # Sin filtro de score — el LLM decide si el contexto es útil
            texts.append(doc.page_content)
            sources.append(doc.metadata.get("source", "desconocido"))

        return texts, sources
    except Exception as e:
        print(f"[ERROR] Fallo en recuperación: {e}")
        return [], []

def build_prompt(chunks: list[str], question: str) -> str:
    context = "\n\n---\n\n".join(chunks)
    return f"""Usa SOLO el siguiente texto para responder. No uses conocimiento propio.
Copia y explica la información que encuentres en el texto sobre la pregunta.

TEXTO DEL CURSO:
{context}

PREGUNTA: {question}

RESPUESTA (basada solo en el texto de arriba):"""

def ask(question: str) -> AnswerResponse:
    query = Query(text=question)
    db = load_vectorstore()
    chunks, sources = retrieve_chunks(db, query)

    if not chunks:
        return AnswerResponse(
            answer="No encontré información sobre ese tema en los documentos del curso.",
            sources=[]
        )

    prompt = build_prompt(chunks, question)
    try:
        llm = OllamaLLM(model=OLLAMA_MODEL)
        answer = llm.invoke(prompt)
    except Exception as e:
        return AnswerResponse(
            answer=f"[ERROR] No se pudo conectar con Ollama: {e}",
            sources=[]
        )

    return AnswerResponse(answer=answer, sources=list(set(sources)))


def chat_loop() -> None:
    print("\n🎓 Tutor Inteligente de IA — powered by Ollama + ChromaDB")
    print("=" * 55)
    print("Escribe tu pregunta o 'salir' para terminar.\n")

    while True:
        try:
            question = input("📚 Tu pregunta: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 ¡Hasta luego!")
            break

        if not question:
            continue
        if question.lower() in ("salir", "exit", "quit"):
            print("👋 ¡Hasta luego!")
            break

        print("\n⏳ Buscando en los documentos del curso...\n")
        response = ask(question)

        print(f"🤖 Respuesta:\n{response.answer}")
        if response.sources:
            print(f"\n📄 Fuentes: {', '.join(response.sources)}")
        print("\n" + "-" * 55 + "\n")


if __name__ == "__main__":
    chat_loop()
