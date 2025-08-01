"""
Pydantic Schemas for combined items (Notes and Notebooks).

This module defines the Pydantic models used for data validation
and serialization for the /items/ endpoint, which lists both
standalone notes and notebooks with their nested notes.
"""
from pydantic import BaseModel, Field
from typing import Union, List
from datetime import datetime
from app.schemas.note import NoteSchema # For individual quick notes
from app.schemas.notebook import NotebookSchemaWithNotes # For notebooks with their notes

class Item(BaseModel):
    """
    Represents a single item in the combined list, which can be
    either a Note or a Notebook.
    """
    id: int = Field(..., description="Original ID of the note or notebook")
    item_type: str = Field(..., description="Type of the item: 'note' or 'notebook'")
    display_name: str = Field(..., description="Common field for sorting (maps to note.title or notebook.name)")
    created_at: datetime
    updated_at: datetime
    content: Union[NoteSchema, NotebookSchemaWithNotes] = Field(..., description="The actual data payload, either a Note or a NotebookWithNotes")

    model_config = {"from_attributes": True}

class PaginatedItemsResponse(BaseModel):
    """
    Response model for the /items/ endpoint, including pagination details.
    """
    items: List[Item]
    total: int
    limit: int
    skip: int
