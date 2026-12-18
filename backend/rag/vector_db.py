import os
from pathlib import Path

import chromadb

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def _resolve_chroma_path():
    configured = os.getenv("CHROMA_PATH")

    # Local development: unchanged default unless CHROMA_PATH is set.
    if not os.getenv("RENDER"):
        return Path(configured) if configured else BASE_DIR / "chromadb"

    # Render: the path must be explicit and absolute.
    if not configured:
        raise RuntimeError(
            "CHROMA_PATH must be set on Render and point to a persistent disk."
        )

    path = Path(configured)

    if not path.is_absolute():
        raise RuntimeError("CHROMA_PATH must be an absolute path on Render.")

    # Emergency override, in case the mount check misreports on a correct setup.
    if os.getenv("CHROMA_SKIP_MOUNT_CHECK", "").lower() == "true":
        print(
            "WARNING: CHROMA_SKIP_MOUNT_CHECK is enabled. "
            f"{path} is NOT verified to be on a persistent disk; "
            "data may be lost on redeploy."
        )
        return path

    # The path itself or one of its parents must be a mounted volume
    # (the filesystem root does not count).
    on_mounted_disk = any(
        os.path.ismount(str(candidate))
        for candidate in [path, *path.parents]
        if str(candidate) != candidate.anchor
    )

    if not on_mounted_disk:
        raise RuntimeError(
            f"CHROMA_PATH ({path}) is not inside a mounted persistent disk. "
            "Check that the Render disk is attached and that CHROMA_PATH "
            "starts with its mount path."
        )

    return path


DB_PATH = _resolve_chroma_path()

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="study_collection"
)

print(f"ChromaDB path: {DB_PATH} ({collection.count()} stored chunks)")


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
