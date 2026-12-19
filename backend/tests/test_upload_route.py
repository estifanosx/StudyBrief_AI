
import importlib
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


ROUTE = "backend.routes.upload"

STUBBED = (
    "backend.rag.upload_pipeline",
    "backend.auth.dependencies",
    "backend.auth.model",
)

PDF = b"%PDF-1.4\n%fake test content\n"


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Load the upload route with its heavy dependencies replaced by fakes."""

    saved = {
        name: sys.modules.get(name)
        for name in (*STUBBED, ROUTE)
    }

    calls = []

    class FakeEmptyDocumentError(ValueError):
        pass

    def fake_upload_pdf(file_path, user_id):
        file_path = Path(file_path)

        calls.append({
            "path": file_path,
            "user_id": user_id,
            "existed": file_path.exists(),
            "content": file_path.read_bytes() if file_path.exists() else None,
        })

        if file_path.name == "boom.pdf":
            raise RuntimeError("processing failed")

        if file_path.name == "empty.pdf":
            raise FakeEmptyDocumentError("No readable text found in this PDF.")

        return {
            "filename": file_path.name,
            "pages": 1,
            "chunks": 2,
        }

    pipeline = types.ModuleType(STUBBED[0])
    pipeline.upload_pdf = fake_upload_pdf
    pipeline.EmptyDocumentError = FakeEmptyDocumentError

    dependencies = types.ModuleType(STUBBED[1])
    dependencies.get_current_user = lambda: SimpleNamespace(id=1)

    model = types.ModuleType(STUBBED[2])
    model.User = type("User", (), {})

    sys.modules[STUBBED[0]] = pipeline
    sys.modules[STUBBED[1]] = dependencies
    sys.modules[STUBBED[2]] = model

    sys.modules.pop(ROUTE, None)

    route = importlib.import_module(ROUTE)

    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    monkeypatch.setattr(route, "UPLOAD_DIR", upload_dir)

    app = FastAPI()
    app.include_router(route.router)

    current = {"id": 1}

    app.dependency_overrides[dependencies.get_current_user] = (
        lambda: SimpleNamespace(id=current["id"])
    )

    client = TestClient(app, raise_server_exceptions=False)

    yield SimpleNamespace(
        client=client,
        route=route,
        calls=calls,
        upload_dir=upload_dir,
        current=current,
    )

    client.close()

    for name, module in saved.items():
        if module is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = module


def post(client, name="notes.pdf", content=PDF):
    return client.post(
        "/upload",
        files={"file": (name, content, "application/pdf")},
    )


def leftovers(upload_dir):
    return [
        path
        for path in upload_dir.rglob("*")
        if path.is_file()
    ]


def test_success_response_unchanged_and_filename_preserved(env):
    response = post(env.client)

    assert response.status_code == 200

    body = response.json()

    assert set(body) == {"filename", "message", "result"}
    assert body["filename"] == "notes.pdf"
    assert body["message"] == "PDF uploaded and processed successfully"

    assert env.calls[0]["path"].name == "notes.pdf"
    assert env.calls[0]["user_id"] == 1


def test_file_exists_during_processing_and_is_deleted_after(env):
    post(env.client)

    assert env.calls[0]["existed"] is True
    assert env.calls[0]["content"] == PDF

    assert leftovers(env.upload_dir) == []
    assert list(env.upload_dir.rglob("notes.pdf")) == []


def test_file_deleted_even_when_processing_fails(env):
    response = post(env.client, name="boom.pdf")

    assert response.status_code == 500
    assert leftovers(env.upload_dir) == []


def test_empty_document_returns_422_and_cleans_temporary_file(env):
    response = post(env.client, name="empty.pdf")

    assert response.status_code == 422
    assert "No readable text" in response.json()["detail"]
    assert leftovers(env.upload_dir) == []


def test_same_filename_from_two_users_uses_separate_folders(env):
    post(env.client)

    env.current["id"] = 2

    post(env.client)

    first = env.calls[0]["path"]
    second = env.calls[1]["path"]

    assert first != second
    assert first.parent != second.parent

    assert "1" in first.parts
    assert "2" in second.parts


def test_rejects_non_pdf_extension(env):
    response = post(env.client, name="notes.txt")

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are allowed"

    assert env.calls == []


def test_rejects_fake_pdf_content(env):
    response = post(env.client, content=b"not a pdf")

    assert response.status_code == 400
    assert response.json()["detail"] == "The file is not a valid PDF."

    assert env.calls == []


def test_rejects_oversized_file(env, monkeypatch):
    monkeypatch.setattr(env.route, "MAX_UPLOAD_BYTES", 10)

    response = post(env.client, content=PDF)

    assert response.status_code == 413
    assert env.calls == []
    assert leftovers(env.upload_dir) == []


def test_path_traversal_in_filename_is_neutralised(env):
    response = post(env.client, name="../../evil.pdf")

    assert response.status_code == 200
    assert response.json()["filename"] == "evil.pdf"

    assert env.calls[0]["path"].is_relative_to(env.upload_dir)
