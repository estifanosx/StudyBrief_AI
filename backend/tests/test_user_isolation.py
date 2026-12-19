"""Per-user isolation tests for the RAG retrieval, upload and agent paths.

Real ChromaDB in a temporary directory; embeddings, PDF parsing, the text
splitter and the LLM are replaced by tiny deterministic fakes, so nothing
here needs API keys, models or network access.

Fake embedding: text containing "mitochondria" -> [1, 0, 0], anything else
-> [0, 0, 1]. A query about mitochondria is therefore closest to chunks
about mitochondria, which lets us prove another user's closer chunk never
leaks into your results.
"""
import importlib
import sys
import types
from pathlib import Path

import pytest
from chromadb.api.shared_system_client import SharedSystemClient

PACKAGES = (
    "backend.rag.vector_db",
    "backend.rag.upload_pipeline",
    "backend.rag.retriver",
    "backend.rag.answer_pipline",
    "backend.agent.tools",
)

ENV_KEYS = (
    "RENDER",
    "CHROMA_PATH",
    "CHROMA_PERSISTENCE",
    "CHROMA_SKIP_MOUNT_CHECK",
)

SECRET_B = "mitochondria secret of user two"
NOTES_A = "unrelated notes of user one"


def _embed(texts):
    return [
        [1.0, 0.0, 0.0] if "mitochondria" in text else [0.0, 0.0, 1.0]
        for text in texts
    ]


def _purge():
    for name in PACKAGES:
        sys.modules.pop(name, None)


def _fake(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return module


@pytest.fixture
def rag(monkeypatch, tmp_path):
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("CHROMA_PATH", str(tmp_path / "chroma"))

    prompts = []

    fakes = {
        "backend.rag.embedding": _fake(
            "backend.rag.embedding", generate_embedding=_embed
        ),
        "backend.rag.pdf_reader": _fake(
            "backend.rag.pdf_reader",
            extract_text_from_pdf=lambda path: [
                {"page_number": 1, "text": Path(path).read_text()}
            ],
        ),
        "backend.rag.text_splitter": _fake(
            "backend.rag.text_splitter", text_extracter=lambda text: [text]
        ),
        "backend.rag.prompt_builder": _fake(
            "backend.rag.prompt_builder",
            build_prompt=lambda q, chunks, lang: q + "\n" + "\n".join(chunks),
        ),
        "backend.rag.llm_answer": _fake(
            "backend.rag.llm_answer",
            generate_answer=lambda prompt: prompts.append(prompt) or "ok",
        ),
    }
    for name, module in fakes.items():
        monkeypatch.setitem(sys.modules, name, module)

    _purge()
    SharedSystemClient.clear_system_cache()

    vector_db = importlib.import_module("backend.rag.vector_db")
    ns = types.SimpleNamespace(
        vector_db=vector_db,
        upload_pipeline=importlib.import_module("backend.rag.upload_pipeline"),
        retriver=importlib.import_module("backend.rag.retriver"),
        answer_pipline=importlib.import_module("backend.rag.answer_pipline"),
        prompts=prompts,
        tmp=tmp_path,
    )
    assert vector_db.DB_PATH == tmp_path / "chroma"

    def upload(user_id, filename, text):
        folder = tmp_path / "pdfs" / str(user_id)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / filename
        path.write_text(text)
        return ns.upload_pipeline.upload_pdf(path, user_id)

    ns.upload = upload
    yield ns

    try:
        vector_db.client._system.stop()
    except Exception:
        pass
    SharedSystemClient.clear_system_cache()
    _purge()


@pytest.fixture
def two_users(rag):
    rag.upload(1, "notes.pdf", NOTES_A)
    rag.upload(2, "notes.pdf", SECRET_B)
    return rag


def test_other_users_closer_chunk_never_leaks(two_users):
    result = two_users.retriver.retrieve_chunks("mitochondria?", 1)
    assert result == [NOTES_A]
    assert SECRET_B not in result


def test_each_user_sees_only_own_chunks(two_users):
    assert two_users.retriver.retrieve_chunks("mitochondria?", 2) == [SECRET_B]


def test_user_without_documents_gets_nothing(two_users):
    assert two_users.retriver.retrieve_chunks("mitochondria?", 3) == []


def test_answer_prompt_never_contains_other_users_text(two_users):
    two_users.answer_pipline.answer_question("mitochondria?", 1)
    assert two_users.prompts
    assert all(SECRET_B not in prompt for prompt in two_users.prompts)


def test_answer_for_user_without_documents_skips_llm(two_users):
    answer = two_users.answer_pipline.answer_question("mitochondria?", 3)
    assert answer.startswith("I don't know")
    assert two_users.prompts == []


def test_same_filename_two_users_do_not_overwrite_each_other(two_users):
    coll = two_users.vector_db.collection
    assert coll.count() == 2
    assert coll.get(where={"user_id": 1})["documents"] == [NOTES_A]
    assert coll.get(where={"user_id": 2})["documents"] == [SECRET_B]


def test_reupload_replaces_only_own_copy(two_users):
    two_users.upload(1, "notes.pdf", "replacement text for user one")
    coll = two_users.vector_db.collection
    assert coll.get(where={"user_id": 1})["documents"] == [
        "replacement text for user one"
    ]
    assert coll.get(where={"user_id": 2})["documents"] == [SECRET_B]


def test_delete_document_only_affects_that_user(two_users):
    two_users.vector_db.delete_document("notes.pdf", 1)
    coll = two_users.vector_db.collection
    assert coll.get(where={"user_id": 1})["ids"] == []
    assert coll.get(where={"user_id": 2})["documents"] == [SECRET_B]


def test_agent_tool_is_bound_to_its_user_and_takes_no_user_argument(two_users):
    pytest.importorskip("langchain")
    tools = importlib.import_module("backend.agent.tools")
    tool_one = tools.create_search_documents_tool(1)
    tool_two = tools.create_search_documents_tool(2)
    assert set(tool_one.args) == {"question"}
    assert tool_one.invoke({"question": "mitochondria?"}) == [NOTES_A]
    assert tool_two.invoke({"question": "mitochondria?"}) == [SECRET_B]
