import os
import sys
from pathlib import Path

# Make 'backend/' the import root so 'app.*' resolves.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Configure env BEFORE importing app modules.
os.environ.setdefault("SECRET_KEY", "test-secret-key-please-ignore")
os.environ.setdefault("ADMIN_PIN", "1234")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import auth as auth_lib  # noqa: E402
from app import db as app_db  # noqa: E402
from app.deps import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Patron  # noqa: E402


@pytest.fixture
def test_engine():
    eng = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    app_db.Base.metadata.create_all(bind=eng)
    return eng


@pytest.fixture
def db_session(test_engine):
    Session = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, expire_on_commit=False)
    s = Session()
    try:
        yield s
    finally:
        s.close()


@pytest.fixture
def client(test_engine):
    Session = sessionmaker(bind=test_engine, autoflush=False, autocommit=False, expire_on_commit=False)

    def _override():
        s = Session()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db_session):
    p = Patron(id="ADMIN", name="Administrator", pin_hash=auth_lib.hash_pin("1234"), role="admin")
    db_session.add(p)
    db_session.commit()
    return p


@pytest.fixture
def patron_user(db_session):
    p = Patron(id="P0001", name="Alice", pin_hash=auth_lib.hash_pin("4242"), role="patron")
    db_session.add(p)
    db_session.commit()
    return p
