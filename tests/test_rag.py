import pytest

from src.rag.chunking import split_documents, get_splitter
from langchain_core.documents import Document


class TestChunking:
    def test_splitter_creates_chunks(self):
        splitter = get_splitter(chunk_size=100, chunk_overlap=20)
        assert splitter is not None

    def test_split_documents(self):
        text = ". ".join(["This is a test sentence number " + str(i) for i in range(30)])
        docs = [Document(page_content=text, metadata={"source": "test"})]
        chunks = split_documents(docs, chunk_size=100, chunk_overlap=20)
        assert len(chunks) > 1

    def test_split_preserves_metadata(self):
        docs = [Document(page_content="A" * 500, metadata={"source": "test.txt"})]
        chunks = split_documents(docs, chunk_size=100, chunk_overlap=20)
        for chunk in chunks:
            assert chunk.metadata["source"] == "test.txt"
