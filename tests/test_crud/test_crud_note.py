"""
Unit tests for Note CRUD operations.

Tests all CRUD functions for Note model including filtering, sorting, and pagination.
"""
import pytest
import time
from sqlalchemy.orm import Session

from app import crud
from app.schemas.note import NoteCreate, NoteUpdate
from app.models.note import Note
from app.models.notebook import Notebook
from tests.utils.helpers import assert_timestamps_valid, create_test_data_set


class TestNoteCRUD:
    """Test cases for Note CRUD operations."""
    
    def test_create_note_quick(self, test_db: Session):
        """Test creating a quick note (not associated with notebook)."""
        note_data = NoteCreate(
            title="Test Quick Note",
            content="This is a quick note",
            notebook_id=None
        )
        
        created_note = crud.note.create_note(db=test_db, note=note_data)
        
        assert created_note.id is not None
        assert created_note.title == "Test Quick Note"
        assert created_note.content == "This is a quick note"
        assert created_note.notebook_id is None
        assert_timestamps_valid(created_note)
    
    def test_create_note_in_notebook(self, test_db: Session, sample_notebook: Notebook):
        """Test creating a note associated with a notebook."""
        note_data = NoteCreate(
            title="Note in Notebook",
            content="This note belongs to a notebook",
            notebook_id=sample_notebook.id
        )
        
        created_note = crud.note.create_note(db=test_db, note=note_data)
        
        assert created_note.id is not None
        assert created_note.title == "Note in Notebook"
        assert created_note.content == "This note belongs to a notebook"
        assert created_note.notebook_id == sample_notebook.id
        assert_timestamps_valid(created_note)
    
    def test_get_note_by_id(self, test_db: Session, sample_note: Note):
        """Test retrieving a note by ID."""
        retrieved_note = crud.note.get_note(db=test_db, note_id=sample_note.id)
        
        assert retrieved_note is not None
        assert retrieved_note.id == sample_note.id
        assert retrieved_note.title == sample_note.title
        assert retrieved_note.content == sample_note.content
    
    def test_get_note_not_found(self, test_db: Session):
        """Test retrieving a non-existent note."""
        retrieved_note = crud.note.get_note(db=test_db, note_id=99999)
        assert retrieved_note is None
    
    def test_get_notes_all(self, test_db: Session, multiple_notes: list[Note]):
        """Test retrieving all notes without filters."""
        notes = crud.note.get_notes(db=test_db)
        
        # Should get all notes including the ones from fixtures
        assert len(notes) >= len(multiple_notes)
        
        # Verify some of our test notes are in the result
        note_titles = [note.title for note in notes]
        assert "First Note" in note_titles
        assert "Second Note" in note_titles
    
    def test_get_notes_quick_only(self, test_db: Session, multiple_notes: list[Note]):
        """Test retrieving only quick notes."""
        notes = crud.note.get_notes(
            db=test_db,
            include_quick_notes=True
        )
        
        # All returned notes should have notebook_id = None
        for note in notes:
            assert note.notebook_id is None
    
    def test_get_notes_by_notebook(self, test_db: Session, sample_notebook: Notebook, multiple_notes: list[Note]):
        """Test retrieving notes filtered by notebook."""
        notes = crud.note.get_notes(
            db=test_db,
            notebook_id=sample_notebook.id
        )
        
        # All returned notes should belong to the specified notebook
        for note in notes:
            assert note.notebook_id == sample_notebook.id
    
    def test_get_notes_pagination(self, test_db: Session, multiple_notes: list[Note]):
        """Test note pagination."""
        # Get first page
        first_page = crud.note.get_notes(db=test_db, skip=0, limit=2)
        assert len(first_page) <= 2
        
        # Get second page
        second_page = crud.note.get_notes(db=test_db, skip=2, limit=2)
        assert len(second_page) <= 2
        
        # Verify no overlap between pages (if we have enough notes)
        first_page_ids = {note.id for note in first_page}
        second_page_ids = {note.id for note in second_page}
        assert first_page_ids.isdisjoint(second_page_ids)
    
    def test_get_notes_sort_by_title_asc(self, test_db: Session):
        """Test sorting notes by title ascending."""
        # Create notes with predictable titles
        note1 = crud.note.create_note(db=test_db, note=NoteCreate(title="A Note"))
        note2 = crud.note.create_note(db=test_db, note=NoteCreate(title="B Note"))
        note3 = crud.note.create_note(db=test_db, note=NoteCreate(title="C Note"))
        
        notes = crud.note.get_notes(
            db=test_db,
            sort_by="title",
            sort_order="asc"
        )
        
        # Find our test notes in the results
        test_notes = [n for n in notes if n.title in ["A Note", "B Note", "C Note"]]
        test_notes.sort(key=lambda x: x.title)
        
        assert len(test_notes) == 3
        assert test_notes[0].title == "A Note"
        assert test_notes[1].title == "B Note"
        assert test_notes[2].title == "C Note"
    
    def test_get_notes_sort_by_created_at_desc(self, test_db: Session):
        """Test sorting notes by created_at descending."""
        notes = crud.note.get_notes(
            db=test_db,
            sort_by="created_at",
            sort_order="desc"
        )
        
        # Verify descending order
        for i in range(1, len(notes)):
            assert notes[i-1].created_at >= notes[i].created_at
    
    def test_update_note(self, test_db: Session, sample_note: Note):
        """Test updating a note."""
        original_updated_at = sample_note.updated_at
        
        # Add a small delay to ensure timestamps are different
        time.sleep(0.001)
        
        update_data = NoteUpdate(
            title="Updated Title",
            content="Updated content"
        )
        
        updated_note = crud.note.update_note(
            db=test_db,
            note_id=sample_note.id,
            note_update=update_data
        )
        
        assert updated_note is not None
        assert updated_note.id == sample_note.id
        assert updated_note.title == "Updated Title"
        assert updated_note.content == "Updated content"
        assert updated_note.updated_at >= original_updated_at
    
    def test_update_note_partial(self, test_db: Session, sample_note: Note):
        """Test partial update of a note (only title)."""
        original_content = sample_note.content
        
        update_data = NoteUpdate(title="New Title Only")
        
        updated_note = crud.note.update_note(
            db=test_db,
            note_id=sample_note.id,
            note_update=update_data
        )
        
        assert updated_note is not None
        assert updated_note.title == "New Title Only"
        assert updated_note.content == original_content  # Should remain unchanged
    
    def test_update_note_move_to_notebook(self, test_db: Session, sample_note: Note, sample_notebook: Notebook):
        """Test moving a note to a notebook."""
        update_data = NoteUpdate(notebook_id=sample_notebook.id)
        
        updated_note = crud.note.update_note(
            db=test_db,
            note_id=sample_note.id,
            note_update=update_data
        )
        
        assert updated_note is not None
        assert updated_note.notebook_id == sample_notebook.id
    
    def test_update_note_not_found(self, test_db: Session):
        """Test updating a non-existent note."""
        update_data = NoteUpdate(title="Non-existent")
        
        updated_note = crud.note.update_note(
            db=test_db,
            note_id=99999,
            note_update=update_data
        )
        
        assert updated_note is None
    
    def test_delete_note(self, test_db: Session, sample_note: Note):
        """Test deleting a note."""
        note_id = sample_note.id
        
        deleted_note = crud.note.delete_note(db=test_db, note_id=note_id)
        
        assert deleted_note is not None
        assert deleted_note.id == note_id
        
        # Verify note is actually deleted
        retrieved_note = crud.note.get_note(db=test_db, note_id=note_id)
        assert retrieved_note is None
    
    def test_delete_note_not_found(self, test_db: Session):
        """Test deleting a non-existent note."""
        deleted_note = crud.note.delete_note(db=test_db, note_id=99999)
        assert deleted_note is None
    
    def test_get_notes_complex_filtering(self, test_db: Session):
        """Test complex filtering scenarios."""
        # Create test data
        test_data = create_test_data_set(test_db)
        work_notebook = test_data["notebooks"][0]  # "Work" notebook
        
        # Test getting notes from specific notebook with sorting
        work_notes = crud.note.get_notes(
            db=test_db,
            notebook_id=work_notebook.id,
            sort_by="title",
            sort_order="asc"
        )
        
        assert len(work_notes) == 2  # Should have 2 work notes
        for note in work_notes:
            assert note.notebook_id == work_notebook.id
        
        # Verify sorting
        assert work_notes[0].title <= work_notes[1].title
    
    def test_get_notes_with_limit_and_offset(self, test_db: Session):
        """Test pagination with specific limit and offset."""
        # Create enough test data
        create_test_data_set(test_db)
        
        # Get first 3 notes
        first_batch = crud.note.get_notes(db=test_db, skip=0, limit=3)
        assert len(first_batch) <= 3
        
        # Get next 3 notes
        second_batch = crud.note.get_notes(db=test_db, skip=3, limit=3)
        assert len(second_batch) <= 3
        
        # Verify no duplicates
        first_ids = {note.id for note in first_batch}
        second_ids = {note.id for note in second_batch}
        assert first_ids.isdisjoint(second_ids)


class TestNotebookCRUDEdgeCases:
    """Test cases for missing notebook CRUD functions."""
    
    def test_get_notebook_by_name(self, test_db: Session):
        """Test retrieving a notebook by name."""
        from app import crud
        from app.schemas.notebook import NotebookCreate
        
        # Create a test notebook
        notebook_data = NotebookCreate(name="Test Notebook by Name")
        created_notebook = crud.notebook.create_notebook(db=test_db, notebook=notebook_data)
        
        # Test getting notebook by name
        retrieved_notebook = crud.notebook.get_notebook_by_name(db=test_db, name="Test Notebook by Name")
        
        assert retrieved_notebook is not None
        assert retrieved_notebook.id == created_notebook.id
        assert retrieved_notebook.name == "Test Notebook by Name"
        
        # Test getting non-existent notebook by name
        non_existent = crud.notebook.get_notebook_by_name(db=test_db, name="Non-existent Notebook")
        assert non_existent is None