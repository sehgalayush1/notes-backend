"""
Unit tests for Notebooks API endpoints.

Tests all HTTP endpoints for notebook operations including CRUD,
relationships with notes, and error handling.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.utils.helpers import assert_response_status


class TestNotebooksAPI:
    """Test cases for Notebooks API endpoints."""
    
    def test_create_notebook(self, client: TestClient):
        """Test creating a notebook via API."""
        notebook_data = {"name": "API Test Notebook"}
        
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert_response_status(response, 201)
        
        data = response.json()
        assert data["name"] == "API Test Notebook"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data
    
    def test_create_notebook_validation_error(self, client: TestClient):
        """Test creating a notebook with validation errors."""
        # Missing required name
        notebook_data = {}
        
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert_response_status(response, 422)  # Validation error
    
    def test_get_notebook_by_id(self, client: TestClient, sample_notebook):
        """Test retrieving a notebook by ID."""
        response = client.get(f"/api/v1/notebooks/{sample_notebook.id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == sample_notebook.id
        assert data["name"] == sample_notebook.name
        assert "notes" in data  # Should include nested notes
        assert isinstance(data["notes"], list)
    
    def test_get_notebook_with_notes(self, client: TestClient, sample_notebook_with_notes):
        """Test retrieving a notebook that contains notes."""
        response = client.get(f"/api/v1/notebooks/{sample_notebook_with_notes.id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == sample_notebook_with_notes.id
        assert len(data["notes"]) > 0
        
        # Verify note structure
        note = data["notes"][0]
        assert "id" in note
        assert "title" in note
        assert "created_at" in note
        assert "updated_at" in note
    
    def test_get_notebook_not_found(self, client: TestClient):
        """Test retrieving a non-existent notebook."""
        response = client.get("/api/v1/notebooks/99999/")
        assert_response_status(response, 404)
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_get_notebooks_list(self, client: TestClient, multiple_notebooks):
        """Test retrieving list of notebooks."""
        response = client.get("/api/v1/notebooks/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= len(multiple_notebooks)
        
        # Verify structure of first notebook
        if data:
            notebook = data[0]
            assert "id" in notebook
            assert "name" in notebook
            assert "created_at" in notebook
            assert "updated_at" in notebook
    
    def test_get_notebooks_pagination(self, client: TestClient, multiple_notebooks):
        """Test notebook pagination."""
        # Get first page
        response = client.get("/api/v1/notebooks/?skip=0&limit=2")
        assert_response_status(response, 200)
        
        data = response.json()
        assert len(data) <= 2
        
        # Get second page
        response = client.get("/api/v1/notebooks/?skip=2&limit=2")
        assert_response_status(response, 200)
        
        second_data = response.json()
        assert len(second_data) <= 2
        
        # Verify no overlap if we have enough data
        if len(data) == 2 and len(second_data) >= 1:
            first_ids = {notebook["id"] for notebook in data}
            second_ids = {notebook["id"] for notebook in second_data}
            assert first_ids.isdisjoint(second_ids)
    
    def test_update_notebook(self, client: TestClient, sample_notebook):
        """Test updating a notebook."""
        update_data = {"name": "Updated Notebook Name"}
        
        response = client.put(f"/api/v1/notebooks/{sample_notebook.id}/", json=update_data)
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == sample_notebook.id
        assert data["name"] == "Updated Notebook Name"
    
    def test_update_notebook_not_found(self, client: TestClient):
        """Test updating a non-existent notebook."""
        update_data = {"name": "Non-existent"}
        
        response = client.put("/api/v1/notebooks/99999/", json=update_data)
        assert_response_status(response, 404)
    
    def test_delete_notebook(self, client: TestClient, sample_notebook):
        """Test deleting a notebook."""
        notebook_id = sample_notebook.id
        
        response = client.delete(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["id"] == notebook_id
        
        # Verify notebook is actually deleted
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 404)
    
    def test_delete_notebook_with_notes(self, client: TestClient, sample_notebook_with_notes):
        """Test deleting a notebook that contains notes (cascade delete)."""
        notebook_id = sample_notebook_with_notes.id
        
        # Get notes in the notebook before deletion
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        notes_before = response.json()["notes"]
        note_ids = [note["id"] for note in notes_before]
        
        # Delete the notebook
        response = client.delete(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        
        # Verify notebook is deleted
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 404)
        
        # Verify notes in the notebook are also deleted (cascade)
        for note_id in note_ids:
            response = client.get(f"/api/v1/notes/{note_id}/")
            assert_response_status(response, 404)
    
    def test_delete_notebook_not_found(self, client: TestClient):
        """Test deleting a non-existent notebook."""
        response = client.delete("/api/v1/notebooks/99999/")
        assert_response_status(response, 404)
    
    def test_notebook_api_workflow(self, client: TestClient):
        """Test complete workflow: create, read, update, delete."""
        # Create
        notebook_data = {"name": "Workflow Notebook"}
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert_response_status(response, 201)
        
        notebook_id = response.json()["id"]
        
        # Read
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        assert response.json()["name"] == "Workflow Notebook"
        
        # Update
        update_data = {"name": "Updated Workflow Notebook"}
        response = client.put(f"/api/v1/notebooks/{notebook_id}/", json=update_data)
        assert_response_status(response, 200)
        assert response.json()["name"] == "Updated Workflow Notebook"
        
        # Delete
        response = client.delete(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        
        # Verify deletion
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 404)
    
    def test_notebook_with_notes_workflow(self, client: TestClient):
        """Test workflow involving notebook and notes."""
        # Create notebook
        notebook_data = {"name": "Test Notebook with Notes"}
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert_response_status(response, 201)
        
        notebook_id = response.json()["id"]
        
        # Create notes in the notebook
        note1_data = {
            "title": "First Note",
            "content": "Content 1",
            "notebook_id": notebook_id
        }
        response = client.post("/api/v1/notes/", json=note1_data)
        assert_response_status(response, 201)
        
        note2_data = {
            "title": "Second Note",
            "content": "Content 2",
            "notebook_id": notebook_id
        }
        response = client.post("/api/v1/notes/", json=note2_data)
        assert_response_status(response, 201)
        
        # Get notebook with notes
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert len(data["notes"]) == 2
        note_titles = {note["title"] for note in data["notes"]}
        assert "First Note" in note_titles
        assert "Second Note" in note_titles
        
        # Verify all notes belong to this notebook
        for note in data["notes"]:
            # Get individual note to verify notebook_id
            note_response = client.get(f"/api/v1/notes/{note['id']}/")
            assert_response_status(note_response, 200)
            assert note_response.json()["notebook_id"] == notebook_id
    
    def test_empty_notebook_response(self, client: TestClient):
        """Test that empty notebook returns empty notes list."""
        notebook_data = {"name": "Empty Notebook"}
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert_response_status(response, 201)
        
        notebook_id = response.json()["id"]
        
        # Get empty notebook
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert_response_status(response, 200)
        
        data = response.json()
        assert data["notes"] == []
    
    def test_notebook_name_edge_cases(self, client: TestClient):
        """Test notebook creation with various name formats."""
        test_cases = [
            "Simple Name",
            "Name with Numbers 123",
            "Name-with-hyphens",
            "Name_with_underscores",
            "Name with special chars !@#",
            "Very Long Notebook Name " * 10  # Long name
        ]
        
        created_ids = []
        
        for name in test_cases:
            notebook_data = {"name": name}
            response = client.post("/api/v1/notebooks/", json=notebook_data)
            assert_response_status(response, 201)
            
            data = response.json()
            assert data["name"] == name
            created_ids.append(data["id"])
        
        # Clean up
        for notebook_id in created_ids:
            client.delete(f"/api/v1/notebooks/{notebook_id}/")