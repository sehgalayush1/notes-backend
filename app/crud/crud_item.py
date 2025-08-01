"""
CRUD operations for combined items (Notes and Notebooks).

This module provides functions to fetch and structure data for the
/items/ endpoint, which combines quick notes and notebooks.
"""
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.models.note import Note as NoteModel
from app.models.notebook import Notebook as NotebookModel
from app.schemas.item import Item, PaginatedItemsResponse
from app.schemas.note import NoteSchema
from app.schemas.notebook import NotebookSchemaWithNotes, NoteBase as NotebookNestedNoteSchema

def get_all_items(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    sort_by: Optional[str] = "updated_at",
    sort_order: Optional[str] = "desc"
) -> PaginatedItemsResponse:
    """
    Retrieve a combined list of quick notes and notebooks (with their notes).
    Sorts and paginates the combined list.

    Args:
        db (Session): The database session.
        skip (int): Number of records to skip for pagination.
        limit (int): Maximum number of records to return.
        sort_by (Optional[str]): Field to sort by ("display_name", "created_at", "updated_at").
        sort_order (Optional[str]): Sort order ("asc" or "desc").

    Returns:
        PaginatedItemsResponse: An object containing the list of items and pagination details.
    """
    all_items_transformed: List[Item] = []

    # 1. Fetch quick notes (notes not in any notebook)
    quick_notes_query = db.query(NoteModel).filter(NoteModel.notebook_id.is_(None))
    quick_notes_db = quick_notes_query.all()

    for note_db_instance in quick_notes_db:
        note_content_schema = NoteSchema.model_validate(note_db_instance) # Updated
        all_items_transformed.append(
            Item(
                id=note_content_schema.id,
                item_type="note",
                display_name=note_content_schema.title,
                created_at=note_content_schema.created_at,
                updated_at=note_content_schema.updated_at,
                content=note_content_schema
            )
        )

    # 2. Fetch notebooks (and their notes, eager loaded)
    notebooks_query = db.query(NotebookModel).options(joinedload(NotebookModel.notes))
    notebooks_db = notebooks_query.all()

    for notebook_db_instance in notebooks_db:
        # Updated to use model_validate for nested notes
        notes_for_schema = [NotebookNestedNoteSchema.model_validate(n) for n in notebook_db_instance.notes]
        
        # NotebookSchemaWithNotes itself is instantiated directly, not from an ORM object in this step.
        # Its 'notes' field is populated with Pydantic models.
        # The from_attributes = True on NotebookSchemaWithNotes would apply if we did
        # NotebookSchemaWithNotes.model_validate(notebook_db_instance_with_loaded_notes)
        # but here we are constructing it field by field essentially, with 'notes' already being Pydantic models.
        # However, to be consistent and ensure all fields are correctly mapped if notebook_db_instance has more
        # than just id, name, created_at, updated_at, it's better to use model_validate here too.
        # The `notes` attribute in NotebookSchemaWithNotes expects List[NoteBase (Pydantic model)].
        # Our `notes_for_schema` is already List[NotebookNestedNoteSchema (Pydantic model)].
        # So, we can pass notebook_db_instance and Pydantic will handle the 'notes' field if it's
        # not directly on notebook_db_instance but rather loaded by SQLAlchemy.
        # Let's ensure NotebookSchemaWithNotes can correctly pick up the loaded `notes` relationship.
        # Pydantic V2's model_validate with from_attributes=True should handle SQLAlchemy's related objects.

        temp_notebook_data = {
            "id": notebook_db_instance.id,
            "name": notebook_db_instance.name,
            "created_at": notebook_db_instance.created_at,
            "updated_at": notebook_db_instance.updated_at,
            "notes": notes_for_schema # This is already a list of Pydantic models
        }
        notebook_content_schema = NotebookSchemaWithNotes.model_validate(temp_notebook_data)
        # An alternative, more direct way if NotebookSchemaWithNotes is set up for from_attributes
        # and notebook_db_instance.notes is correctly picked up:
        # notebook_content_schema = NotebookSchemaWithNotes.model_validate(notebook_db_instance)
        # For this to work, NotebookSchemaWithNotes must be able to map notebook_db_instance.notes (SQLAlchemy InstrumentedList)
        # to its `notes: List[NoteBase]` field, converting each element.
        # The current `notes_for_schema` pre-converts them.
        # The provided `schemas/notebook.py` has `notes: List[NoteBase] = []`
        # `NoteBase` in `schemas/notebook.py` has `from_attributes = True`.
        # So `NotebookSchemaWithNotes.model_validate(notebook_db_instance)` should work if `notebook_db_instance.notes`
        # is the loaded relationship.

        # Let's use the more direct Pydantic v2 way:
        notebook_content_schema = NotebookSchemaWithNotes.model_validate(notebook_db_instance)


        all_items_transformed.append(
            Item(
                id=notebook_content_schema.id,
                item_type="notebook",
                display_name=notebook_content_schema.name,
                created_at=notebook_content_schema.created_at,
                updated_at=notebook_content_schema.updated_at,
                content=notebook_content_schema
            )
        )

    # 3. Sort the combined list
    reverse_sort = sort_order == "desc"
    
    if sort_by == "display_name":
        all_items_transformed.sort(key=lambda x: x.display_name.lower(), reverse=reverse_sort)
    elif sort_by == "created_at":
        all_items_transformed.sort(key=lambda x: x.created_at, reverse=reverse_sort)
    elif sort_by == "updated_at": 
        all_items_transformed.sort(key=lambda x: x.updated_at, reverse=reverse_sort)
    else: 
        all_items_transformed.sort(key=lambda x: x.updated_at, reverse=reverse_sort) # Default fallback

    total_items = len(all_items_transformed)

    # 4. Paginate
    paginated_list = all_items_transformed[skip : skip + limit]

    return PaginatedItemsResponse(
        items=paginated_list,
        total=total_items,
        skip=skip,
        limit=limit
    )
