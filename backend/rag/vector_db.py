
import chromadb
from pathlib import Path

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
        raise ValueError("All input lists must have the same length.")

    if not chunks:
        raise ValueError("No chunks provided.")

    collection.upsert(
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )

    print(f"Successfully stored {len(chunks)} chunks.")


def inspect_collection():

    results = collection.get(
        include=["documents", "metadatas"]
    )

    print("TOTAL STORED CHUNKS:", len(results["ids"]))

    for i, document in enumerate(results["documents"]):
        print(f"\nID: {results['ids'][i]}")
        print(f"DOCUMENT: {document}")
        print(f"METADATA: {results['metadatas'][i]}")


def delete_document(filename, user_id):

    collection.delete(
        where={
            "$and": [
                {"filename": filename},
                {"user_id": user_id}
            ]
        }
    )

    print(f"Deleted records for {filename}, user {user_id}")
