import importlib
import os
import sys
from pathlib import Path

import pytest

MODULE = "backend.rag.vector_db"


class FakeCollection:
    def count(self):
        return 0


class FakeClient:
    """Stands in for chromadb.PersistentClient so no real database is opened."""

    def __init__(self, path):
        self.path = path

    def get_or_create_collection(self, name):
        return FakeCollection()


@pytest.fixture
def load(monkeypatch):
    for key in ("RENDER", "CHROMA_PATH", "CHROMA_SKIP_MOUNT_CHECK"):
        monkeypatch.delenv(key, raising=False)

    monkeypatch.setattr("chromadb.PersistentClient", FakeClient)
    sys.modules.pop(MODULE, None)

    def _load(**env):
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        sys.modules.pop(MODULE, None)
        return importlib.import_module(MODULE)

    yield _load
    sys.modules.pop(MODULE, None)


def test_local_default_path(load):
    module = load()
    assert module.DB_PATH == module.BASE_DIR / "chromadb"


def test_local_custom_path(load, tmp_path):
    module = load(CHROMA_PATH=str(tmp_path / "custom"))
    assert module.DB_PATH == tmp_path / "custom"


def test_render_requires_chroma_path(load):
    with pytest.raises(RuntimeError, match="must be set"):
        load(RENDER="true")


def test_render_rejects_relative_path(load):
    with pytest.raises(RuntimeError, match="absolute"):
        load(RENDER="true", CHROMA_PATH="chromadb")


def test_render_rejects_unmounted_path(load, tmp_path, monkeypatch):
    monkeypatch.setattr(os.path, "ismount", lambda p: False)
    with pytest.raises(RuntimeError, match="not inside a mounted"):
        load(RENDER="true", CHROMA_PATH=str(tmp_path / "data" / "chroma"))


def test_render_accepts_mounted_parent(load, tmp_path, monkeypatch):
    mount = str(tmp_path / "data")
    monkeypatch.setattr(os.path, "ismount", lambda p: p == mount)
    module = load(RENDER="true", CHROMA_PATH=str(tmp_path / "data" / "chroma"))
    assert module.DB_PATH == tmp_path / "data" / "chroma"


def test_render_does_not_accept_filesystem_root_as_mount(load, tmp_path, monkeypatch):
    root = tmp_path.anchor
    monkeypatch.setattr(os.path, "ismount", lambda p: p == root)
    with pytest.raises(RuntimeError, match="not inside a mounted"):
        load(RENDER="true", CHROMA_PATH=str(tmp_path / "data" / "chroma"))


def test_skip_mount_check_override_warns(load, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(os.path, "ismount", lambda p: False)
    module = load(
        RENDER="true",
        CHROMA_PATH=str(tmp_path / "data" / "chroma"),
        CHROMA_SKIP_MOUNT_CHECK="true",
    )
    assert module.DB_PATH == tmp_path / "data" / "chroma"
    assert "WARNING" in capsys.readouterr().out


def test_skip_mount_check_still_requires_path(load):
    with pytest.raises(RuntimeError, match="must be set"):
        load(RENDER="true", CHROMA_SKIP_MOUNT_CHECK="true")
