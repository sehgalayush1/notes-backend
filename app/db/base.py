"""
SQLAlchemy Base Configuration.

This module initializes the declarative base for SQLAlchemy models
and serves as a central point to import all model definitions, ensuring
they are registered with SQLAlchemy's metadata.
"""
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import all models here to ensure they are registered with SQLAlchemy metadata
# For example:
# from ..models.note import Note
# from ..models.notebook import Notebook

# At this stage, we don't have the models in the correct relative path yet for this import style.
# We will adjust this if needed once the full structure is in place and we're creating tables.
# For now, the models themselves import this Base.
