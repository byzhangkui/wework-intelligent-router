"""
Test configuration and fixtures.

Uses SQLite in-memory database for testing to avoid MySQL dependency.
"""

import os
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# Set test environment before importing app modules
os.environ["APP_ENV"] = "test"
os.environ["APP_DEBUG"] = "false"
os.environ["WEWORK_CORP_ID"] = "test_corp"
os.environ["WEWORK_TOKEN"] = "test_token"
os.environ["WEWORK_ENCODING_AES_KEY"] = "dGVzdGtleXRlc3RrZXl0ZXN0a2V5dGVzdGtleXRlcw"
os.environ["WEWORK_SECRET"] = "test_secret"

from app.database import Base, get_db
# Explicitly import models to register them with Base.metadata
from app.models import RoutingRule, Staff, CustomerStaffRelation, MessageLog  # noqa: F401
from app.main import app

# Use SQLite in-memory with StaticPool to share across connections
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


# Enable foreign key support for SQLite
@event.listens_for(test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database override."""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
