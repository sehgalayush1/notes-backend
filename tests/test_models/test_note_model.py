"""
Unit tests for the Note model.

Tests Note model creation, validation, relationships, and database behavior.
"""
import pytest
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.note import Note
from app.models.notebook import Notebook
from tests.utils.helpers import assert_note_equal, assert_timestamps_valid


class TestNoteModel:
    """Test cases for the Note model."""
    
    def test_create_note_minimal(self, test_db: Session):
        """Test creating a note with minimal required fields."""
        note = Note(title="Test Note")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.id is not None
        assert note.title == "Test Note"
        assert note.content is None
        assert note.notebook_id is None
        assert_timestamps_valid(note)
    
    def test_create_note_full(self, test_db: Session):
        """Test creating a note with all fields."""
        note = Note(
            title="Full Test Note",
            content="This is the content of the note",
            notebook_id=None
        )
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.id is not None
        assert note.title == "Full Test Note"
        assert note.content == "This is the content of the note"
        assert note.notebook_id is None
        assert_timestamps_valid(note)
    
    def test_note_with_notebook_relationship(self, test_db: Session):
        """Test note creation with notebook relationship."""
        # Create a notebook first
        notebook = Notebook(name="Test Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)
        
        # Create note with notebook relationship
        note = Note(
            title="Note in Notebook",
            content="This note belongs to a notebook",
            notebook_id=notebook.id
        )
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id == notebook.id
        assert note.notebook is not None
        assert note.notebook.id == notebook.id
        assert note.notebook.name == "Test Notebook"
    
    def test_note_repr(self, test_db: Session):
        """Test note string representation."""
        note = Note(title="Test Note for Repr")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        expected_repr = f"<Note(id={note.id}, title='Test Note for Repr')>"
        assert repr(note) == expected_repr
    
    def test_note_timestamps_auto_update(self, test_db: Session):
        """Test that updated_at timestamp changes on update."""
        note = Note(title="Original Title")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        original_updated_at = note.updated_at
        
        # Update the note
        note.title = "Updated Title"
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.updated_at > original_updated_at
        assert note.title == "Updated Title"
    
    def test_note_nullable_content(self, test_db: Session):
        """Test that note content can be None."""
        note = Note(title="Note without content")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.content is None
    
    def test_note_nullable_notebook_id(self, test_db: Session):
        """Test that notebook_id can be None (quick notes)."""
        note = Note(title="Quick Note")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id is None
        assert note.notebook is None
    
    def test_note_foreign_key_constraint(self, test_db: Session):
        """Test foreign key constraint for notebook_id."""
        # Create note with non-existent notebook_id
        note = Note(title="Invalid Note", notebook_id=99999)
        test_db.add(note)
        
        # This should raise an integrity error when committing
        with pytest.raises((IntegrityError, Exception)):
            test_db.commit()
    
    def test_multiple_notes_in_same_notebook(self, test_db: Session):
        """Test multiple notes can belong to the same notebook."""
        # Create notebook
        notebook = Notebook(name="Shared Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)
        
        # Create multiple notes in the same notebook
        note1 = Note(title="First Note", notebook_id=notebook.id)
        note2 = Note(title="Second Note", notebook_id=notebook.id)
        note3 = Note(title="Third Note", notebook_id=notebook.id)
        
        test_db.add_all([note1, note2, note3])
        test_db.commit()
        
        for note in [note1, note2, note3]:
            test_db.refresh(note)
            assert note.notebook_id == notebook.id
            assert note.notebook.name == "Shared Notebook"
    
    def test_note_update_content(self, test_db: Session):
        """Test updating note content."""
        note = Note(title="Test Note", content="Original content")
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        # Update content
        note.content = "Updated content"
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.content == "Updated content"
    
    def test_note_move_between_notebooks(self, test_db: Session):
        """Test moving a note from one notebook to another."""
        # Create two notebooks
        notebook1 = Notebook(name="First Notebook")
        notebook2 = Notebook(name="Second Notebook")
        test_db.add_all([notebook1, notebook2])
        test_db.commit()
        test_db.refresh(notebook1)
        test_db.refresh(notebook2)
        
        # Create note in first notebook
        note = Note(title="Movable Note", notebook_id=notebook1.id)
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id == notebook1.id
        
        # Move to second notebook
        note.notebook_id = notebook2.id
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id == notebook2.id
        assert note.notebook.name == "Second Notebook"
    
    def test_note_convert_to_quick_note(self, test_db: Session):
        """Test converting a notebook note to a quick note."""
        # Create notebook and note
        notebook = Notebook(name="Source Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)
        
        note = Note(title="Notebook Note", notebook_id=notebook.id)
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id == notebook.id
        
        # Convert to quick note
        note.notebook_id = None
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        assert note.notebook_id is None
        assert note.notebook is None
    
    def test_note_cascade_delete_behavior(self, test_db: Session):
        """Test that notes are deleted when their notebook is deleted."""
        # Create notebook with note
        notebook = Notebook(name="Doomed Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)
        
        note = Note(title="Doomed Note", notebook_id=notebook.id)
        test_db.add(note)
        test_db.commit()
        test_db.refresh(note)
        
        note_id = note.id
        
        # Delete the notebook
        test_db.delete(notebook)
        test_db.commit()
        
        # Note should be deleted due to cascade
        deleted_note = test_db.query(Note).filter(Note.id == note_id).first()
        assert deleted_note is None


class TestNotebookModel:
    """Test cases for the Notebook model."""
    
    def test_notebook_repr(self, test_db: Session):
        """Test notebook string representation."""
        from app.models.notebook import Notebook
        
        # Create a notebook
        notebook = Notebook(name="Test Notebook Repr")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)
        
        # Test the __repr__ method
        repr_str = repr(notebook)
        expected_repr = f"<Notebook(id={notebook.id}, name='Test Notebook Repr')>"
        assert repr_str == expected_repr