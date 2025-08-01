"""
Unit tests for Items API endpoints.

Tests the unified Items endpoint that combines quick notes and notebooks
with advanced filtering, sorting, and pagination.
"""
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import text

from tests.utils.helpers import assert_response_status, assert_pagination_response


class TestItemsAPI:
    """Test cases for Items API endpoints (unified view)."""
    
    def test_get_items_empty(self, client: TestClient, test_db: Session):
        """Test getting items when database is empty."""
        # Clear any existing data
        test_db.execute(text("DELETE FROM notes"))
        test_db.execute(text("DELETE FROM notebooks"))
        test_db.commit()
        
        response = client.get("/api/v1/items/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert_pagination_response(data, expected_total=0)
        assert data["items"] == []
    
    def test_get_items_mixed_content(self, client: TestClient):
        """Test getting items with mixed quick notes and notebooks."""
        # Create quick notes
        quick_note1 = client.post("/api/v1/notes/", json={
            "title": "Quick Note 1",
            "content": "First quick note"
        })
        assert_response_status(quick_note1, 201)
        
        quick_note2 = client.post("/api/v1/notes/", json={
            "title": "Quick Note 2",
            "content": "Second quick note"
        })
        assert_response_status(quick_note2, 201)
        
        # Create notebook
        notebook = client.post("/api/v1/notebooks/", json={
            "name": "Test Notebook"
        })
        assert_response_status(notebook, 201)
        notebook_id = notebook.json()["id"]
        
        # Create note in notebook
        notebook_note = client.post("/api/v1/notes/", json={
            "title": "Note in Notebook",
            "content": "This belongs to a notebook",
            "notebook_id": notebook_id
        })
        assert_response_status(notebook_note, 201)
        
        # Get all items
        response = client.get("/api/v1/items/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert_pagination_response(data)
        assert data["total"] >= 3  # 2 quick notes + 1 notebook
        
        # Verify item types
        item_types = {item["item_type"] for item in data["items"]}
        assert "note" in item_types  # Quick notes
        assert "notebook" in item_types  # Notebooks
        
        # Verify structure of items
        for item in data["items"]:
            assert "id" in item
            assert "item_type" in item
            assert "display_name" in item
            assert "created_at" in item
            assert "updated_at" in item
            assert "content" in item
            assert item["item_type"] in ["note", "notebook"]
    
    def test_get_items_pagination(self, client: TestClient):
        """Test items pagination."""
        # Create multiple items
        for i in range(5):
            client.post("/api/v1/notes/", json={
                "title": f"Pagination Note {i}",
                "content": f"Content {i}"
            })
        
        for i in range(3):
            client.post("/api/v1/notebooks/", json={
                "name": f"Pagination Notebook {i}"
            })
        
        # Test first page
        response = client.get("/api/v1/items/?skip=0&limit=3")
        assert_response_status(response, 200)
        
        data = response.json()
        assert_pagination_response(data)
        assert len(data["items"]) <= 3
        assert data["skip"] == 0
        assert data["limit"] == 3
        
        # Test second page
        response = client.get("/api/v1/items/?skip=3&limit=3")
        assert_response_status(response, 200)
        
        second_data = response.json()
        assert_pagination_response(second_data)
        assert len(second_data["items"]) <= 3
        assert second_data["skip"] == 3
        
        # Verify no overlap
        if len(data["items"]) > 0 and len(second_data["items"]) > 0:
            first_ids = {item["id"] for item in data["items"]}
            second_ids = {item["id"] for item in second_data["items"]}
            assert first_ids.isdisjoint(second_ids)
    
    def test_get_items_sort_by_display_name_asc(self, client: TestClient):
        """Test sorting items by display_name ascending."""
        # Create items with predictable names
        client.post("/api/v1/notes/", json={"title": "Z Quick Note"})
        client.post("/api/v1/notes/", json={"title": "A Quick Note"})
        client.post("/api/v1/notebooks/", json={"name": "M Notebook"})
        client.post("/api/v1/notebooks/", json={"name": "B Notebook"})
        
        response = client.get("/api/v1/items/?sort_by=display_name&sort_order=asc")
        assert_response_status(response, 200)
        
        data = response.json()
        items = data["items"]
        
        # Find our test items
        test_items = [
            item for item in items 
            if item["display_name"] in ["A Quick Note", "Z Quick Note", "M Notebook", "B Notebook"]
        ]
        
        # Verify ascending order
        test_names = [item["display_name"] for item in test_items]
        assert test_names == sorted(test_names)
    
    def test_get_items_sort_by_updated_at_desc(self, client: TestClient):
        """Test sorting items by updated_at descending (default)."""
        response = client.get("/api/v1/items/?sort_by=updated_at&sort_order=desc")
        assert_response_status(response, 200)
        
        data = response.json()
        items = data["items"]
        
        # Verify descending order by updated_at
        for i in range(1, len(items)):
            current_time = items[i]["updated_at"]
            previous_time = items[i-1]["updated_at"]
            assert current_time <= previous_time
    
    def test_get_items_sort_by_created_at_asc(self, client: TestClient):
        """Test sorting items by created_at ascending."""
        response = client.get("/api/v1/items/?sort_by=created_at&sort_order=asc")
        assert_response_status(response, 200)
        
        data = response.json()
        items = data["items"]
        
        # Verify ascending order by created_at
        for i in range(1, len(items)):
            current_time = items[i]["created_at"]
            previous_time = items[i-1]["created_at"]
            assert current_time >= previous_time
    
    def test_get_items_default_behavior(self, client: TestClient):
        """Test default sorting and pagination behavior."""
        response = client.get("/api/v1/items/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert_pagination_response(data)
        assert data["skip"] == 0
        assert data["limit"] == 100  # Default limit
        
        # Default should be sorted by updated_at desc
        items = data["items"]
        if len(items) > 1:
            for i in range(1, len(items)):
                current_time = items[i]["updated_at"]
                previous_time = items[i-1]["updated_at"]
                assert current_time <= previous_time
    
    def test_get_items_with_notebook_notes(self, client: TestClient):
        """Test that notebooks contain their nested notes in the response."""
        # Create notebook
        notebook_response = client.post("/api/v1/notebooks/", json={
            "name": "Notebook with Notes"
        })
        assert_response_status(notebook_response, 201)
        notebook_id = notebook_response.json()["id"]
        
        # Add notes to notebook
        client.post("/api/v1/notes/", json={
            "title": "First Note in Notebook",
            "content": "Content 1",
            "notebook_id": notebook_id
        })
        client.post("/api/v1/notes/", json={
            "title": "Second Note in Notebook", 
            "content": "Content 2",
            "notebook_id": notebook_id
        })
        
        # Get items
        response = client.get("/api/v1/items/")
        assert_response_status(response, 200)
        
        data = response.json()
        
        # Find our notebook in the items
        notebook_items = [
            item for item in data["items"] 
            if item["item_type"] == "notebook" and item["display_name"] == "Notebook with Notes"
        ]
        
        assert len(notebook_items) == 1
        notebook_item = notebook_items[0]
        
        # Verify notebook content includes notes
        notebook_content = notebook_item["content"]
        assert "notes" in notebook_content
        assert len(notebook_content["notes"]) == 2
        
        # Verify note details
        note_titles = {note["title"] for note in notebook_content["notes"]}
        assert "First Note in Notebook" in note_titles
        assert "Second Note in Notebook" in note_titles
    
    def test_get_items_pagination_limits(self, client: TestClient):
        """Test pagination limit validation."""
        # Test maximum limit
        response = client.get("/api/v1/items/?limit=200")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["limit"] == 200
        
        # Test exceeding maximum limit (should be capped)
        response = client.get("/api/v1/items/?limit=300")
        assert_response_status(response, 422)  # Validation error
    
    def test_get_items_invalid_sort_params(self, client: TestClient):
        """Test invalid sorting parameters."""
        # Invalid sort_by
        response = client.get("/api/v1/items/?sort_by=invalid_field")
        assert_response_status(response, 422)  # Validation error
        
        # Invalid sort_order
        response = client.get("/api/v1/items/?sort_order=invalid_order")
        assert_response_status(response, 422)  # Validation error
    
    def test_get_items_comprehensive_scenario(self, client: TestClient):
        """Test comprehensive scenario with mixed content and operations."""
        # Create various types of content
        
        # Quick notes
        quick1 = client.post("/api/v1/notes/", json={
            "title": "Urgent Task",
            "content": "Call the client"
        })
        assert_response_status(quick1, 201)
        
        quick2 = client.post("/api/v1/notes/", json={
            "title": "Shopping List",
            "content": "Milk, Bread, Eggs"
        })
        assert_response_status(quick2, 201)
        
        # Work notebook with notes
        work_notebook = client.post("/api/v1/notebooks/", json={
            "name": "Work Projects"
        })
        assert_response_status(work_notebook, 201)
        work_id = work_notebook.json()["id"]
        
        client.post("/api/v1/notes/", json={
            "title": "Project Alpha",
            "content": "Requirements gathering phase",
            "notebook_id": work_id
        })
        
        client.post("/api/v1/notes/", json={
            "title": "Meeting Notes",
            "content": "Discussed timeline",
            "notebook_id": work_id
        })
        
        # Personal notebook
        personal_notebook = client.post("/api/v1/notebooks/", json={
            "name": "Personal Notes"
        })
        assert_response_status(personal_notebook, 201)
        personal_id = personal_notebook.json()["id"]
        
        client.post("/api/v1/notes/", json={
            "title": "Book Recommendations",
            "content": "1984, Brave New World",
            "notebook_id": personal_id
        })
        
        # Get all items
        response = client.get("/api/v1/items/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert_pagination_response(data)
        
        # Should have: 2 quick notes + 2 notebooks = 4 items total
        assert data["total"] >= 4
        
        # Verify we have both types
        item_types = {item["item_type"] for item in data["items"]}
        assert "note" in item_types
        assert "notebook" in item_types
        
        # Verify specific items exist
        display_names = {item["display_name"] for item in data["items"]}
        assert "Urgent Task" in display_names
        assert "Shopping List" in display_names
        assert "Work Projects" in display_names
        assert "Personal Notes" in display_names
        
        # Test with pagination
        response = client.get("/api/v1/items/?limit=2&sort_by=display_name&sort_order=asc")
        assert_response_status(response, 200)
        
        paginated_data = response.json()
        assert len(paginated_data["items"]) <= 2
        assert paginated_data["limit"] == 2


class TestItemsAPIErrorHandling:
    """Test error handling in Items API."""
    
    @patch('app.crud.item.get_all_items')
    def test_items_api_exception_handling(self, mock_get_all_items, client: TestClient):
        """Test that API handles exceptions properly and returns 500 error."""
        # Mock crud.item.get_all_items to raise an exception
        mock_get_all_items.side_effect = Exception("Database connection error")
        
        # Make request to items endpoint
        response = client.get("/api/v1/items/")
        
        # Should return 500 Internal Server Error
        assert response.status_code == 500
        
        # Check error message
        data = response.json()
        assert "detail" in data
        assert "An internal server error occurred while retrieving items" in data["detail"]
        
        # Verify the mock was called
        mock_get_all_items.assert_called_once()