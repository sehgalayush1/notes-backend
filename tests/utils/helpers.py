"""
Test helper functions and utilities.

Contains common assertion helpers, data validation utilities, and other
test support functions.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.models.note import Note
from app.models.notebook import Notebook


def assert_note_equal(actual: Note, expected: Dict[str, Any]) -> None:
    """
    Assert that a Note model matches expected values.
    
    Args:
        actual: The Note instance to check
        expected: Dictionary of expected field values
    """
    if "id" in expected:
        assert actual.id == expected["id"]
    if "title" in expected:
        assert actual.title == expected["title"]
    if "content" in expected:
        assert actual.content == expected["content"]
    if "notebook_id" in expected:
        assert actual.notebook_id == expected["notebook_id"]


def assert_notebook_equal(actual: Notebook, expected: Dict[str, Any]) -> None:
    """
    Assert that a Notebook model matches expected values.
    
    Args:
        actual: The Notebook instance to check
        expected: Dictionary of expected field values
    """
    if "id" in expected:
        assert actual.id == expected["id"]
    if "name" in expected:
        assert actual.name == expected["name"]


def assert_timestamps_valid(model: Any) -> None:
    """
    Assert that model timestamps are valid and properly set.
    
    Args:
        model: Model instance with created_at and updated_at fields
    """
    assert model.created_at is not None
    assert model.updated_at is not None
    assert isinstance(model.created_at, datetime)
    assert isinstance(model.updated_at, datetime)
    assert model.created_at <= model.updated_at


def assert_response_status(response, expected_status: int) -> None:
    """
    Assert HTTP response status with detailed error message.
    
    Args:
        response: HTTP response object
        expected_status: Expected status code
    """
    if response.status_code != expected_status:
        detail = response.json().get("detail", "No detail available") if response.content else "No content"
        raise AssertionError(
            f"Expected status {expected_status}, got {response.status_code}. "
            f"Response: {detail}"
        )


def assert_pagination_response(response_data: Dict[str, Any], expected_total: int = None) -> None:
    """
    Assert that pagination response has correct structure.
    
    Args:
        response_data: Response JSON data
        expected_total: Expected total count (optional)
    """
    required_fields = ["items", "total", "skip", "limit"]
    for field in required_fields:
        assert field in response_data, f"Missing field: {field}"
    
    assert isinstance(response_data["items"], list)
    assert isinstance(response_data["total"], int)
    assert isinstance(response_data["skip"], int)
    assert isinstance(response_data["limit"], int)
    assert response_data["total"] >= 0
    assert response_data["skip"] >= 0
    assert response_data["limit"] > 0
    
    if expected_total is not None:
        assert response_data["total"] == expected_total


def count_notes_by_notebook(db: Session, notebook_id: Optional[int] = None) -> int:
    """
    Count notes by notebook ID. If None, counts quick notes.
    
    Args:
        db: Database session
        notebook_id: Notebook ID to filter by, None for quick notes
    
    Returns:
        Count of notes
    """
    query = db.query(Note)
    if notebook_id is None:
        query = query.filter(Note.notebook_id.is_(None))
    else:
        query = query.filter(Note.notebook_id == notebook_id)
    return query.count()


def get_notes_sorted(db: Session, sort_by: str = "created_at", sort_order: str = "asc") -> List[Note]:
    """
    Get all notes sorted by specified field and order.
    
    Args:
        db: Database session
        sort_by: Field to sort by
        sort_order: Sort order (asc/desc)
    
    Returns:
        List of sorted notes
    """
    from sqlalchemy import desc, asc
    
    query = db.query(Note)
    column = getattr(Note, sort_by, None)
    
    if column:
        if sort_order == "desc":
            query = query.order_by(desc(column))
        else:
            query = query.order_by(asc(column))
    
    return query.all()


def assert_notes_sorted(notes: List[Dict[str, Any]], sort_by: str, sort_order: str = "asc") -> None:
    """
    Assert that a list of note dictionaries is properly sorted.
    
    Args:
        notes: List of note dictionaries
        sort_by: Field that should be sorted by
        sort_order: Expected sort order (asc/desc)
    """
    if len(notes) <= 1:
        return
    
    for i in range(1, len(notes)):
        current_value = notes[i][sort_by]
        previous_value = notes[i-1][sort_by]
        
        if sort_order == "asc":
            assert current_value >= previous_value, f"Notes not sorted ascending by {sort_by}"
        else:
            assert current_value <= previous_value, f"Notes not sorted descending by {sort_by}"


def create_test_data_set(db: Session) -> Dict[str, Any]:
    """
    Create a comprehensive test data set for complex testing scenarios.
    
    Args:
        db: Database session
    
    Returns:
        Dictionary containing all created test data
    """
    # Clear existing data
    db.query(Note).delete()
    db.query(Notebook).delete()
    db.commit()
    
    # Create notebooks
    work_notebook = Notebook(name="Work")
    personal_notebook = Notebook(name="Personal")
    db.add_all([work_notebook, personal_notebook])
    db.commit()
    db.refresh(work_notebook)
    db.refresh(personal_notebook)
    
    # Create quick notes
    quick_notes = [
        Note(title="Quick Task", content="Remember to call client"),
        Note(title="Shopping List", content="Milk, Bread, Eggs"),
        Note(title="Random Thought", content="Great idea for the project"),
    ]
    db.add_all(quick_notes)
    
    # Create notes in notebooks
    work_notes = [
        Note(title="Meeting Notes", content="Discussed project timeline", notebook_id=work_notebook.id),
        Note(title="Project Plan", content="Phase 1: Research, Phase 2: Development", notebook_id=work_notebook.id),
    ]
    db.add_all(work_notes)
    
    personal_notes = [
        Note(title="Recipe Ideas", content="Try making pasta tonight", notebook_id=personal_notebook.id),
        Note(title="Book Recommendations", content="1984, Brave New World", notebook_id=personal_notebook.id),
        Note(title="Travel Plans", content="Visit Japan next year", notebook_id=personal_notebook.id),
    ]
    db.add_all(personal_notes)
    
    db.commit()
    
    # Refresh all objects
    for note in quick_notes + work_notes + personal_notes:
        db.refresh(note)
    
    return {
        "notebooks": [work_notebook, personal_notebook],
        "quick_notes": quick_notes,
        "work_notes": work_notes,
        "personal_notes": personal_notes,
        "all_notes": quick_notes + work_notes + personal_notes
    }