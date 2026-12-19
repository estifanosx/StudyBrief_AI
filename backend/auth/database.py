
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from dotenv import load_dotenv

load_dotenv()

DEFAULT_SQLITE_URL = "sqlite:///./studybrief.db"

# Render sets RENDER automatically.
IS_RENDER = bool(os.getenv("RENDER"))

# An empty or whitespace-only DATABASE_URL counts as "not set".
_raw_database_url = os.getenv("DATABASE_URL", "").strip()


def _check_production_config(url: str) -> None:
    """Refuse to start on Render with an unsafe database setup.

    The messages deliberately never include the URL, because it contains
    the database password.
    """
    if not url:
        raise RuntimeError(
            "DATABASE_URL must be set when running on Render. "
            "Add your PostgreSQL connection string to the service's "
            "environment variables."
        )

    if not url.startswith(("postgres://", "postgresql://", "postgresql+")):
        raise RuntimeError(
            "Running on Render requires a PostgreSQL DATABASE_URL. "
            "SQLite and other databases are not allowed in production."
        )

    if os.getenv("SHOWCASE_MODE", "false").strip().lower() == "true":
        raise RuntimeError(
            "SHOWCASE_MODE must not be enabled on Render. "
            "Remove it from the environment variables."
        )


if IS_RENDER:
    _check_production_config(_raw_database_url)

DATABASE_URL = _raw_database_url or DEFAULT_SQLITE_URL

# Normalize PostgreSQL URLs for the psycopg v3 driver.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )

# SQLite needs a special connection argument; PostgreSQL does not.
connect_args = (
    {"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

# pool_pre_ping checks connections before using them.
# pool_recycle refreshes connections after 300 seconds.
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300
)

# Only the backend name is printed, never the URL.
print(f"Database backend: {engine.dialect.name}", flush=True)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
