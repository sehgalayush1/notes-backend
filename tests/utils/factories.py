"""
Test data factories for creating consistent test data.

Uses factory_boy to create realistic test data for models.
"""
from datetime import datetime, timezone
from typing import Optional
import factory
from sqlalchemy.orm import Session

from app.models.note import Note
from app.models.notebook import Notebook
from app.schemas.note import NoteCreate, NoteUpdate
from app.schemas.notebook import NotebookCreate, NotebookUpdate


class NotebookFactory(factory.Factory):
    """Factory for creating Notebook test data."""
    
    class Meta:
        model = Notebook
    
    name = factory.Sequence(lambda n: f"Test Notebook {n}")
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    updated_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))


class NoteFactory(factory.Factory):
    """Factory for creating Note test data."""
    
    class Meta:
        model = Note
    
    title = factory.Sequence(lambda n: f"Test Note {n}")
    content = factory.Faker('text', max_nb_chars=500)
    notebook_id = None  # Default to quick note
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    updated_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))


class NotebookCreateFactory(factory.Factory):
    """Factory for creating NotebookCreate schema data."""
    
    class Meta:
        model = NotebookCreate
    
    name = factory.Sequence(lambda n: f"New Notebook {n}")


class NotebookUpdateFactory(factory.Factory):
    """Factory for creating NotebookUpdate schema data."""
    
    class Meta:
        model = NotebookUpdate
    
    name = factory.Sequence(lambda n: f"Updated Notebook {n}")


class NoteCreateFactory(factory.Factory):
    """Factory for creating NoteCreate schema data."""
    
    class Meta:
        model = NoteCreate
    
    title = factory.Sequence(lambda n: f"New Note {n}")
    content = factory.Faker('text', max_nb_chars=300)
    notebook_id = None


class NoteUpdateFactory(factory.Factory):
    """Factory for creating NoteUpdate schema data."""
    
    class Meta:
        model = NoteUpdate
    
    title = factory.Sequence(lambda n: f"Updated Note {n}")
    content = factory.Faker('text', max_nb_chars=300)
    notebook_id = None


def create_notebook_in_db(db: Session, **kwargs) -> Notebook:
    """
    Create and persist a notebook in the database.
    
    Args:
        db: Database session
        **kwargs: Override default factory attributes
    
    Returns:
        Created and committed Notebook instance
    """
    notebook = NotebookFactory.build(**kwargs)
    db.add(notebook)
    db.commit()
    db.refresh(notebook)
    return notebook


def create_note_in_db(db: Session, **kwargs) -> Note:
    """
    Create and persist a note in the database.
    
    Args:
        db: Database session
        **kwargs: Override default factory attributes
    
    Returns:
        Created and committed Note instance
    """
    note = NoteFactory.build(**kwargs)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def create_notebook_with_notes(db: Session, note_count: int = 3, **notebook_kwargs) -> Notebook:
    """
    Create a notebook with specified number of notes.
    
    Args:
        db: Database session
        note_count: Number of notes to create in the notebook
        **notebook_kwargs: Override default notebook factory attributes
    
    Returns:
        Created notebook with notes
    """
    notebook = create_notebook_in_db(db, **notebook_kwargs)
    
    for i in range(note_count):
        create_note_in_db(
            db,
            title=f"Note {i+1} in {notebook.name}",
            content=f"Content for note {i+1}",
            notebook_id=notebook.id
        )
    
    # Refresh to get the relationship loaded
    db.refresh(notebook)
    return notebook


def create_mixed_notes_and_notebooks(db: Session) -> dict:
    """
    Create a mixed set of quick notes and notebooks with notes for testing.
    
    Args:
        db: Database session
    
    Returns:
        Dictionary containing created entities
    """
    # Create quick notes
    quick_notes = [
        create_note_in_db(db, title="Quick Note 1", content="Quick content 1"),
        create_note_in_db(db, title="Quick Note 2", content="Quick content 2"),
    ]
    
    # Create notebooks with notes
    notebook1 = create_notebook_with_notes(db, note_count=2, name="Work Notebook")
    notebook2 = create_notebook_with_notes(db, note_count=3, name="Personal Notebook")
    
    return {
        "quick_notes": quick_notes,
        "notebooks": [notebook1, notebook2],
        "all_notes": quick_notes + list(notebook1.notes) + list(notebook2.notes)
    }