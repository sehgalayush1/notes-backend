"""
Main API Router for Version 1.

This module aggregates all the individual routers for different
resource types (e.g., notes, notebooks) under a single APIRouter
instance for version 1 of the API.
"""
from fastapi import APIRouter

# Import the endpoint routers
from .endpoints import notes, notebooks, items # Adjusted import path

api_router = APIRouter()

# Include the notes router
# All routes defined in notes.router will be prefixed with /notes
api_router.include_router(notes.router, prefix="/notes", tags=["Notes"])

# Include the notebooks router
# All routes defined in notebooks.router will be prefixed with /notebooks
api_router.include_router(notebooks.router, prefix="/notebooks", tags=["Notebooks"])

# Include the items router
# All routes defined in items.router will be prefixed with /items
api_router.include_router(items.router, prefix="/items", tags=["Items"])
