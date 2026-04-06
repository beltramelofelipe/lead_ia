from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.config.settings import get_settings
from src.rag.embeddings import get_embeddings


def get_vectorstore() -> Chroma:
    settings = get_settings()
    return Chroma(
        persist_directory=settings.chroma_persist_dir,
        embedding_function=get_embeddings(),
        collection_name=settings.chroma_collection,
    )


def add_documents(docs: list[Document]) -> int:
    vs = get_vectorstore()
    vs.add_documents(docs)
    return len(docs)
