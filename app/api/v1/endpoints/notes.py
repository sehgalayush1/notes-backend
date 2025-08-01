"""
API Endpoints for Notes.

This module defines the FastAPI routes for CRUD operations on Notes,
and the combined /items/ endpoint.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app import crud
from app import schemas
from app.schemas.enums import NoteSortBy, SortOrder
from app.db.session import get_db

router = APIRouter()

@router.post("/", response_model=schemas.NoteSchema, status_code=status.HTTP_201_CREATED)
def create_note(
    note_in: schemas.NoteCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new note.
    A note can optionally be associated with a notebook_id.
    """
    if note_in.notebook_id:
        notebook = crud.notebook.get_notebook(db, notebook_id=note_in.notebook_id)
        if not notebook:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Notebook with id {note_in.notebook_id} not found.",
            )
    created_note = crud.note.create_note(db=db, note=note_in)
    return created_note

@router.get("/{note_id}/", response_model=schemas.NoteSchema)
def read_note(
    note_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific note by its ID.
    """
    db_note = crud.note.get_note(db, note_id=note_id)
    if db_note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return db_note

@router.put("/{note_id}/", response_model=schemas.NoteSchema)
def update_note(
    note_id: int,
    note_in: schemas.NoteUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing note.
    Allows updating title, content, and notebook_id.
    """
    db_note = crud.note.get_note(db, note_id=note_id)
    if db_note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")

    if note_in.notebook_id is not None and note_in.notebook_id != db_note.notebook_id:
        # Check if the new notebook_id is valid
        notebook = crud.notebook.get_notebook(db, notebook_id=note_in.notebook_id)
        if not notebook:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Notebook with id {note_in.notebook_id} not found. Cannot move note.",
            )
            
    updated_note = crud.note.update_note(db=db, note_id=note_id, note_update=note_in)
    return updated_note

@router.delete("/{note_id}/", response_model=schemas.NoteSchema)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a note.
    """
    db_note = crud.note.delete_note(db, note_id=note_id)
    if db_note is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return db_note

# The combined /items/ endpoint will be defined in a separate file or added here later
# For now, focusing on the direct Note CRUD.
# The plan was to have /items/ under notes, let's reconsider.
# The user said: "User can list all his notes and sort them based on title and date"
# and "the main list api should be in such a way that all quick notes and notebooks with their respective notes can be listed together"
# This suggests a top-level /items/ or /all-content/ endpoint rather than under /notes/ or /notebooks/.
# Let's create a separate router for this later or add it to the main API router.
# For now, we'll add a basic notes listing here.

@router.get("/", response_model=List[schemas.NoteSchema])
def read_notes(
    skip: int = 0,
    limit: int = 100,
    sort_by: Optional[NoteSortBy] = Query(None),
    sort_order: SortOrder = Query(SortOrder.ASC),
    notebook_id: Optional[int] = Query(None, description="Filter notes by notebook ID"),
    quick_notes_only: bool = Query(False, description="Set to true to fetch only notes not in any notebook"),
    db: Session = Depends(get_db)
):
    """
    Retrieve notes.
    - Supports pagination (`skip`, `limit`).
    - Supports sorting by `title`, `created_at`, `updated_at` in `asc` or `desc` order.
    - Can filter by `notebook_id`.
    - Can fetch only `quick_notes_only` (notes without a notebook_id).
    If `notebook_id` is provided, `quick_notes_only` is ignored.
    If neither is provided, all notes are returned.
    """
    notes = crud.note.get_notes(
        db,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
        notebook_id=notebook_id,
        include_quick_notes=quick_notes_only if notebook_id is None else False
    )
    return notes
