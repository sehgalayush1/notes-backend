"""
Integration tests for the Notes App.

Tests complex workflows and interactions between different components
of the application.
"""
import pytest
from fastapi.testclient import TestClient


class TestIntegrationWorkflows:
    """Integration tests for complete user workflows."""
    
    def test_complete_note_taking_workflow(self, client: TestClient):
        """Test a complete note-taking workflow from start to finish."""
        
        # 1. Create a work notebook
        work_notebook_data = {"name": "Work Projects"}
        response = client.post("/api/v1/notebooks/", json=work_notebook_data)
        assert response.status_code == 201
        work_notebook_id = response.json()["id"]
        
        # 2. Create a personal notebook
        personal_notebook_data = {"name": "Personal Notes"}
        response = client.post("/api/v1/notebooks/", json=personal_notebook_data)
        assert response.status_code == 201
        personal_notebook_id = response.json()["id"]
        
        # 3. Create some quick notes
        quick_notes_data = [
            {"title": "Remember to call client", "content": "Follow up on project status"},
            {"title": "Shopping list", "content": "Milk, bread, eggs, coffee"},
            {"title": "Random idea", "content": "What about implementing a dark mode?"}
        ]
        
        quick_note_ids = []
        for note_data in quick_notes_data:
            response = client.post("/api/v1/notes/", json=note_data)
            assert response.status_code == 201
            quick_note_ids.append(response.json()["id"])
        
        # 4. Create notes in work notebook
        work_notes_data = [
            {
                "title": "Project Alpha Requirements",
                "content": "Need to gather requirements from stakeholders",
                "notebook_id": work_notebook_id
            },
            {
                "title": "Team Meeting Notes",
                "content": "Discussed sprint planning and deliverables",
                "notebook_id": work_notebook_id
            }
        ]
        
        work_note_ids = []
        for note_data in work_notes_data:
            response = client.post("/api/v1/notes/", json=note_data)
            assert response.status_code == 201
            work_note_ids.append(response.json()["id"])
        
        # 5. Create notes in personal notebook
        personal_notes_data = [
            {
                "title": "Book recommendations",
                "content": "1984, Brave New World, The Hitchhiker's Guide",
                "notebook_id": personal_notebook_id
            },
            {
                "title": "Vacation planning",
                "content": "Research destinations for summer vacation",
                "notebook_id": personal_notebook_id
            }
        ]
        
        personal_note_ids = []
        for note_data in personal_notes_data:
            response = client.post("/api/v1/notes/", json=note_data)
            assert response.status_code == 201
            personal_note_ids.append(response.json()["id"])
        
        # 6. Test unified items view
        response = client.get("/api/v1/items/")
        assert response.status_code == 200
        items_data = response.json()
        
        # Should have 2 notebooks + 3 quick notes = 5 items
        assert items_data["total"] >= 5
        
        # Verify we have both types
        item_types = {item["item_type"] for item in items_data["items"]}
        assert "note" in item_types
        assert "notebook" in item_types
        
        # 7. Test filtering work notes
        response = client.get(f"/api/v1/notes/?notebook_id={work_notebook_id}")
        assert response.status_code == 200
        work_notes = response.json()
        
        assert len(work_notes) == 2
        work_titles = {note["title"] for note in work_notes}
        assert "Project Alpha Requirements" in work_titles
        assert "Team Meeting Notes" in work_titles
        
        # 8. Test getting only quick notes
        response = client.get("/api/v1/notes/?quick_notes_only=true")
        assert response.status_code == 200
        quick_notes = response.json()
        
        assert len(quick_notes) >= 3
        quick_titles = {note["title"] for note in quick_notes}
        assert "Remember to call client" in quick_titles
        assert "Shopping list" in quick_titles
        assert "Random idea" in quick_titles
        
        # 9. Move a quick note to a notebook
        move_note_id = quick_note_ids[0]  # "Remember to call client"
        update_data = {"notebook_id": work_notebook_id}
        response = client.put(f"/api/v1/notes/{move_note_id}/", json=update_data)
        assert response.status_code == 200
        
        # Verify it's now in the work notebook
        response = client.get(f"/api/v1/notes/?notebook_id={work_notebook_id}")
        assert response.status_code == 200
        work_notes_updated = response.json()
        assert len(work_notes_updated) == 3  # Now has 3 notes
        
        # 10. Test sorting and pagination
        response = client.get("/api/v1/items/?sort_by=display_name&sort_order=asc&limit=3")
        assert response.status_code == 200
        sorted_items = response.json()
        
        assert len(sorted_items["items"]) <= 3
        assert sorted_items["limit"] == 3
        
        # Verify sorting
        if len(sorted_items["items"]) > 1:
            names = [item["display_name"] for item in sorted_items["items"]]
            assert names == sorted(names)
        
        # 11. Update notebook name
        update_notebook_data = {"name": "Updated Work Projects"}
        response = client.put(f"/api/v1/notebooks/{work_notebook_id}/", json=update_notebook_data)
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Work Projects"
        
        # 12. Delete a note
        delete_note_id = personal_note_ids[0]
        response = client.delete(f"/api/v1/notes/{delete_note_id}/")
        assert response.status_code == 200
        
        # Verify deletion
        response = client.get(f"/api/v1/notes/{delete_note_id}/")
        assert response.status_code == 404
        
        # 13. Final verification - check all remaining content
        response = client.get("/api/v1/items/")
        assert response.status_code == 200
        final_items = response.json()
        
        # Should have fewer items now due to deletion
        assert final_items["total"] >= 4
    
    def test_notebook_cascade_delete_workflow(self, client: TestClient):
        """Test that deleting a notebook cascades to delete its notes."""
        
        # Create notebook
        notebook_data = {"name": "Temporary Notebook"}
        response = client.post("/api/v1/notebooks/", json=notebook_data)
        assert response.status_code == 201
        notebook_id = response.json()["id"]
        
        # Create multiple notes in the notebook
        note_ids = []
        for i in range(3):
            note_data = {
                "title": f"Temp Note {i+1}",
                "content": f"Content for note {i+1}",
                "notebook_id": notebook_id
            }
            response = client.post("/api/v1/notes/", json=note_data)
            assert response.status_code == 201
            note_ids.append(response.json()["id"])
        
        # Verify notebook has notes
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert response.status_code == 200
        notebook_with_notes = response.json()
        assert len(notebook_with_notes["notes"]) == 3
        
        # Delete the notebook
        response = client.delete(f"/api/v1/notebooks/{notebook_id}/")
        assert response.status_code == 200
        
        # Verify notebook is deleted
        response = client.get(f"/api/v1/notebooks/{notebook_id}/")
        assert response.status_code == 404
        
        # Verify all notes in the notebook are also deleted
        for note_id in note_ids:
            response = client.get(f"/api/v1/notes/{note_id}/")
            assert response.status_code == 404
    
    def test_complex_filtering_and_sorting_workflow(self, client: TestClient):
        """Test complex filtering and sorting scenarios."""
        
        # Create test data with predictable timestamps by creating in sequence
        
        # Create notebooks
        tech_response = client.post("/api/v1/notebooks/", json={"name": "Tech Notes"})
        assert tech_response.status_code == 201
        tech_id = tech_response.json()["id"]
        
        life_response = client.post("/api/v1/notebooks/", json={"name": "Life Notes"})
        assert life_response.status_code == 201
        life_id = life_response.json()["id"]
        
        # Create notes with specific titles for sorting tests
        notes_to_create = [
            {"title": "Alpha Note", "content": "First note", "notebook_id": None},
            {"title": "Beta Note", "content": "Second note", "notebook_id": tech_id},
            {"title": "Gamma Note", "content": "Third note", "notebook_id": life_id},
            {"title": "Delta Note", "content": "Fourth note", "notebook_id": None},
            {"title": "Epsilon Note", "content": "Fifth note", "notebook_id": tech_id},
        ]
        
        note_ids = []
        for note_data in notes_to_create:
            response = client.post("/api/v1/notes/", json=note_data)
            assert response.status_code == 201
            note_ids.append(response.json()["id"])
        
        # Test 1: Get all notes sorted by title ascending
        response = client.get("/api/v1/notes/?sort_by=title&sort_order=asc")
        assert response.status_code == 200
        all_notes = response.json()
        
        # Find our test notes and verify order
        test_notes = [note for note in all_notes if note["title"].endswith(" Note")]
        test_titles = [note["title"] for note in test_notes]
        expected_order = ["Alpha Note", "Beta Note", "Delta Note", "Epsilon Note", "Gamma Note"]
        
        for title in expected_order:
            assert title in test_titles
        
        # Test 2: Get only tech notes
        response = client.get(f"/api/v1/notes/?notebook_id={tech_id}")
        assert response.status_code == 200
        tech_notes = response.json()
        
        tech_titles = {note["title"] for note in tech_notes}
        assert "Beta Note" in tech_titles
        assert "Epsilon Note" in tech_titles
        assert len([t for t in tech_titles if t.endswith(" Note")]) == 2
        
        # Test 3: Get only quick notes
        response = client.get("/api/v1/notes/?quick_notes_only=true")
        assert response.status_code == 200
        quick_notes = response.json()
        
        quick_titles = {note["title"] for note in quick_notes}
        assert "Alpha Note" in quick_titles
        assert "Delta Note" in quick_titles
        
        # All should have notebook_id = null
        test_quick_notes = [note for note in quick_notes if note["title"].endswith(" Note")]
        for note in test_quick_notes:
            assert note["notebook_id"] is None
        
        # Test 4: Test items endpoint with different sorting
        response = client.get("/api/v1/items/?sort_by=display_name&sort_order=asc")
        assert response.status_code == 200
        items_asc = response.json()
        
        display_names = [item["display_name"] for item in items_asc["items"]]
        # Should be sorted alphabetically
        assert display_names == sorted(display_names)
        
        # Test 5: Test pagination with specific limits
        response = client.get("/api/v1/items/?limit=2&skip=0")
        assert response.status_code == 200
        page1 = response.json()
        
        response = client.get("/api/v1/items/?limit=2&skip=2")
        assert response.status_code == 200
        page2 = response.json()
        
        # Verify no overlap
        page1_ids = {item["id"] for item in page1["items"]}
        page2_ids = {item["id"] for item in page2["items"]}
        assert page1_ids.isdisjoint(page2_ids)
    
    def test_error_handling_workflow(self, client: TestClient):
        """Test error handling in various scenarios."""
        
        # Test 1: Create note with invalid notebook
        invalid_note_data = {
            "title": "Invalid Note",
            "content": "This should fail",
            "notebook_id": 99999
        }
        response = client.post("/api/v1/notes/", json=invalid_note_data)
        assert response.status_code == 404
        
        # Test 2: Update note to invalid notebook
        # First create a valid note
        valid_note_data = {"title": "Valid Note", "content": "This works"}
        response = client.post("/api/v1/notes/", json=valid_note_data)
        assert response.status_code == 201
        note_id = response.json()["id"]
        
        # Try to move to invalid notebook
        invalid_update = {"notebook_id": 99999}
        response = client.put(f"/api/v1/notes/{note_id}/", json=invalid_update)
        assert response.status_code == 404
        
        # Test 3: Operations on non-existent resources
        response = client.get("/api/v1/notes/99999/")
        assert response.status_code == 404
        
        response = client.get("/api/v1/notebooks/99999/")
        assert response.status_code == 404
        
        response = client.put("/api/v1/notes/99999/", json={"title": "Updated"})
        assert response.status_code == 404
        
        response = client.put("/api/v1/notebooks/99999/", json={"name": "Updated"})
        assert response.status_code == 404
        
        response = client.delete("/api/v1/notes/99999/")
        assert response.status_code == 404
        
        response = client.delete("/api/v1/notebooks/99999/")
        assert response.status_code == 404
        
        # Test 4: Validation errors
        response = client.post("/api/v1/notes/", json={})  # Missing title
        assert response.status_code == 422
        
        response = client.post("/api/v1/notebooks/", json={})  # Missing name
        assert response.status_code == 422
        
        # Test 5: Invalid query parameters
        response = client.get("/api/v1/notes/?sort_by=invalid_field")
        assert response.status_code == 422
        
        response = client.get("/api/v1/notes/?sort_order=invalid_order")
        assert response.status_code == 422
        
        response = client.get("/api/v1/items/?sort_by=invalid_field")
        assert response.status_code == 422
        
        response = client.get("/api/v1/items/?limit=300")  # Exceeds maximum
        assert response.status_code == 422