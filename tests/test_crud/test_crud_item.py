"""
Tests for CRUD operations for combined items (Notes and Notebooks).
"""
import pytest
from unittest.mock import patch
from sqlalchemy.orm import Session
from app.crud.crud_item import get_all_items
from app.models.note import Note
from app.models.notebook import Notebook
from app.schemas.item import PaginatedItemsResponse


class TestCrudItem:
    """Test class for item CRUD operations."""

    def test_get_all_items_default_sort(self, test_db: Session):
        """Test get_all_items with default sort parameters."""
        # Create test data
        notebook = Notebook(name="Test Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)

        note1 = Note(title="Note 1", content="Content 1", notebook_id=notebook.id)
        note2 = Note(title="Quick Note", content="Quick content")  # No notebook_id
        test_db.add_all([note1, note2])
        test_db.commit()

        # Test with default parameters
        result = get_all_items(test_db)
        
        assert isinstance(result, PaginatedItemsResponse)
        assert result.total >= 2  # At least our test data
        assert len(result.items) >= 2

    def test_get_all_items_display_name_sort(self, test_db: Session):
        """Test get_all_items sorted by display_name."""
        # Create test data
        note1 = Note(title="Z Note", content="Content Z")
        note2 = Note(title="A Note", content="Content A")
        test_db.add_all([note1, note2])
        test_db.commit()

        # Test ascending sort by display_name
        result = get_all_items(test_db, sort_by="display_name", sort_order="asc")
        
        assert isinstance(result, PaginatedItemsResponse)
        
        # Find our test notes in the results
        test_items = [item for item in result.items if item.display_name in ["Z Note", "A Note"]]
        if len(test_items) >= 2:
            # Should be sorted: A Note, Z Note
            a_note_index = next(i for i, item in enumerate(test_items) if item.display_name == "A Note")
            z_note_index = next(i for i, item in enumerate(test_items) if item.display_name == "Z Note")
            assert a_note_index < z_note_index

    def test_get_all_items_created_at_sort(self, test_db: Session):
        """Test get_all_items sorted by created_at."""
        # Create test data
        note = Note(title="Test Note", content="Test content")
        test_db.add(note)
        test_db.commit()

        # Test sort by created_at
        result = get_all_items(test_db, sort_by="created_at", sort_order="desc")
        
        assert isinstance(result, PaginatedItemsResponse)
        assert result.total >= 1

    def test_get_all_items_invalid_sort_field(self, test_db: Session):
        """Test get_all_items with invalid sort field (should use fallback)."""
        # Create test data
        note = Note(title="Test Note", content="Test content")
        test_db.add(note)
        test_db.commit()

        # Test with invalid sort_by field - this should trigger the else clause (line 121)
        result = get_all_items(test_db, sort_by="invalid_field", sort_order="desc")
        
        assert isinstance(result, PaginatedItemsResponse)
        assert result.total >= 1
        # Should fall back to sorting by updated_at

    def test_get_all_items_pagination(self, test_db: Session):
        """Test get_all_items with pagination."""
        # Create multiple test items
        notes = [
            Note(title=f"Note {i}", content=f"Content {i}")
            for i in range(5)
        ]
        test_db.add_all(notes)
        test_db.commit()

        # Test pagination
        result = get_all_items(test_db, skip=0, limit=2)
        
        assert isinstance(result, PaginatedItemsResponse)
        assert len(result.items) <= 2
        assert result.skip == 0
        assert result.limit == 2

    def test_get_all_items_with_notebooks_and_notes(self, test_db: Session):
        """Test get_all_items with both notebooks and standalone notes."""
        # Create a notebook with notes
        notebook = Notebook(name="Test Notebook")
        test_db.add(notebook)
        test_db.commit()
        test_db.refresh(notebook)

        # Create notes: some in notebook, some standalone
        note_in_notebook = Note(title="Notebook Note", content="In notebook", notebook_id=notebook.id)
        standalone_note = Note(title="Standalone Note", content="No notebook")
        
        test_db.add_all([note_in_notebook, standalone_note])
        test_db.commit()

        result = get_all_items(test_db)
        
        assert isinstance(result, PaginatedItemsResponse)
        
        # Should have both notebook and standalone note items
        item_types = [item.item_type for item in result.items]
        assert "notebook" in item_types
        assert "note" in item_types

    def test_get_all_items_empty_database(self, test_db: Session):
        """Test get_all_items with empty database."""
        result = get_all_items(test_db)
        
        assert isinstance(result, PaginatedItemsResponse)
        assert result.total == 0
        assert len(result.items) == 0
        assert result.skip == 0
        assert result.limit == 100  # Default limit

    def test_get_all_items_sort_orders(self, test_db: Session):
        """Test get_all_items with different sort orders."""
        # Create test data
        note = Note(title="Test Note", content="Test content")
        test_db.add(note)
        test_db.commit()

        # Test ascending order
        result_asc = get_all_items(test_db, sort_by="updated_at", sort_order="asc")
        assert isinstance(result_asc, PaginatedItemsResponse)

        # Test descending order (default)
        result_desc = get_all_items(test_db, sort_by="updated_at", sort_order="desc")
        assert isinstance(result_desc, PaginatedItemsResponse)