import pytest

from backend.rag.prompt_builder import build_prompt


def test_prompt_contains_question():
    result = build_prompt("What is AI?", ["AI means Artificial Intelligence."])

    assert "What is AI?" in result


def test_prompt_contains_retrieved_context():
    result = build_prompt("What is AI?", ["AI means Artificial Intelligence."])

    assert "[1] AI means Artificial Intelligence." in result


def test_prompt_numbers_multiple_chunks():
    result = build_prompt(
        "What is AI?",
        ["First chunk.", "Second chunk."]
    )

    assert "[1] First chunk." in result
    assert "[2] Second chunk." in result


def test_prompt_supports_custom_language():
    result = build_prompt("What is AI?", ["AI is technology."], "Amharic")

    assert "Amharic" in result


def test_prompt_handles_empty_chunks():
    result = build_prompt("What is AI?", [])

    assert "No relevant context was retrieved." in result


def test_prompt_ignores_empty_chunks():
    result = build_prompt("What is AI?", ["", "   ", "AI is technology."])

    assert "[1] AI is technology." in result


def test_prompt_rejects_empty_question():
    with pytest.raises(ValueError):
        build_prompt("", ["Some context"])


def test_prompt_rejects_invalid_chunks():
    with pytest.raises(TypeError):
        build_prompt("What is AI?", "not a list")


def test_prompt_rejects_non_string_chunk():
    with pytest.raises(TypeError):
        build_prompt("What is AI?", ["Valid chunk", 123])


def test_prompt_rejects_empty_language():
    with pytest.raises(ValueError):
        build_prompt("What is AI?", ["Context"], "")
