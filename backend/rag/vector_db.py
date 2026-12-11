
import chromadb
from pathlib import Path

# Get the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent


DB_PATH = BASE_DIR / "chromadb"


client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="study_collection"
)

def store_chunks(chunks, embeddings, metadatas, ids):

    
    if not (
        len(chunks) == len(embeddings) == len(metadatas) == len(ids)
    ):
        raise ValueError(
            "Chunks, embeddings, metadatas, and IDs must have the same length."
        )

    if not chunks:
        raise ValueError("No chunks provided.")

   
    collection.add(
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )

    print(f"Successfully stored {len(chunks)} chunks.")
