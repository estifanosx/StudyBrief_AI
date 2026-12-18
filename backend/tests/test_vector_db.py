from backend.rag.pdf_reader import extract_text_from_pdf
from backend.rag.text_splitter import text_extracter
from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import store_chunks
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

pdf_path = BASE_DIR / "uploads" / "database_system.pdf"
pages = extract_text_from_pdf(pdf_path)

print("Pages extracted:", len(pages))
chunks = []
metadatas = []
ids = []
for page in pages:
    page_chunks = text_extracter(page["text"])

    for chunk in page_chunks:
        chunks.append(chunk)
        metadatas.append({
            "page_number": page["page_number"]
        })
        ids.append(f"chunk_{len(ids)}")

embeddings = generate_embedding(chunks)

print("Total chunks:", len(chunks))
print("Total embeddings:", len(embeddings))
print("Embedding dimensions:", len(embeddings[0]) if embeddings else 0)

store_chunks(chunks, embeddings, metadatas, ids)

