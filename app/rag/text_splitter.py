
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(
    documents: list[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[Document]:
    """
    Split loaded documents into smaller text chunks.

    Args:
        documents: Documents returned by the document loader.
        chunk_size: Maximum characters in each chunk.
        chunk_overlap: Characters shared between adjacent chunks.

    Returns:
        A list of smaller Document objects.
    """

    # Validate chunk configuration.
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size."
        )

    # Create the text splitter.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""],
        length_function=len,
    )

    # Split documents while preserving their metadata.
    chunks = text_splitter.split_documents(documents)

    return chunks
