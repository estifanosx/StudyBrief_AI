from unittest.mock import patch

from backend.rag.answer_pipline import answer_question


TEST_USER_ID = 1


@patch("backend.rag.answer_pipline.generate_answer")
@patch("backend.rag.answer_pipline.retrieve_chunks")
def test_answer_question_returns_response(mock_retrieve, mock_generate):
    mock_retrieve.return_value = [
        "A database is an organized collection of data."
    ]

    mock_generate.return_value = (
        "A database is an organized collection of data."
    )

    answer = answer_question("What is a database?", TEST_USER_ID)

    assert isinstance(answer, str)
    assert len(answer.strip()) > 0

    mock_retrieve.assert_called_once_with(
        "What is a database?",
        TEST_USER_ID
    )
    mock_generate.assert_called_once()
