"""
Pydantic Schemas for Notes.

This module defines the Pydantic models used for data validation
and serialization related to Note entities.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Schema for creating a new note
class NoteCreate(BaseModel):
    title: str
    content: Optional[str] = None
    notebook_id: Optional[int] = None

# Schema for updating an existing note
class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    notebook_id: Optional[int] = None # Allow moving a note or making it a quick note

# Base schema for a note (common attributes for responses)
class NoteBase(BaseModel):
    id: int
    title: str
    content: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    notebook_id: Optional[int] = None

# Schema for representing a note in responses
class NoteSchema(NoteBase):
    model_config = {"from_attributes": True}
