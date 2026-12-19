"""Real durability tests for backend.rag.vector_db.

Each "application restart" is simulated by releasing the module's Chroma
client, clearing Chroma's in-process client cache, and re-importing the
module so it opens the same directory from scratch.

Everything runs in pytest's tmp_path. The real ./chromadb folder is never
opened, written or deleted.
"""
import importlib
import shutil
import sys
import types

import pytest
from chromadb.api.shared_system_client import SharedSystemClient
from sqlalchemy import create_engine

MODULE = "backend.rag.vector_db"

ENV_KEYS = (
    "RENDER",
    "CHROMA_PATH",
    "CHROMA_PERSISTENCE",
    "CHROMA_SKIP_MOUNT_CHECK",
)


def _release(module):
    """Close the module's Chroma client so the directory is fully released."""
    if module is not None:
        try:
            module.client._system.stop()
        except Exception:
            pass
    SharedSystemClient.clear_system_cache()
    sys.modules.pop(MODULE, None)


@pytest.fixture
def boot(monkeypatch, tmp_path):
    """Return boot(**env) -> freshly imported vector_db using tmp_path only."""
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)

    state = {"module": None}
    chroma_dir = tmp_path / "chroma"

    def _boot(**env):
        _release(state["module"])
        monkeypatch.setenv("CHROMA_PATH", str(chroma_dir))
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        module = importlib.import_module(MODULE)
        # Safety net: never operate on the developer's real data.
        assert module.DB_PATH == chroma_dir
        assert module.DB_PATH != module.BASE_DIR / "chromadb"
        state["module"] = module
        return module

    _boot.chroma_dir = chroma_dir
    yield _boot
    _release(state["module"])


def _seed(module):
    module.store_chunks(
        chunks=["alice bio chunk 1", "alice bio chunk 2", "bob bio chunk"],
        embeddings=[[1.0, 0.0, 0.0], [0.9, 0.1, 0.0], [0.0, 1.0, 0.0]],
        metadatas=[
            {"filename": "bio.pdf", "user_id": 1},
            {"filename": "bio.pdf", "user_id": 1},
            {"filename": "bio.pdf", "user_id": 2},
        ],
        ids=["a1", "a2", "b1"],
    )


def _ids(module, where=None):
    return sorted(module.collection.get(where=where)["ids"])


# ---------------------------------------------------------------- disk mode


def test_data_survives_restart(boot):
    first = boot()
    _seed(first)
    assert first.collection.count() == 3

    second = boot()  # new process-equivalent, same directory

    assert second.collection.count() == 3
    got = second.collection.get(
        ids=["a1"], include=["documents", "metadatas", "embeddings"]
    )
    assert got["documents"] == ["alice bio chunk 1"]
    assert got["metadatas"] == [{"filename": "bio.pdf", "user_id": 1}]
    assert [round(float(x), 4) for x in got["embeddings"][0]] == [1.0, 0.0, 0.0]


def test_user_filter_works_after_restart(boot):
    _seed(boot())
    module = boot()

    assert _ids(module, {"user_id": 1}) == ["a1", "a2"]
    assert _ids(module, {"user_id": 2}) == ["b1"]
    assert _ids(module, {"user_id": 999}) == []

    hits = module.collection.query(
        query_embeddings=[[1.0, 0.0, 0.0]],
        n_results=3,
        where={"user_id": 2},
    )
    assert hits["ids"][0] == ["b1"]  # user 1's closer chunks never leak


def test_delete_document_persists_across_restart(boot):
    _seed(boot())
    module = boot()

    module.delete_document("bio.pdf", 1)
    assert _ids(module) == ["b1"]

    after = boot()
    assert _ids(after) == ["b1"]
    assert _ids(after, {"user_id": 1}) == []


def test_upsert_same_ids_does_not_duplicate_after_restart(boot):
    _seed(boot())
    module = boot()
    _seed(module)  # re-upload of the same document

    assert boot().collection.count() == 3


def test_tests_never_touch_real_chroma_folder(boot):
    module = boot()
    assert str(module.DB_PATH).startswith(str(boot.chroma_dir.parent))


# ------------------------------------------------------------ database mode


@pytest.fixture
def boot_db(boot, monkeypatch, tmp_path):
    """Database persistence mode against a temporary SQLite database."""
    engine = create_engine(f"sqlite:///{tmp_path / 'chunks.sqlite'}")
    fake = types.ModuleType("backend.auth.database")
    fake.engine = engine
    monkeypatch.setitem(sys.modules, "backend.auth.database", fake)

    def _boot_db():
        return boot(CHROMA_PERSISTENCE="database")

    _boot_db.chroma_dir = boot.chroma_dir
    yield _boot_db
    engine.dispose()


def test_database_mode_rebuilds_index_after_redeploy(boot_db):
    _seed(boot_db())

    # Simulate a Render redeploy: the local index disk is gone.
    module = boot_db()
    _release(module)
    shutil.rmtree(boot_db.chroma_dir)

    restored = boot_db()

    assert restored.collection.count() == 3
    assert _ids(restored, {"user_id": 1}) == ["a1", "a2"]
    assert _ids(restored, {"user_id": 2}) == ["b1"]


def test_database_mode_delete_survives_redeploy(boot_db):
    module = boot_db()
    _seed(module)
    module.delete_document("bio.pdf", 1)

    _release(module)
    shutil.rmtree(boot_db.chroma_dir)

    restored = boot_db()
    assert _ids(restored) == ["b1"]
