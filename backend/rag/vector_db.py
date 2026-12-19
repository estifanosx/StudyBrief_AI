
import os
import tempfile
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from sqlalchemy import (
    JSON,
    Column,
    MetaData,
    Table,
    Text,
    and_,
    delete,
    func,
    insert,
    select,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

COLLECTION_NAME = "study_collection"
RESTORE_BATCH_SIZE = 500
WRITE_BATCH_SIZE = 500


def _persistence_mode():
    mode = (
        os.getenv("CHROMA_PERSISTENCE", "disk").strip().lower()
        or "disk"
    )

    if mode not in ("disk", "database"):
        raise RuntimeError(
            "CHROMA_PERSISTENCE must be 'disk' or 'database'."
        )

    return mode


def _resolve_chroma_path():
    configured = os.getenv("CHROMA_PATH")

    if not os.getenv("RENDER"):
        return Path(configured) if configured else BASE_DIR / "chromadb"

    if not configured:
        raise RuntimeError(
            "CHROMA_PATH must be set on Render and point to a persistent disk."
        )

    path = Path(configured)

    if not path.is_absolute():
        raise RuntimeError(
            "CHROMA_PATH must be an absolute path on Render."
        )

    if os.getenv("CHROMA_SKIP_MOUNT_CHECK", "").lower() == "true":
        print(
            "WARNING: CHROMA_SKIP_MOUNT_CHECK is enabled. "
            "Persistent storage is not verified.",
            flush=True,
        )
        return path

    on_mounted_disk = any(
        os.path.ismount(str(candidate))
        for candidate in [path, *path.parents]
        if str(candidate) != candidate.anchor
    )

    if not on_mounted_disk:
        raise RuntimeError(
            f"CHROMA_PATH ({path}) is not inside a mounted persistent disk."
        )

    return path


def _resolve_database_mode_path():
    configured = os.getenv("CHROMA_PATH")

    path = (
        Path(configured)
        if configured
        else Path(tempfile.gettempdir()) / "studybrief_chroma"
    )

    if not path.is_absolute():
        raise RuntimeError(
            "CHROMA_PATH must be an absolute path."
        )

    return path


def _text(value):
    return None if value is None else str(value)


def _validate_chunks(chunks, embeddings, metadatas, ids):
    if not (
        len(chunks)
        == len(embeddings)
        == len(metadatas)
        == len(ids)
    ):
        raise ValueError(
            "All input lists must have the same length."
        )

    if not chunks:
        raise ValueError("No chunks provided.")

    if len(set(ids)) != len(ids):
        raise ValueError("Chunk IDs must be unique.")

    for metadata in metadatas:
        if not isinstance(metadata, dict):
            raise ValueError(
                "Each metadata item must be a dictionary."
            )


class _ChunkStore:
    """Durable SQL storage for documents and embeddings."""

    def __init__(self, engine):
        self.engine = engine
        self.metadata = MetaData()

        self.table = Table(
            "chroma_chunks",
            self.metadata,
            Column("id", Text, primary_key=True),
            Column("filename", Text, index=True),
            Column("user_id", Text, index=True),
            Column("document", Text, nullable=False),
            Column("embedding", JSON, nullable=False),
            Column("meta", JSON, nullable=False),
        )

        self.metadata.create_all(self.engine)

    def save(self, chunks, embeddings, metadatas, ids):
        _validate_chunks(chunks, embeddings, metadatas, ids)

        rows = []

        for chunk, embedding, metadata, chunk_id in zip(
            chunks, embeddings, metadatas, ids
        ):
            rows.append({
                "id": chunk_id,
                "filename": _text(metadata.get("filename")),
                "user_id": _text(metadata.get("user_id")),
                "document": chunk,
                "embedding": [float(value) for value in embedding],
                "meta": dict(metadata),
            })

        with self.engine.begin() as conn:
            for start in range(0, len(rows), WRITE_BATCH_SIZE):
                batch = rows[start:start + WRITE_BATCH_SIZE]

                batch_ids = [row["id"] for row in batch]

                conn.execute(
                    delete(self.table).where(
                        self.table.c.id.in_(batch_ids)
                    )
                )

                conn.execute(insert(self.table), batch)

    def replace_document(
        self,
        filename,
        user_id,
        chunks,
        embeddings,
        metadatas,
        ids,
    ):
        _validate_chunks(chunks, embeddings, metadatas, ids)

        rows = []

        for chunk, embedding, metadata, chunk_id in zip(
            chunks, embeddings, metadatas, ids
        ):
            if (
                metadata.get("filename") != filename
                or _text(metadata.get("user_id")) != _text(user_id)
            ):
                raise ValueError(
                    "Chunk metadata does not match document owner."
                )

            rows.append({
                "id": chunk_id,
                "filename": _text(filename),
                "user_id": _text(user_id),
                "document": chunk,
                "embedding": [float(value) for value in embedding],
                "meta": dict(metadata),
            })

        # Delete old records and insert new records atomically.
        with self.engine.begin() as conn:
            conn.execute(
                delete(self.table).where(
                    and_(
                        self.table.c.filename == _text(filename),
                        self.table.c.user_id == _text(user_id),
                    )
                )
            )

            for start in range(0, len(rows), WRITE_BATCH_SIZE):
                batch = rows[start:start + WRITE_BATCH_SIZE]
                conn.execute(insert(self.table), batch)

    def delete_ids(self, ids):
        with self.engine.begin() as conn:
            for start in range(0, len(ids), WRITE_BATCH_SIZE):
                batch = list(ids[start:start + WRITE_BATCH_SIZE])

                if batch:
                    conn.execute(
                        delete(self.table).where(
                            self.table.c.id.in_(batch)
                        )
                    )

    def delete_document(self, filename, user_id):
        with self.engine.begin() as conn:
            conn.execute(
                delete(self.table).where(
                    and_(
                        self.table.c.filename == _text(filename),
                        self.table.c.user_id == _text(user_id),
                    )
                )
            )

    def count(self):
        with self.engine.connect() as conn:
            return conn.execute(
                select(func.count()).select_from(self.table)
            ).scalar_one()

    def get_ids(self):
        ids = set()

        for rows in self.batches(RESTORE_BATCH_SIZE):
            ids.update(row.id for row in rows)

        return ids

    def batches(self, size):
        last_id = None

        while True:
            query = (
                select(self.table)
                .order_by(self.table.c.id)
                .limit(size)
            )

            if last_id is not None:
                query = query.where(
                    self.table.c.id > last_id
                )

            with self.engine.connect() as conn:
                rows = conn.execute(query).fetchall()

            if not rows:
                return

            yield rows
            last_id = rows[-1].id


def _get_collection_ids(collection):
    ids = set()
    offset = 0

    while True:
        result = collection.get(
            limit=RESTORE_BATCH_SIZE,
            offset=offset,
            include=[],
        )

        batch_ids = result["ids"]

        if not batch_ids:
            break

        ids.update(batch_ids)
        offset += len(batch_ids)

    return ids


def _restore_collection(client, store):
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    database_ids = store.get_ids()
    chroma_ids = _get_collection_ids(collection)

    if database_ids == chroma_ids:
        return collection

    print(
        "ChromaDB index is missing or has different IDs. "
        "Rebuilding from SQL...",
        flush=True,
    )

    client.delete_collection(COLLECTION_NAME)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    restored = 0

    for rows in store.batches(RESTORE_BATCH_SIZE):
        collection.upsert(
            ids=[row.id for row in rows],
            documents=[row.document for row in rows],
            embeddings=[row.embedding for row in rows],
            metadatas=[row.meta for row in rows],
        )

        restored += len(rows)

    restored_ids = _get_collection_ids(collection)

    if restored_ids != database_ids:
        raise RuntimeError(
            "ChromaDB restoration failed: restored IDs "
            "do not match SQL records."
        )

    print(
        f"Successfully restored {restored} chunks from SQL.",
        flush=True,
    )

    return collection


_MODE = _persistence_mode()

_store = None

if _MODE == "database":
    from backend.auth.database import engine as _engine

    DB_PATH = _resolve_database_mode_path()
    _store = _ChunkStore(_engine)

else:
    DB_PATH = _resolve_chroma_path()


client = chromadb.PersistentClient(path=str(DB_PATH))

if _store is not None:
    collection = _restore_collection(client, _store)
else:
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

print(
    f"ChromaDB path: {DB_PATH} "
    f"({collection.count()} stored chunks)",
    flush=True,
)


def store_chunks(chunks, embeddings, metadatas, ids):
    _validate_chunks(chunks, embeddings, metadatas, ids)

    if _store is not None:
        _store.save(chunks, embeddings, metadatas, ids)

    collection.upsert(
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids,
    )

    print(
        f"Successfully stored {len(chunks)} chunks.",
        flush=True,
    )


def replace_document(
    filename,
    user_id,
    chunks,
    embeddings,
    metadatas,
    ids,
):
    _validate_chunks(chunks, embeddings, metadatas, ids)

    for metadata in metadatas:
        if (
            metadata.get("filename") != filename
            or _text(metadata.get("user_id")) != _text(user_id)
        ):
            raise ValueError(
                "Chunk metadata does not match document owner."
            )

    # Capture the previous version's Chroma IDs.
    old_result = collection.get(
        where={
            "$and": [
                {"filename": filename},
                {"user_id": user_id},
            ]
        },
        include=[],
    )

    old_ids = set(old_result["ids"])

    if _store is not None:
        # SQL becomes authoritative through one transaction.
        _store.replace_document(
            filename,
            user_id,
            chunks,
            embeddings,
            metadatas,
            ids,
        )

        # If Chroma fails, SQL can rebuild the index on restart.
        collection.upsert(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

        obsolete_ids = old_ids - set(ids)

        if obsolete_ids:
            collection.delete(ids=list(obsolete_ids))

    else:
        # Write new records before deleting old ones.
        collection.upsert(
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids,
        )

        obsolete_ids = old_ids - set(ids)

        if obsolete_ids:
            collection.delete(ids=list(obsolete_ids))

    print(
        f"Successfully replaced {filename} for user {user_id}.",
        flush=True,
    )


def inspect_collection():
    results = collection.get(
        include=["documents", "metadatas"]
    )

    print("TOTAL STORED CHUNKS:", len(results["ids"]))

    for index, document in enumerate(results["documents"]):
        print(f"\nID: {results['ids'][index]}")
        print(f"DOCUMENT: {document}")
        print(f"METADATA: {results['metadatas'][index]}")


def delete_document(filename, user_id):
    if _store is not None:
        _store.delete_document(filename, user_id)

    collection.delete(
        where={
            "$and": [
                {"filename": filename},
                {"user_id": user_id},
            ]
        }
    )

    print(
        f"Deleted records for {filename}, user {user_id}",
        flush=True,
    )
