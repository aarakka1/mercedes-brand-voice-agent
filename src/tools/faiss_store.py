from pathlib import Path

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from src.config import EMBEDDING_MODEL, FAISS_INDEX_PATH

_embeddings: HuggingFaceEmbeddings | None = None
_store: FAISS | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return _embeddings


def build_faiss_store(texts: list[str]) -> FAISS:
    global _store
    _store = FAISS.from_texts(texts, get_embeddings())
    return _store


def save_faiss_store(path: str = FAISS_INDEX_PATH) -> None:
    if _store is not None:
        Path(path).mkdir(parents=True, exist_ok=True)
        _store.save_local(path)


def load_faiss_store(path: str = FAISS_INDEX_PATH) -> bool:
    global _store
    if Path(path).exists():
        _store = FAISS.load_local(
            path, get_embeddings(), allow_dangerous_deserialization=True
        )
        return True
    return False


def query_store(query: str, k: int = 4) -> list[str]:
    if _store is None:
        return []
    docs = _store.similarity_search(query, k=k)
    return [doc.page_content for doc in docs]
