"""
API Endpoints for Notebooks.

This module defines the FastAPI routes for CRUD operations on Notebooks.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app import crud
from app import schemas
from app.db.session import get_db

router = APIRouter()

@router.post("/", response_model=schemas.NotebookSchema, status_code=status.HTTP_201_CREATED)
def create_notebook(
    notebook_in: schemas.NotebookCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new notebook.

    - **name**: Each notebook must have a unique name. (This check can be added)
    """
    # Optional: Check if notebook with the same name already exists
    # existing_notebook = crud.notebook.get_notebook_by_name(db, name=notebook_in.name)
    # if existing_notebook:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="Notebook with this name already exists.",
    #     )
    created_notebook = crud.notebook.create_notebook(db=db, notebook=notebook_in)
    return created_notebook

@router.get("/", response_model=List[schemas.NotebookSchema])
def read_notebooks(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Retrieve all notebooks.
    Supports pagination using `skip` and `limit` query parameters.
    """
    notebooks = crud.notebook.get_notebooks(db, skip=skip, limit=limit)
    return notebooks

@router.get("/{notebook_id}/", response_model=schemas.NotebookSchemaWithNotes)
def read_notebook(
    notebook_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific notebook by its ID, including its notes.
    """
    db_notebook = crud.notebook.get_notebook(db, notebook_id=notebook_id)
    if db_notebook is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notebook not found")
    # The NotebookSchemaWithNotes expects notes to be populated.
    # SQLAlchemy lazy loads notes by default, so they should be accessible.
    return db_notebook

@router.put("/{notebook_id}/", response_model=schemas.NotebookSchema)
def update_notebook(
    notebook_id: int,
    notebook_in: schemas.NotebookUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing notebook's name.
    """
    db_notebook = crud.notebook.get_notebook(db, notebook_id=notebook_id)
    if db_notebook is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notebook not found")
    
    # Optional: Check if new name conflicts with an existing notebook
    # if notebook_in.name and notebook_in.name != db_notebook.name:
    #     existing_notebook = crud.notebook.get_notebook_by_name(db, name=notebook_in.name)
    #     if existing_notebook:
    #         raise HTTPException(
    #             status_code=status.HTTP_400_BAD_REQUEST,
    #             detail="Another notebook with this name already exists.",
    #         )
            
    updated_notebook = crud.notebook.update_notebook(db=db, notebook_id=notebook_id, notebook_update=notebook_in)
    return updated_notebook

@router.delete("/{notebook_id}/", response_model=schemas.NotebookSchema)
def delete_notebook(
    notebook_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a notebook. This will also delete all notes within this notebook
    due to the cascade rule defined in the SQLAlchemy model.
    """
    db_notebook = crud.notebook.delete_notebook(db, notebook_id=notebook_id)
    if db_notebook is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notebook not found")
    return db_notebook
