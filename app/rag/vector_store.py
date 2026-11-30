import hashlib
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.rag.embeddings import get_embeddings


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# ChromaDB persistent storage directory
CHROMA_DB_DIR = PROJECT_ROOT / "data" / "chroma"


# ChromaDB collection name
COLLECTION_NAME = "enterprise_ai_knowledge"


def get_vector_store() -> Chroma:
    """
    Initialize and return the persistent ChromaDB vector store.
    """

    # Create storage directory if it does not exist.
    CHROMA_DB_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Initialize ChromaDB.
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DB_DIR),
    )

    return vector_store


def index_documents(
    documents: list[Document],
) -> Chroma:
    """
    Generate embeddings and store documents in ChromaDB.

    Each document receives a deterministic ID based on
    its source, page, position, and content.
    """

    if not documents:
        raise ValueError(
            "No documents provided for indexing."
        )

    # Initialize vector store.
    vector_store = get_vector_store()

    # Generate deterministic IDs.
    document_ids = []

    for index, document in enumerate(documents):

        source = str(
            document.metadata.get("source", "unknown")
        )

        page = str(
            document.metadata.get("page", "unknown")
        )

        identity = (
            f"{source}|{page}|{index}|"
            f"{document.page_content}"
        )

        document_id = hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()

        document_ids.append(document_id)

    # Store documents and their embeddings.
    vector_store.add_documents(
        documents=documents,
        ids=document_ids,
    )

    return vector_store