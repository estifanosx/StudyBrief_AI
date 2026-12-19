
from pathlib import Path
from uuid import uuid4

from backend.rag.pdf_reader import extract_text_from_pdf
from backend.rag.text_splitter import text_extracter
from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import replace_document


class EmptyDocumentError(ValueError):
    """The PDF contains no extractable text."""


def upload_pdf(file_path, user_id):
    file_path = Path(file_path)

    pages = extract_text_from_pdf(file_path)

    chunks = []
    metadatas = []
    ids = []

    # Every upload receives fresh IDs.
    upload_id = uuid4().hex

    for page in pages:
        page_number = page["page_number"]

        page_chunks = text_extracter(page["text"])

        for chunk in page_chunks:
            chunks.append(chunk)

            metadatas.append({
                "filename": file_path.name,
                "page_number": page_number,
                "user_id": user_id,
            })

            ids.append(
                f"user_{user_id}_{file_path.name}_"
                f"{upload_id}_chunk_{len(chunks)}"
            )

    if not chunks:
        raise EmptyDocumentError(
            "No readable text found in this PDF. "
            "Scanned or image-only PDFs are not supported."
        )

    embeddings = generate_embedding(chunks)

    replace_document(
        file_path.name,
        user_id,
        chunks,
        embeddings,
        metadatas,
        ids,
    )

    return {
        "filename": file_path.name,
        "pages": len(pages),
        "chunks": len(chunks),
        "message": "PDF uploaded and processed successfully",
    }
