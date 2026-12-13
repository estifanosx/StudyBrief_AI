
from pathlib import Path
from uuid import uuid4

from backend.rag.pdf_reader import extract_text_from_pdf
from backend.rag.text_splitter import text_extracter
from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import store_chunks


def upload_pdf(file_path):
    file_path = Path(file_path)

   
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
                "page_number": page_number
            })

            ids.append(str(uuid4()))

    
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
