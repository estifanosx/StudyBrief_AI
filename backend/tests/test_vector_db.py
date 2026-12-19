from unittest.mock import patch

import pytest

from backend.rag import vector_db


def test_store_chunks_successfully(monkeypatch):
    monkeypatch.setattr(vector_db, "_store", None)

    chunks = ["Database is an organized collection of data."]
    embeddings = [[0.1, 0.2, 0.3]]
    metadatas = [{"page_number": 1, "user_id": 1}]
    ids = ["chunk_0"]

    with patch.object(vector_db.collection, "upsert") as mock_upsert:
        vector_db.store_chunks(chunks, embeddings, metadatas, ids)

    mock_upsert.assert_called_once_with(
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids,
    )


def test_store_chunks_rejects_different_list_lengths():
    with pytest.raises(ValueError, match="same length"):
        vector_db.store_chunks(
            ["chunk"],
            [],
            [{"page_number": 1}],
            ["chunk_0"],
        )


def test_store_chunks_rejects_empty_chunks():
    with pytest.raises(ValueError, match="No chunks"):
        vector_db.store_chunks([], [], [], [])
