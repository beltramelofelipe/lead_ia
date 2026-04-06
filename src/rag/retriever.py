from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain_core.callbacks import CallbackManagerForRetrieverRun

from src.rag.vectorstore import get_vectorstore


class HybridRetriever(BaseRetriever):
    """Hybrid retriever: dense (embeddings) + sparse (BM25) with weighted merge."""

    dense_weight: float = 0.6
    sparse_weight: float = 0.4
    k: int = 5
    chunks: list[Document] = []

    model_config = {"arbitrary_types_allowed": True}

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        vs = get_vectorstore()
        dense_docs = vs.as_retriever(
            search_type="mmr",
            search_kwargs={"k": self.k, "fetch_k": self.k * 4},
        ).invoke(query)

        if not self.chunks:
            return dense_docs

        sparse = BM25Retriever.from_documents(self.chunks, k=self.k)
        sparse_docs = sparse.invoke(query)

        # Weighted merge by position: deduplicate and interleave
        seen = set()
        merged = []
        all_docs = [(d, self.dense_weight) for d in dense_docs] + [
            (d, self.sparse_weight) for d in sparse_docs
        ]
        all_docs.sort(key=lambda x: -x[1])

        for doc, _ in all_docs:
            key = doc.page_content[:100]
            if key not in seen:
                seen.add(key)
                merged.append(doc)
            if len(merged) >= self.k:
                break

        return merged


def get_hybrid_retriever(chunks: list[Document] | None = None, k: int = 5):
    return HybridRetriever(chunks=chunks or [], k=k)
