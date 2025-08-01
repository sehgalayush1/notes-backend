"""
Main application file for the FastAPI backend.

This file initializes the FastAPI application, sets up database connections,
and includes API routers.
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
import logging

# Adjust import paths to be relative to the 'backend' directory
# if 'main.py' is run directly using 'python app/main.py' from 'backend/'.
# Or, if using uvicorn from 'backend/' like 'uvicorn app.main:app',
# these imports should work as 'app.db...'
from app.db.session import init_db, SessionLocal, engine # Assuming app is in PYTHONPATH
from app.core.config import settings
from app.api.v1.api import api_router # Import the main API router

# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup event
    logger.info("Application startup: Initializing database...")
    try:
        init_db()
        logger.info("Database initialization complete (tables checked/created).")
    except Exception as e:
        logger.error(f"Error during database initialization: {e}")
        # Depending on the severity, you might want to prevent the app from starting
    yield
    # Shutdown event (if any needed in the future)
    logger.info("Application shutdown.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"/openapi.json", # Standard OpenAPI doc path
    lifespan=lifespan
)

@app.get("/")
async def root():
    """
    Root endpoint for the API.
    Provides a welcome message.
    """
    return {"message": f"Welcome to {settings.PROJECT_NAME}"}

# Include API routers
# The prefix for v1 routes can be defined in settings or directly here.
# For example, if settings.API_V1_STR = "/api/v1"
# app.include_router(api_router, prefix=settings.API_V1_STR)
# If no global prefix for v1, then:
app.include_router(api_router, prefix="/api/v1") # All v1 routes will be under /api/v1

# To run this application (from the 'backend' directory):
# uvicorn app.main:app --reload
