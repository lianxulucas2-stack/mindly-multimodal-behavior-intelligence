"""Test fixtures: build a throwaway seeded database once per session."""

import os
import tempfile

# Point the app at an isolated DB before any app module imports config.
_TMP = tempfile.mkdtemp(prefix="mindly_test_")
os.environ["MINDLY_DB_PATH"] = os.path.join(_TMP, "test.db")
os.environ["MINDLY_DATA_DIR"] = _TMP
os.environ["MINDLY_AUTO_SEED"] = "false"

import pytest  # noqa: E402

from app.db.database import SessionLocal  # noqa: E402
from app.db.seed import regenerate  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def seeded_db():
    regenerate()
    yield


@pytest.fixture()
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
