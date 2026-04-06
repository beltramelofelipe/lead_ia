from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


def get_splitter(chunk_size: int = 800, chunk_overlap: int = 150) -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", ", ", " "],
        length_function=len,
    )


def split_documents(docs: list[Document], **kwargs) -> list[Document]:
    splitter = get_splitter(**kwargs)
    return splitter.split_documents(docs)
