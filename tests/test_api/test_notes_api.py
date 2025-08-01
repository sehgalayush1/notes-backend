"""
Unit tests for Notes API endpoints.

Tests all HTTP endpoints for note operations including CRUD,
filtering, sorting, and error handling.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.utils.helpers import assert_response_status, assert_pagination_response


class TestNotesAPI:
    """Test cases for Notes API endpoints."""
    
    def test_create_note_quick(self, client: TestClient):
        """Test creating a quick note via API."""
        note_data = {
            "title": "API Test Note",
            "content": "This is a test note via API",
            "notebook_id": None
        }
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 201)
        
        data = response.json()
        assert data["title"] == "API Test Note"
        assert data["content"] == "This is a test note via API"
        assert data["notebook_id"] is None
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_note_in_notebook(self, client: TestClient, sample_notebook):
        """Test creating a note in a notebook via API."""
        note_data = {
            "title": "Note in Notebook",
            "content": "This note belongs to a notebook",
            "notebook_id": sample_notebook.id
        }
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 201)
        
        data = response.json()
        assert data["title"] == "Note in Notebook"
        assert data["notebook_id"] == sample_notebook.id
    
    def test_create_note_invalid_notebook(self, client: TestClient):
        """Test creating a note with invalid notebook_id."""
        note_data = {
            "title": "Invalid Note",
            "content": "This should fail",
            "notebook_id": 99999
        }
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 404)
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_create_note_minimal(self, client: TestClient):
        """Test creating a note with minimal data."""
        note_data = {"title": "Minimal Note"}
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 201)
        
        data = response.json()
        assert data["title"] == "Minimal Note"
        assert data["content"] is None
        assert data["notebook_id"] is None
    
    def test_get_note_by_id(self, client: TestClient, sample_note):
        """Test retrieving a note by ID."""
        response = client.get(f"/api/v1/notes/{sample_note.id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == sample_note.id
        assert data["title"] == sample_note.title
        assert data["content"] == sample_note.content
    
    def test_get_note_not_found(self, client: TestClient):
        """Test retrieving a non-existent note."""
        response = client.get("/api/v1/notes/99999/")
        assert_response_status(response, 404)
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_get_notes_list(self, client: TestClient, multiple_notes):
        """Test retrieving list of notes."""
        response = client.get("/api/v1/notes/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(multiple_notes)
        
        # Verify structure of first note
        if data:
            note = data[0]
            assert "id" in note
            assert "title" in note
            assert "created_at" in note
            assert "updated_at" in note
    
    def test_get_notes_with_pagination(self, client: TestClient, multiple_notes):
        """Test note pagination."""
        # Get first page
        response = client.get("/api/v1/notes/?skip=0&limit=2")
        assert_response_status(response, 200)
        
        data = response.json()
        assert len(data) <= 2
        
        # Get second page
        response = client.get("/api/v1/notes/?skip=2&limit=2")
        assert_response_status(response, 200)
        
        second_data = response.json()
        assert len(second_data) <= 2
        
        # Verify no overlap if we have enough data
        if len(data) == 2 and len(second_data) >= 1:
            first_ids = {note["id"] for note in data}
            second_ids = {note["id"] for note in second_data}
            assert first_ids.isdisjoint(second_ids)
    
    def test_get_notes_sort_by_title(self, client: TestClient):
        """Test sorting notes by title."""
        # Create notes with known titles
        client.post("/api/v1/notes/", json={"title": "Z Note"})
        client.post("/api/v1/notes/", json={"title": "A Note"})
        client.post("/api/v1/notes/", json={"title": "M Note"})
        
        # Test ascending sort
        response = client.get("/api/v1/notes/?sort_by=title&sort_order=asc")
        assert_response_status(response, 200)
        
        data = response.json()
        titles = [note["title"] for note in data]
        test_titles = [t for t in titles if t in ["A Note", "M Note", "Z Note"]]
        
        # Should be in alphabetical order
        assert test_titles == sorted(test_titles)
    
    def test_get_notes_sort_by_created_at_desc(self, client: TestClient):
        """Test sorting notes by created_at descending."""
        response = client.get("/api/v1/notes/?sort_by=created_at&sort_order=desc")
        assert_response_status(response, 200)
        
        data = response.json()
        
        # Verify descending order
        for i in range(1, len(data)):
            current_time = data[i]["created_at"]
            previous_time = data[i-1]["created_at"]
            assert current_time <= previous_time
    
    def test_get_notes_filter_by_notebook(self, client: TestClient, sample_notebook, multiple_notes):
        """Test filtering notes by notebook."""
        response = client.get(f"/api/v1/notes/?notebook_id={sample_notebook.id}")
        assert_response_status(response, 200)
        
        data = response.json()
        for note in data:
            assert note["notebook_id"] == sample_notebook.id
    
    def test_get_notes_quick_only(self, client: TestClient, multiple_notes):
        """Test getting only quick notes."""
        response = client.get("/api/v1/notes/?quick_notes_only=true")
        assert_response_status(response, 200)
        
        data = response.json()
        for note in data:
            assert note["notebook_id"] is None
    
    def test_update_note(self, client: TestClient, sample_note):
        """Test updating a note."""
        update_data = {
            "title": "Updated API Title",
            "content": "Updated content via API"
        }
        
        response = client.put(f"/api/v1/notes/{sample_note.id}/", json=update_data)
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == sample_note.id
        assert data["title"] == "Updated API Title"
        assert data["content"] == "Updated content via API"
    
    def test_update_note_partial(self, client: TestClient, sample_note):
        """Test partial update of a note."""
        update_data = {"title": "Only Title Updated"}
        
        response = client.put(f"/api/v1/notes/{sample_note.id}/", json=update_data)
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["title"] == "Only Title Updated"
        # Content should remain unchanged
        assert data["content"] == sample_note.content
    
    def test_update_note_move_to_notebook(self, client: TestClient, sample_note, sample_notebook):
        """Test moving a note to a notebook."""
        update_data = {"notebook_id": sample_notebook.id}
        
        response = client.put(f"/api/v1/notes/{sample_note.id}/", json=update_data)
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["notebook_id"] == sample_notebook.id
    
    def test_update_note_invalid_notebook(self, client: TestClient, sample_note):
        """Test moving a note to invalid notebook."""
        update_data = {"notebook_id": 99999}
        
        response = client.put(f"/api/v1/notes/{sample_note.id}/", json=update_data)
        assert_response_status(response, 404)
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_update_note_not_found(self, client: TestClient):
        """Test updating a non-existent note."""
        update_data = {"title": "Non-existent"}
        
        response = client.put("/api/v1/notes/99999/", json=update_data)
        assert_response_status(response, 404)
    
    def test_delete_note(self, client: TestClient, sample_note):
        """Test deleting a note."""
        note_id = sample_note.id
        
        response = client.delete(f"/api/v1/notes/{note_id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == note_id
        
        # Verify note is actually deleted
        response = client.get(f"/api/v1/notes/{note_id}/")
        assert_response_status(response, 404)
    
    def test_delete_note_not_found(self, client: TestClient):
        """Test deleting a non-existent note."""
        response = client.delete("/api/v1/notes/99999/")
        assert_response_status(response, 404)
    
    def test_create_note_validation_error(self, client: TestClient):
        """Test creating a note with validation errors."""
        # Missing required title
        note_data = {"content": "Content without title"}
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 422)  # Validation error
    
    def test_note_api_workflow(self, client: TestClient):
        """Test complete workflow: create, read, update, delete."""
        # Create
        note_data = {"title": "Workflow Note", "content": "Initial content"}
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 201)
        
        note_id = response.json()["id"]
        
        # Read
        response = client.get(f"/api/v1/notes/{note_id}/")
        assert_response_status(response, 200)
        assert response.json()["title"] == "Workflow Note"
        
        # Update
        update_data = {"title": "Updated Workflow Note"}
        response = client.put(f"/api/v1/notes/{note_id}/", json=update_data)
        assert_response_status(response, 200)
        assert response.json()["title"] == "Updated Workflow Note"
        
        # Delete
        response = client.delete(f"/api/v1/notes/{note_id}/")
        assert_response_status(response, 200)
        
        # Verify deletion
        response = client.get(f"/api/v1/notes/{note_id}/")
        assert_response_status(response, 404)