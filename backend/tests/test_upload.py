
import pytest

from backend.rag import upload_pipeline


TEST_USER_ID = 1


@pytest.fixture
def mocked_pipeline(monkeypatch, tmp_path):
    calls = []

    def fake_extract_text_from_pdf(file_path):
        calls.append("extract")

        return [
            {
                "page_number": 1,
                "text": "Database systems introduction",
            },
            {
                "page_number": 2,
                "text": "Database normalization",
            },
        ]

    def fake_generate_embedding(chunks):
        calls.append(("embed", chunks))
        return [[0.1, 0.2], [0.3, 0.4]]

    def fake_replace_document(
        filename,
        user_id,
        chunks,
        embeddings,
        metadatas,
        ids,
    ):
        calls.append((
            "replace",
            filename,
            user_id,
            chunks,
            embeddings,
            metadatas,
            ids,
        ))

    monkeypatch.setattr(
        upload_pipeline,
        "extract_text_from_pdf",
        fake_extract_text_from_pdf,
    )

    monkeypatch.setattr(
        upload_pipeline,
        "generate_embedding",
        fake_generate_embedding,
    )

    monkeypatch.setattr(
        upload_pipeline,
        "replace_document",
        fake_replace_document,
    )

    pdf_path = tmp_path / "database.pdf"
    pdf_path.write_bytes(b"%PDF-test")

    return pdf_path, calls


def test_upload_pdf_success(mocked_pipeline):
    pdf_path, calls = mocked_pipeline

    result = upload_pipeline.upload_pdf(
        pdf_path,
        TEST_USER_ID,
    )

    expected_chunks = [
        "Database systems introduction",
        "Database normalization",
    ]

    assert result == {
        "filename": "database.pdf",
        "pages": 2,
        "chunks": 2,
        "message": "PDF uploaded and processed successfully",
    }

    assert calls[0] == "extract"

    assert ("embed", expected_chunks) in calls

    replace_call = next(
        call for call in calls
        if call[0] == "replace"
    )

    assert replace_call[1] == "database.pdf"
    assert replace_call[2] == TEST_USER_ID
    assert replace_call[3] == expected_chunks

    assert replace_call[4] == [
        [0.1, 0.2],
        [0.3, 0.4],
    ]

    assert replace_call[5] == [
        {
            "filename": "database.pdf",
            "page_number": 1,
            "user_id": TEST_USER_ID,
        },
        {
            "filename": "database.pdf",
            "page_number": 2,
            "user_id": TEST_USER_ID,
        },
    ]

    assert len(replace_call[6]) == 2
    assert len(set(replace_call[6])) == 2


def test_empty_pdf_raises_error_without_embedding_or_replacing(
    mocked_pipeline,
    monkeypatch,
):
    pdf_path, calls = mocked_pipeline

    monkeypatch.setattr(
        upload_pipeline,
        "extract_text_from_pdf",
        lambda file_path: [
            {"page_number": 1, "text": ""},
            {"page_number": 2, "text": "   "},
        ],
    )

    with pytest.raises(
        upload_pipeline.EmptyDocumentError,
        match="No readable text found",
    ):
        upload_pipeline.upload_pdf(
            pdf_path,
            TEST_USER_ID,
        )

    assert not any(
        isinstance(call, tuple) and call[0] == "embed"
        for call in calls
    )

    assert not any(
        isinstance(call, tuple) and call[0] == "replace"
        for call in calls
    )


def test_embedding_failure_does_not_replace_existing_document(
    mocked_pipeline,
    monkeypatch,
):
    pdf_path, calls = mocked_pipeline

    def fail_embedding(chunks):
        raise RuntimeError("Embedding service unavailable")

    monkeypatch.setattr(
        upload_pipeline,
        "generate_embedding",
        fail_embedding,
    )

    with pytest.raises(
        RuntimeError,
        match="Embedding service unavailable",
    ):
        upload_pipeline.upload_pdf(
            pdf_path,
            TEST_USER_ID,
        )

    assert not any(
        isinstance(call, tuple) and call[0] == "replace"
        for call in calls
    )


def test_storage_failure_does_not_delete_existing_document(
    mocked_pipeline,
    monkeypatch,
):
    pdf_path, calls = mocked_pipeline

    def fail_replacement(
        filename,
        user_id,
        chunks,
        embeddings,
        metadatas,
        ids,
    ):
        calls.append(("replace_failed",))
        raise RuntimeError("Storage unavailable")

    monkeypatch.setattr(
        upload_pipeline,
        "replace_document",
        fail_replacement,
    )

    with pytest.raises(
        RuntimeError,
        match="Storage unavailable",
    ):
        upload_pipeline.upload_pdf(
            pdf_path,
            TEST_USER_ID,
        )

    assert ("replace_failed",) in calls
