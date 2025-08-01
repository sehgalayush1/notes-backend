"""
Test configuration and shared fixtures.

This module provides pytest fixtures for database sessions, test clients,
and common test data that can be shared across all test modules.
"""
import pytest
import tempfile
import os
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient
from fastapi import FastAPI

from app.db.base import Base
from app.db.session import get_db
from app.models.note import Note
from app.models.notebook import Notebook


@pytest.fixture(scope="function")
def test_db() -> Generator[Session, None, None]:
    """
    Create a test database session with PostgreSQL test database.
    Each test gets a fresh database session that's automatically rolled back.
    """
    # Use PostgreSQL test database
    TEST_DATABASE_URL = "postgresql://notes_user:notes_password@localhost:5432/notes_test"
    
    # Create engine for test database
    engine = create_engine(TEST_DATABASE_URL)
    
    # Import models to ensure they're registered with Base
    from app.models.note import Note
    from app.models.notebook import Notebook
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
        # Clean up after test by rolling back any changes
        session.rollback()
    finally:
        # Clean up all data after each test using SQLAlchemy models
        session.query(Note).delete()
        session.query(Notebook).delete()
        session.commit()
        session.close()


@pytest.fixture(scope="function")
def client(test_db: Session):
    """
    Create a test client with dependency override for database session.
    """
    def override_get_db() -> Session:
        return test_db
    
    # Create a new FastAPI app for testing without the problematic lifespan
    from app.api.v1.api import api_router
    from app.core.config import settings
    
    test_app = FastAPI(
        title=settings.PROJECT_NAME,
        openapi_url="/openapi.json"
    )
    
    @test_app.get("/")
    async def root():
        return {"message": f"Welcome to {settings.PROJECT_NAME}"}
    
    test_app.include_router(api_router, prefix="/api/v1")
    test_app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(test_app) as test_client:
        yield test_client
    
    # Clean up dependency overrides
    test_app.dependency_overrides.clear()


@pytest.fixture
def sample_notebook_with_notes(test_db: Session) -> Notebook:
    """
    Create a sample notebook with notes for testing.
    """
    notebook = Notebook(name="Test Notebook with Notes")
    test_db.add(notebook)
    test_db.commit()
    test_db.refresh(notebook)
    
    # Add notes to the notebook
    note1 = Note(
        title="First Note",
        content="First note content",
        notebook_id=notebook.id
    )
    note2 = Note(
        title="Second Note",
        content="Second note content",
        notebook_id=notebook.id
    )
    
    test_db.add_all([note1, note2])
    test_db.commit()
    test_db.refresh(note1)
    test_db.refresh(note2)
    
    return notebook


@pytest.fixture
def sample_notebook(test_db: Session) -> Notebook:
    """
    Create a sample notebook for testing.
    """
    notebook = Notebook(name="Test Notebook")
    test_db.add(notebook)
    test_db.commit()
    test_db.refresh(notebook)
    return notebook


@pytest.fixture
def sample_note(test_db: Session) -> Note:
    """
    Create a sample quick note (not associated with any notebook) for testing.
    """
    note = Note(
        title="Test Note",
        content="This is a test note content",
        notebook_id=None
    )
    test_db.add(note)
    test_db.commit()
    test_db.refresh(note)
    return note


@pytest.fixture
def sample_note_in_notebook(test_db: Session, sample_notebook: Notebook) -> Note:
    """
    Create a sample note associated with a notebook for testing.
    """
    note = Note(
        title="Note in Notebook",
        content="This note belongs to a notebook",
        notebook_id=sample_notebook.id
    )
    test_db.add(note)
    test_db.commit()
    test_db.refresh(note)
    return note


@pytest.fixture
def multiple_notes(test_db: Session, sample_notebook: Notebook) -> list[Note]:
    """
    Create multiple notes for pagination and sorting tests.
    """
    notes = [
        Note(title="First Note", content="Content 1", notebook_id=None),
        Note(title="Second Note", content="Content 2", notebook_id=sample_notebook.id),
        Note(title="Third Note", content="Content 3", notebook_id=None),
        Note(title="Fourth Note", content="Content 4", notebook_id=sample_notebook.id),
    ]
    
    for note in notes:
        test_db.add(note)
    
    test_db.commit()
    
    for note in notes:
        test_db.refresh(note)
    
    return notes


@pytest.fixture
def multiple_notebooks(test_db: Session) -> list[Notebook]:
    """
    Create multiple notebooks for testing.
    """
    notebooks = [
        Notebook(name="Work Notes"),
        Notebook(name="Personal Notes"),
        Notebook(name="Study Notes"),
    ]
    
    for notebook in notebooks:
        test_db.add(notebook)
    
    test_db.commit()
    
    for notebook in notebooks:
        test_db.refresh(notebook)
    
    return notebooks