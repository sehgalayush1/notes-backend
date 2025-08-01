"""
CRUD (Create, Read, Update, Delete) operations for Notebooks.

This module provides functions to interact with the Notebook model in the
database, performing common database operations.
"""
from sqlalchemy.orm import Session
from typing import List, Optional

from ..models.notebook import Notebook as NotebookModel # SQLAlchemy model
from ..schemas.notebook import NotebookCreate, NotebookUpdate # Pydantic schemas

def get_notebook(db: Session, notebook_id: int) -> Optional[NotebookModel]:
    """
    Retrieve a single notebook by its ID.

    Args:
        db (Session): The database session.
        notebook_id (int): The ID of the notebook to retrieve.

    Returns:
        Optional[NotebookModel]: The notebook object if found, else None.
    """
    return db.query(NotebookModel).filter(NotebookModel.id == notebook_id).first()

def get_notebook_by_name(db: Session, name: str) -> Optional[NotebookModel]:
    """
    Retrieve a single notebook by its name.
    Useful for checking if a notebook with a given name already exists.

    Args:
        db (Session): The database session.
        name (str): The name of the notebook to retrieve.

    Returns:
        Optional[NotebookModel]: The notebook object if found, else None.
    """
    return db.query(NotebookModel).filter(NotebookModel.name == name).first()

def get_notebooks(db: Session, skip: int = 0, limit: int = 100) -> List[NotebookModel]:
    """
    Retrieve a list of notebooks, with optional pagination.

    Args:
        db (Session): The database session.
        skip (int): Number of records to skip (for pagination).
        limit (int): Maximum number of records to return (for pagination).

    Returns:
        List[NotebookModel]: A list of notebook objects.
    """
    return db.query(NotebookModel).offset(skip).limit(limit).all()

def create_notebook(db: Session, notebook: NotebookCreate) -> NotebookModel:
    """
    Create a new notebook.

    Args:
        db (Session): The database session.
        notebook (NotebookCreate): The Pydantic schema containing notebook data.

    Returns:
        NotebookModel: The created notebook object.
    """
    db_notebook = NotebookModel(name=notebook.name)
    db.add(db_notebook)
    db.commit()
    db.refresh(db_notebook)
    return db_notebook

def update_notebook(db: Session, notebook_id: int, notebook_update: NotebookUpdate) -> Optional[NotebookModel]:
    """
    Update an existing notebook.

    Args:
        db (Session): The database session.
        notebook_id (int): The ID of the notebook to update.
        notebook_update (NotebookUpdate): Pydantic schema with fields to update.

    Returns:
        Optional[NotebookModel]: The updated notebook object, or None if not found.
    """
    db_notebook = get_notebook(db, notebook_id=notebook_id)
    if db_notebook:
        update_data = notebook_update.model_dump(exclude_unset=True) # Pydantic v2
        for key, value in update_data.items():
            setattr(db_notebook, key, value)
        db.add(db_notebook)
        db.commit()
        db.refresh(db_notebook)
    return db_notebook

def delete_notebook(db: Session, notebook_id: int) -> Optional[NotebookModel]:
    """
    Delete a notebook.
    The cascade delete for notes associated with this notebook is handled
    by the SQLAlchemy relationship configuration in the Notebook model.

    Args:
        db (Session): The database session.
        notebook_id (int): The ID of the notebook to delete.

    Returns:
        Optional[NotebookModel]: The deleted notebook object, or None if not found.
    """
    db_notebook = get_notebook(db, notebook_id=notebook_id)
    if db_notebook:
        db.delete(db_notebook)
        db.commit()
    return db_notebook
