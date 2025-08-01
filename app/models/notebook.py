"""
SQLAlchemy model for Notebooks.

This module defines the 'Notebook' table structure, including its columns
and relationships.
"""
from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import relationship
from ..db.base import Base  # Adjusted import path

class Notebook(Base):
    """
    Represents a notebook in the application.

    Attributes:
        id (int): Primary key for the notebook.
        name (str): The name of the notebook.
        created_at (datetime): Timestamp of when the notebook was created.
        updated_at (datetime): Timestamp of when the notebook was last updated.
        notes (relationship): A relationship to the Note model, representing
                              all notes contained within this notebook.
    """
    __tablename__ = "notebooks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    notes = relationship("Note", back_populates="notebook", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Notebook(id={self.id}, name='{self.name}')>"
