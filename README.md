# Notes App - Backend Service

This directory contains the backend service for the Notes application, built with Python, FastAPI, and SQLAlchemy.

## Project Overview

The backend provides a RESTful API for managing notes and notebooks. Key features include:

-   Creating, reading, updating, and deleting notebooks.
-   Creating, reading, updating, and deleting notes.
-   Associating notes with notebooks or creating "quick notes" (not tied to a specific notebook).
-   Listing all notes, with sorting and filtering capabilities.
-   Listing all notebooks, with their associated notes.

## Tech Stack

-   **Python 3.12+**
-   **FastAPI**: For building the RESTful API.
-   **SQLAlchemy**: For ORM (Object-Relational Mapping) and database interaction.
-   **Pydantic**: For data validation and serialization.
-   **PostgreSQL**: Primary database for production and development.
-   **Poetry**: For dependency management.
-   **Uvicorn**: As the ASGI server to run the FastAPI application.

## Setup and Installation

1.  **Prerequisites**:
    *   Python 3.12 or higher.
    *   Poetry (Python dependency manager).
    *   PostgreSQL 12+ installed and running.

2.  **PostgreSQL Installation**:
    ```bash
    # Ubuntu/Debian
    sudo apt update
    sudo apt install postgresql postgresql-contrib
    
    # macOS with Homebrew
    brew install postgresql
    brew services start postgresql
    
    # Start PostgreSQL service (Ubuntu/Debian)
    sudo systemctl start postgresql
    sudo systemctl enable postgresql
    ```

3.  **Database Setup**:
    Create the database and user using the provided script:
    ```bash
    # Run the setup script as postgres superuser
    sudo -u postgres psql -f scripts/setup_postgres.sql
    ```
    
    This creates:
    - Database: `notes_app`
    - User: `notes_user`
    - Password: `notes_password`

4.  **Environment Configuration**:
    Copy the example environment file and configure your database connection:
    ```bash
    cp .env.example .env
    ```
    
    The default configuration should work with the database setup above. For custom configurations, edit `.env`:
    ```bash
    POSTGRES_USER=your_user
    POSTGRES_PASSWORD=your_password
    POSTGRES_HOST=localhost
    POSTGRES_PORT=5432
    POSTGRES_DB=your_database
    ```

5.  **Install Dependencies**:
    Navigate to the `backend` directory (if not already there) and run:
    ```bash
    poetry install
    ```
    This will create a virtual environment and install all necessary packages including PostgreSQL drivers.

6.  **Activate Virtual Environment**:
    To activate the virtual environment managed by Poetry, run from the `backend` directory:
    ```bash
    poetry shell
    ```

7.  **Database Initialization**:
    The database tables are automatically created (if they don't exist) when the FastAPI application starts. Make sure PostgreSQL is running and the database is accessible.

## Running the Application

From the `backend` directory, with the Poetry virtual environment activated, run the Uvicorn server:

```bash
uvicorn app.main:app --reload
```

-   `app.main:app`: Points to the FastAPI application instance (`app`) in the `app/main.py` file.
-   `--reload`: Enables auto-reloading the server when code changes are detected (useful for development).

The API will typically be available at `http://127.0.0.1:8000`.

## API Documentation

Once the application is running, interactive API documentation (Swagger UI) is available at:
`http://127.0.0.1:8000/docs`

Alternative API documentation (ReDoc) is available at:
`http://127.0.0.1:8000/redoc`

## API Endpoints Summary

All endpoints are prefixed with `/api/v1`.

### Notebooks (`/api/v1/notebooks`)

-   `POST /`: Create a new notebook.
-   `GET /`: List all notebooks.
-   `GET /{notebook_id}/`: Get a specific notebook and its notes.
-   `PUT /{notebook_id}/`: Update a notebook's name.
-   `DELETE /{notebook_id}/`: Delete a notebook (and its associated notes).

### Notes (`/api/v1/notes`)

-   `POST /`: Create a new note.
-   `GET /`: List notes with filtering and sorting options.
    -   Query Parameters: `skip`, `limit`, `sort_by` (`title`, `created_at`, `updated_at`), `sort_order` (`asc`, `desc`), `notebook_id`, `quick_notes_only`.
-   `GET /{note_id}/`: Get a specific note by ID.
-   `PUT /{note_id}/`: Update a note.
-   `DELETE /{note_id}/`: Delete a note.

### Items (`/api/v1/items`)

-   `GET /`: Get a combined list of quick notes and notebooks with their notes.
    -   Query Parameters: `skip`, `limit`, `sort_by` (`display_name`, `created_at`, `updated_at`), `sort_order` (`asc`, `desc`).
    -   Returns a unified timeline view of all content with pagination support.

### Root

-   `GET /`: Welcome message.
-   `GET /docs`: Swagger UI for API documentation.
-   `GET /redoc`: ReDoc API documentation.

## Project Structure

```
backend/
├── app/                  # Main application code
│   ├── __init__.py
│   ├── api/              # API endpoint definitions
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── api.py        # Aggregates v1 endpoint routers
│   │       └── endpoints/    # Individual resource routers
│   │           ├── __init__.py
│   │           ├── items.py
│   │           ├── notes.py
│   │           └── notebooks.py
│   ├── core/             # Configuration, settings
│   │   ├── __init__.py
│   │   └── config.py
│   ├── crud/             # Database CRUD operations
│   │   ├── __init__.py
│   │   ├── crud_item.py
│   │   ├── crud_note.py
│   │   └── crud_notebook.py
│   ├── db/               # Database setup and session management
│   │   ├── __init__.py
│   │   ├── base.py         # SQLAlchemy Base
│   │   └── session.py      # DB engine and session handling
│   ├── main.py           # FastAPI application instantiation and main setup
│   ├── models/           # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── note.py
│   │   └── notebook.py
│   └── schemas/          # Pydantic schemas for data validation/serialization
│       ├── __init__.py
│       ├── item.py
│       ├── note.py
│       └── notebook.py
├── tests/                # Unit and integration tests (to be added)
├── .env                  # Environment variables (POSTGRES_USER, POSTGRES_PASSWORD, etc.)
├── .gitignore
├── poetry.lock
├── pyproject.toml        # Poetry project configuration and dependencies
└── README.md             # This file
```

## Key Features

### Unified Timeline View
The `/api/v1/items` endpoint provides a sophisticated combined view that merges quick notes and notebooks into a single, sortable timeline. This allows users to see all their content in chronological order regardless of organization structure.

### Flexible Note Organization
Notes can exist as standalone "quick notes" or be organized within notebooks. Notes can be dynamically moved between notebooks or converted to quick notes, providing maximum flexibility in content organization.

### Advanced Filtering and Sorting
The API supports comprehensive filtering and sorting across all endpoints:
- Filter notes by notebook or get quick notes only
- Sort by title, creation date, or last updated time
- Ascending/descending order support
- Pagination for large datasets

## Development Workflow

### Database Management

**Starting Fresh:**
If you need to reset the database completely:
```bash
# Drop and recreate the database
sudo -u postgres psql -c "DROP DATABASE IF EXISTS notes_app;"
sudo -u postgres psql -f scripts/setup_postgres.sql
```

**Checking Database Status:**
```bash
# Check PostgreSQL service status
sudo systemctl status postgresql

# Connect to database directly
PGPASSWORD=notes_password psql -U notes_user -d notes_app -h localhost

# List tables
PGPASSWORD=notes_password psql -U notes_user -d notes_app -h localhost -c "\dt"
```

**Environment Variables:**
The application reads database configuration from individual environment variables loaded from a `.env` file:
```bash
cp .env.example .env
# Edit .env with your database credentials:
# POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB
```

### Dependencies

**Core Dependencies:**
- `psycopg2-binary`: PostgreSQL adapter for Python
- `python-dotenv`: Environment variable loading from .env files
- `sqlalchemy`: ORM framework
- `fastapi`: Web framework
- `uvicorn`: ASGI server

**Updating Dependencies:**
```bash
# Add new dependency
poetry add package-name

# Update lock file after manual pyproject.toml edits
poetry lock

# Install updated dependencies
poetry install
```

### Performance Considerations

**PostgreSQL Configuration:**
The application is configured with optimized connection pooling:
- Pool size: 20 connections
- Max overflow: 10 connections
- Pool timeout: 30 seconds
- Connection recycling: 1 hour
- Pre-ping validation enabled

**For Production:**
- Use environment variables for database credentials
- Enable SSL connections: `?sslmode=require`
- Consider connection pooling tools like pgBouncer for high-traffic scenarios
- Monitor database performance and tune PostgreSQL settings as needed

## Future Enhancements

-   User authentication and authorization.
-   Full-text search capabilities across note content (PostgreSQL full-text search).
-   Database migrations with Alembic.
-   Comprehensive unit and integration tests.
-   Note tagging and categorization system.
-   Export functionality (PDF, Markdown, etc.).
-   Advanced PostgreSQL features (JSON columns, arrays, custom types).
