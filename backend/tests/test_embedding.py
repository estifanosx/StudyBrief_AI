from types import SimpleNamespace
from unittest.mock import patch

from backend.rag.embedding import generate_embedding


@patch("backend.rag.embedding.client.embeddings.create")
def test_generate_embedding_returns_vectors(mock_create):
    mock_create.return_value = SimpleNamespace(
        data=[
            SimpleNamespace(embedding=[0.1, 0.2, 0.3]),
            SimpleNamespace(embedding=[0.4, 0.5, 0.6]),
        ]
    )

    result = generate_embedding(["first chunk", "second chunk"])

    assert result == [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6],
    ]
    mock_create.assert_called_once()


@patch("backend.rag.embedding.client.embeddings.create")
def test_generate_embedding_returns_empty_list(mock_create):
    result = generate_embedding([])

    assert result == []
    mock_create.assert_not_called()
