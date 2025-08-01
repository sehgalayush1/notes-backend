"""
Database Session Management.

This module provides utilities for creating and managing database sessions
using SQLAlchemy. It sets up the database engine based on the configured
DATABASE_URL.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..core.config import settings # Adjusted import path

# Create the SQLAlchemy engine
# PostgreSQL-specific optimizations
engine_args = {
    "pool_size": 20,           # Number of connections to maintain in the pool
    "max_overflow": 10,        # Maximum overflow connections
    "pool_timeout": 30,        # Timeout in seconds for getting connection from pool
    "pool_recycle": 3600,      # Recycle connections after 1 hour
    "pool_pre_ping": True,     # Validate connections before use
}

engine = create_engine(
    settings.DATABASE_URL,
    **engine_args
)

# Create a SessionLocal class, which will be used to create database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency to get a database session.
    This function will be used in FastAPI path operations to inject a session.
    It ensures the session is closed after the request is finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Optional: Function to create tables (can be called from main.py or a script)
# from .base import Base # This import needs to be correct relative to this file
# from ..models import note, notebook # Ensure models are imported to register with Base

def init_db():
    """
    Initializes the database by creating all tables defined in the models.
    This should typically be run once when the application starts or during setup.
    Make sure all models are imported somewhere so Base knows about them.
    """
    # To ensure models are registered with Base metadata before creating tables:
    # You need to import them. A common place is in db.base or here directly.
    # For now, we assume they are imported via db.base.py or will be handled
    # by a dedicated script/Alembic.
    from ..db.base import Base # Ensure Base is imported
    from ..models.note import Note # Explicitly import models
    from ..models.notebook import Notebook # Explicitly import models
    
    Base.metadata.create_all(bind=engine)
    print("Database tables created (if they didn't exist).")

# Example of how to call it (e.g., in main.py on startup, or a separate script):
# if __name__ == "__main__":
#     print("Initializing database...")
#     init_db()
#     print("Database initialization complete.")
