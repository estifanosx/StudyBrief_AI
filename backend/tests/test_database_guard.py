import importlib
import sys

import pytest

MODULE = "backend.auth.database"
PG_URL = "postgresql://user:s3cretpass@db.example.com:5432/postgres"


@pytest.fixture
def load(monkeypatch):
    # Never read the real .env file during these tests.
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)

    for key in ("RENDER", "DATABASE_URL", "SHOWCASE_MODE"):
        monkeypatch.delenv(key, raising=False)

    sys.modules.pop(MODULE, None)

    def _load(**env):
        for key, value in env.items():
            monkeypatch.setenv(key, value)
        sys.modules.pop(MODULE, None)
        return importlib.import_module(MODULE)

    yield _load
    sys.modules.pop(MODULE, None)


def test_local_default_is_sqlite(load):
    module = load()
    assert module.DATABASE_URL == "sqlite:///./studybrief.db"


def test_local_sqlite_showcase_still_allowed(load):
    module = load(DATABASE_URL="sqlite:///./studybrief_demo.db", SHOWCASE_MODE="true")
    assert module.DATABASE_URL.startswith("sqlite")


def test_postgres_url_is_normalised_for_psycopg(load):
    module = load(DATABASE_URL=PG_URL)
    assert module.DATABASE_URL.startswith("postgresql+psycopg://")


def test_legacy_postgres_scheme_is_normalised(load):
    module = load(DATABASE_URL=PG_URL.replace("postgresql://", "postgres://", 1))
    assert module.DATABASE_URL.startswith("postgresql+psycopg://")


def test_render_requires_database_url(load):
    with pytest.raises(RuntimeError, match="DATABASE_URL must be set"):
        load(RENDER="true")


def test_render_rejects_sqlite(load):
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        load(RENDER="true", DATABASE_URL="sqlite:///./studybrief_demo.db")


def test_render_rejects_showcase_mode_even_with_postgres(load):
    with pytest.raises(RuntimeError, match="SHOWCASE_MODE"):
        load(RENDER="true", DATABASE_URL=PG_URL, SHOWCASE_MODE="true")


def test_render_accepts_postgres(load):
    module = load(RENDER="true", DATABASE_URL=PG_URL)
    assert module.engine.dialect.name == "postgresql"


def test_errors_never_contain_the_password(load):
    with pytest.raises(RuntimeError) as error:
        load(RENDER="true", DATABASE_URL="sqlite:///./x.db", SHOWCASE_MODE="true")
    assert "s3cretpass" not in str(error.value)


def test_startup_log_never_contains_the_password(load, capsys):
    load(DATABASE_URL=PG_URL)
    output = capsys.readouterr().out
    assert "s3cretpass" not in output
    assert "Database backend: postgresql" in output
