"""
CRUD (Create, Read, Update, Delete) operations for Notes.

This module provides functions to interact with the Note model in the
database, performing common database operations.
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Union, Any
from sqlalchemy import desc, asc

from ..models.note import Note as NoteModel # SQLAlchemy model
from ..schemas.note import NoteCreate, NoteUpdate # Pydantic schemas

def get_note(db: Session, note_id: int) -> Optional[NoteModel]:
    """
    Retrieve a single note by its ID.

    Args:
        db (Session): The database session.
        note_id (int): The ID of the note to retrieve.

    Returns:
        Optional[NoteModel]: The note object if found, else None.
    """
    return db.query(NoteModel).filter(NoteModel.id == note_id).first()

def get_notes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sort_by: Optional[str] = None,
    sort_order: Optional[str] = "asc",
    notebook_id: Optional[int] = None,
    include_quick_notes: bool = False # If true, includes notes with notebook_id=None
) -> List[NoteModel]:
    """
    Retrieve a list of notes, with optional pagination, sorting, and filtering.

    Args:
        db (Session): The database session.
        skip (int): Number of records to skip.
        limit (int): Maximum number of records to return.
        sort_by (Optional[str]): Field to sort by (e.g., "title", "created_at", "updated_at").
        sort_order (Optional[str]): "asc" or "desc".
        notebook_id (Optional[int]): Filter notes by a specific notebook ID.
                                     If None and include_quick_notes is False,
                                     this might imply no specific notebook filtering.
        include_quick_notes (bool): If True and notebook_id is None, fetches only quick notes.
                                    If True and notebook_id is specified, this flag is ignored.

    Returns:
        List[NoteModel]: A list of note objects.
    """
    query = db.query(NoteModel)

    if notebook_id is not None:
        query = query.filter(NoteModel.notebook_id == notebook_id)
    elif include_quick_notes: # Only applies if notebook_id is None
        query = query.filter(NoteModel.notebook_id.is_(None))
    # If notebook_id is None and include_quick_notes is False, all notes are fetched (subject to other filters)

    if sort_by:
        column = getattr(NoteModel, sort_by, None)
        if column:
            if sort_order == "desc":
                query = query.order_by(desc(column))
            else:
                query = query.order_by(asc(column))

    return query.offset(skip).limit(limit).all()


def create_note(db: Session, note: NoteCreate) -> NoteModel:
    """
    Create a new note.

    Args:
        db (Session): The database session.
        note (NoteCreate): The Pydantic schema containing note data.

    Returns:
        NoteModel: The created note object.
    """
    db_note = NoteModel(
        title=note.title,
        content=note.content,
        notebook_id=note.notebook_id
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

def update_note(db: Session, note_id: int, note_update: NoteUpdate) -> Optional[NoteModel]:
    """
    Update an existing note.

    Args:
        db (Session): The database session.
        note_id (int): The ID of the note to update.
        note_update (NoteUpdate): Pydantic schema with fields to update.

    Returns:
        Optional[NoteModel]: The updated note object, or None if not found.
    """
    db_note = get_note(db, note_id=note_id)
    if db_note:
        update_data = note_update.model_dump(exclude_unset=True) # Pydantic v2
        for key, value in update_data.items():
            setattr(db_note, key, value)
        db.add(db_note)
        db.commit()
        db.refresh(db_note)
    return db_note

def delete_note(db: Session, note_id: int) -> Optional[NoteModel]:
    """
    Delete a note.

    Args:
        db (Session): The database session.
        note_id (int): The ID of the note to delete.

    Returns:
        Optional[NoteModel]: The deleted note object, or None if not found.
    """
    db_note = get_note(db, note_id=note_id)
    if db_note:
        db.delete(db_note)
        db.commit()
    return db_note
