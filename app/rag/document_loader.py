from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf_document(file_path: str) -> list[Document]:
    """
    Load a PDF document and return its pages as LangChain Documents.

    Each Document contains:
    - page_content: Extracted text from a PDF page.
    - metadata: Source filename and page information.
    """

    pdf_path = Path(file_path)

    # Step 1: Validate the file path.
    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    # Step 2: Validate the file extension.
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF files are supported."
        )

    # Step 3: Load the PDF.
    loader = PyPDFLoader(str(pdf_path))

    documents = loader.load()

    # Step 4: Check whether the PDF contains extractable text.
    documents = [
        document
        for document in documents
        if document.page_content.strip()
    ]

    if not documents:
        raise ValueError(
            "No extractable text found in the PDF."
        )

    # Step 5: Return the extracted documents.
    return documents
