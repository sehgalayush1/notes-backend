"""
Pydantic Schemas for Notebooks.

This module defines the Pydantic models used for data validation
and serialization related to Notebook entities. These schemas are
used by FastAPI for request bodies, response models, and OpenAPI
documentation.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

# Forward declaration for NoteSchema to handle circular dependencies
# This is not strictly needed here if NoteSchema is defined elsewhere and imported,
# but good practice if schemas are co-dependent and defined in separate files.
# For now, we'll define a minimal NoteBase for use in NotebookSchemaWithNotes.
# A more complete NoteSchema will be in note.py.

class NoteBase(BaseModel):
    """Basic schema for a note, used for nesting within notebook."""
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

# Schema for creating a new notebook
class NotebookCreate(BaseModel):
    name: str

# Schema for updating an existing notebook
class NotebookUpdate(BaseModel):
    name: Optional[str] = None

# Base schema for a notebook (common attributes)
class NotebookBase(BaseModel):
    id: int
    name: str
    created_at: datetime
    updated_at: datetime

# Schema for representing a notebook in responses (without its notes)
class NotebookSchema(NotebookBase):
    model_config = {"from_attributes": True}

# Schema for representing a notebook along with its notes
class NotebookSchemaWithNotes(NotebookBase):
    notes: List[NoteBase] = []
    model_config = {"from_attributes": True}
