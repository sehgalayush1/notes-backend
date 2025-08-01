"""
SQLAlchemy model for Notes.

This module defines the 'Note' table structure, including its columns
and relationships.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from ..db.base import Base  # Adjusted import path

class Note(Base):
    """
    Represents a note in the application.

    Attributes:
        id (int): Primary key for the note.
        title (str): The title of the note.
        content (str): The main content of the note.
        created_at (datetime): Timestamp of when the note was created.
        updated_at (datetime): Timestamp of when the note was last updated.
        notebook_id (int, optional): Foreign key to the notebook this note
                                     belongs to. Can be null if it's a
                                     quick note not associated with any notebook.
        notebook (relationship): A relationship to the Notebook model.
    """
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    content = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    notebook_id = Column(Integer, ForeignKey("notebooks.id"), nullable=True)

    notebook = relationship("Notebook", back_populates="notes")

    def __repr__(self):
        return f"<Note(id={self.id}, title='{self.title}')>"
