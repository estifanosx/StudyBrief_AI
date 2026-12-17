
from pathlib import Path

from backend.rag.pdf_reader import extract_text_from_pdf
from backend.rag.text_splitter import text_extracter
from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import store_chunks, delete_document


def upload_pdf(file_path, user_id):
    file_path = Path(file_path)

    delete_document(file_path.name, user_id)

    pages = extract_text_from_pdf(file_path)

    chunks = []
    metadatas = []
    ids = []

    for page in pages:
        page_number = page["page_number"]

        page_chunks = text_extracter(page["text"])

        for chunk in page_chunks:
            chunks.append(chunk)

            metadatas.append({
                "filename": file_path.name,
                "page_number": page_number,
                "user_id": user_id
            })

            ids.append(
                f"user_{user_id}_{file_path.name}_page_{page_number}_chunk_{len(chunks)}"
            )

    embeddings = generate_embedding(chunks)

    store_chunks(
        chunks,
        embeddings,
        metadatas,
        ids
    )

    return {
        "filename": file_path.name,
        "pages": len(pages),
        "chunks": len(chunks),
        "message": "PDF uploaded and processed successfully"
    }
