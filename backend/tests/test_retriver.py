from unittest.mock import patch

from backend.rag.retriver import retrieve_chunks


TEST_USER_ID = 1


@patch("backend.rag.retriver.collection")
@patch("backend.rag.retriver.generate_embedding")
def test_retrieve_chunks_returns_list(mock_embedding, mock_collection):
    mock_embedding.return_value = [[0.1, 0.2, 0.3]]

    mock_collection.query.return_value = {
        "documents": [["Database is an organized collection of data."]]
    }

    chunks = retrieve_chunks("What is a database?", TEST_USER_ID)

    assert isinstance(chunks, list)
    assert len(chunks) == 1
    assert isinstance(chunks[0], str)

    mock_embedding.assert_called_once()
    mock_collection.query.assert_called_once()