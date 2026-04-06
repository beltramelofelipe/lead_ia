from langchain_community.embeddings import FastEmbedEmbeddings

from src.config.settings import get_settings


def get_embeddings() -> FastEmbedEmbeddings:
    settings = get_settings()
    return FastEmbedEmbeddings(model_name=settings.embedding_model)
