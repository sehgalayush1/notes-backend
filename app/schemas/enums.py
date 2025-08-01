"""
Enum definitions for API validation.

This module defines enums used for query parameter validation
in the API endpoints.
"""
from enum import Enum


class SortOrder(str, Enum):
    """Enum for sort order values."""
    ASC = "asc"
    DESC = "desc"


class NoteSortBy(str, Enum):
    """Enum for note sorting fields."""
    TITLE = "title"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"


class ItemSortBy(str, Enum):
    """Enum for item sorting fields."""
    DISPLAY_NAME = "display_name"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"