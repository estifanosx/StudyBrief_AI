import pytest

from backend.rag.text_splitter import text_extracter


def test_text_splitter_creates_chunks():
    text = "one two three four five"

    result = text_extracter(text, chunk_size=3, overlap=1)

    assert result == [
        "one two three",
        "three four five"
    ]


def test_text_splitter_empty_text():
    assert text_extracter("") == []


def test_text_splitter_whitespace():
    assert text_extracter("   \n  ") == []


def test_text_splitter_short_text():
    assert text_extracter("one two", 5, 1) == ["one two"]


def test_text_splitter_no_overlap():
    assert text_extracter("one two three four", 2, 0) == [
        "one two",
        "three four"
    ]


def test_text_splitter_rejects_zero_chunk_size():
    with pytest.raises(ValueError):
        text_extracter("hello", 0, 0)


def test_text_splitter_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        text_extracter("hello", 3, 3)


def test_text_splitter_rejects_negative_overlap():
    with pytest.raises(ValueError):
        text_extracter("hello", 3, -1)


def test_text_splitter_rejects_non_string_text():
    with pytest.raises(TypeError):
        text_extracter(123)


def test_text_splitter_rejects_invalid_chunk_type():
    with pytest.raises(TypeError):
        text_extracter("hello", 2.5, 0)
