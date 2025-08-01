"""
Pydantic Schemas Package.

This __init__.py file makes the schema classes directly available
under the 'app.schemas' namespace, simplifying imports in other modules.

For example, instead of 'from app.schemas.note import NoteSchema',
you can use 'from app.schemas import NoteSchema' or, if you've imported
'from app import schemas', you can use 'schemas.NoteSchema'.
"""
from .note import (
    NoteCreate,
    NoteUpdate,
    NoteBase,
    NoteSchema
)
from .notebook import (
    NotebookCreate,
    NotebookUpdate,
    NotebookBase as NotebookSchemaBase, # Renaming to avoid conflict if a generic NotebookBase is needed
    NotebookSchema,
    NotebookSchemaWithNotes,
    NoteBase as NotebookNestedNoteBase # Renaming to avoid conflict with note.NoteBase
)
from .item import Item, PaginatedItemsResponse

# Optional: Define __all__ to specify what gets imported with 'from . import *'
__all__ = [
    "NoteCreate",
    "NoteUpdate",
    "NoteBase",
    "NoteSchema",
    "NotebookCreate",
    "NotebookUpdate",
    "NotebookSchemaBase",
    "NotebookSchema",
    "NotebookSchemaWithNotes",
    "NotebookNestedNoteBase",
    "Item",
    "PaginatedItemsResponse",
]
