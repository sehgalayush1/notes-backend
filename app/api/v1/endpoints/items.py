"""
API Endpoints for combined items (Notes and Notebooks).

This module defines the FastAPI route for the /items/ endpoint,
which provides a unified list of quick notes and notebooks.
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app import crud
from app.schemas.item import PaginatedItemsResponse
from app.schemas.enums import ItemSortBy, SortOrder
from app.db.session import get_db

router = APIRouter()

@router.get("/", response_model=PaginatedItemsResponse)
def read_items(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of items to skip for pagination."),
    limit: int = Query(100, ge=1, le=200, description="Maximum number of items to return per page."),
    sort_by: ItemSortBy = Query(
        ItemSortBy.UPDATED_AT,
        description="Field to sort items by. 'display_name' refers to note title or notebook name."
    ),
    sort_order: SortOrder = Query(
        SortOrder.DESC,
        description="Sort order: 'asc' for ascending, 'desc' for descending."
    )
):
    """
    Retrieve a combined list of quick notes and notebooks (with their notes).

    - Supports pagination (`skip`, `limit`).
    - Supports sorting by `display_name` (note's title or notebook's name),
      `created_at`, or `updated_at`.
    - `sort_order` can be `asc` or `desc`.
    """
    try:
        items_response = crud.item.get_all_items(
            db=db, skip=skip, limit=limit, sort_by=sort_by, sort_order=sort_order
        )
        return items_response
    except Exception as e:
        # Log the exception for debugging purposes if a logging system is in place
        # import logging
        # logging.exception("Error in read_items endpoint")
        raise HTTPException(status_code=500, detail=f"An internal server error occurred while retrieving items.")
