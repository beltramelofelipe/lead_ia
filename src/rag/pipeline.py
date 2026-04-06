import logging
import time

from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_groq import ChatGroq

from src.config.settings import get_settings
from src.rag.chunking import split_documents
from src.rag.retriever import get_hybrid_retriever
from src.rag.vectorstore import get_vectorstore

logger = logging.getLogger(__name__)


class RAGPipeline:
    def __init__(self):
        settings = get_settings()
        self.vectorstore = get_vectorstore()
        self.llm = ChatGroq(
            model=settings.groq_model,
            temperature=settings.groq_temperature,
            api_key=settings.groq_api_key,
        )
        self._chunks_cache: list = []

    def ingest_documents(self, file_paths: list[str]) -> int:
        all_chunks = []
        for path in file_paths:
            if path.endswith(".pdf"):
                loader = PyPDFLoader(path)
            elif path.endswith(".csv"):
                loader = CSVLoader(path)
            else:
                loader = TextLoader(path)

            docs = loader.load()
            chunks = split_documents(docs)
            all_chunks.extend(chunks)

        self.vectorstore.add_documents(all_chunks)
        self._chunks_cache = all_chunks
        logger.info(f"Ingested {len(all_chunks)} chunks from {len(file_paths)} files")
        return len(all_chunks)

    def get_retriever(self, k: int = 5):
        return get_hybrid_retriever(
            chunks=self._chunks_cache if self._chunks_cache else None,
            k=k,
        )

    def query(self, question: str, prompt_template: str | None = None) -> dict:
        start = time.time()

        template = prompt_template or """You are a B2B sales intelligence assistant.
Answer based ONLY on the context below. If the information is not
available, say "Information not found in knowledge base."

Context: {context}

Question: {question}

Provide a clear, actionable answer."""

        prompt = ChatPromptTemplate.from_template(template)
        retriever = self.get_retriever()

        def format_docs(docs):
            return "\n\n---\n\n".join(
                f"[Source: {d.metadata.get('source', 'unknown')}]\n{d.page_content}"
                for d in docs
            )

        chain = (
            {
                "context": retriever | format_docs,
                "question": RunnablePassthrough(),
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )

        response = chain.invoke(question)
        latency_ms = (time.time() - start) * 1000

        return {
            "answer": response,
            "latency_ms": round(latency_ms, 2),
            "chunks_retrieved": 5,
        }
