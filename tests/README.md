# Notes App - Test Suite

This directory contains a comprehensive test suite for the Notes App backend service, built with pytest and designed for fast, reliable testing using PostgreSQL test databases.

## Overview

The test suite provides complete coverage of the Notes App functionality including:

- **API Endpoints**: Full HTTP request/response testing
- **CRUD Operations**: Database operation testing with PostgreSQL
- **Model Behavior**: SQLAlchemy model testing
- **Integration Workflows**: End-to-end scenario testing
- **Error Handling**: Comprehensive error condition testing

## Project Structure

```
backend/
├── pytest.ini                 # Pytest configuration (backend root)
├── tests/                      # Test directory
│   ├── __init__.py             # Test package initialization
│   ├── conftest.py             # Shared fixtures and configuration
│   ├── README.md               # This documentation
│   ├── test_integration.py     # Integration and workflow tests
│   ├── test_main.py            # FastAPI application lifecycle tests
│   ├── test_api/               # API endpoint tests
│   │   ├── __init__.py
│   │   ├── test_notes_api.py   # Notes endpoint tests
│   │   ├── test_notebooks_api.py # Notebooks endpoint tests
│   │   └── test_items_api.py   # Items (unified view) endpoint tests
│   ├── test_crud/              # CRUD operation tests
│   │   ├── __init__.py
│   │   ├── test_crud_note.py   # Note CRUD tests
│   │   └── test_crud_item.py   # Item CRUD tests (unified view)
│   ├── test_db/                # Database management tests
│   │   ├── __init__.py
│   │   └── test_session.py     # Database session and initialization tests
│   ├── test_models/            # Model behavior tests
│   │   ├── __init__.py
│   │   └── test_note_model.py  # Note model tests
│   └── utils/                  # Test utilities
│       ├── __init__.py
│       ├── factories.py        # Test data factories
│       └── helpers.py          # Test helper functions
└── app/                        # Application code
    └── ...
```

## Key Features

### 🚀 Fast & Isolated
- **PostgreSQL Test Database**: Each test gets a fresh database state with automatic cleanup
- **Real Database Testing**: Uses the same database engine as production
- **Parallel Execution**: Tests can run in parallel safely with proper isolation

### 🔍 Comprehensive Coverage
- **All API Endpoints**: Complete HTTP behavior testing with **100% code coverage**
- **Database Operations**: CRUD, filtering, sorting, pagination
- **Error Scenarios**: 404s, validation errors, constraint violations
- **Enum Validation**: Robust query parameter validation with proper error responses
- **Integration Workflows**: Real user scenarios
- **Application Lifecycle**: Complete FastAPI startup/shutdown testing
- **Database Session Management**: Connection handling and cleanup testing

### 🛠️ Developer Friendly
- **Clear Test Names**: Self-documenting test descriptions
- **Helpful Assertions**: Detailed error messages on failures
- **Modular Fixtures**: Reusable test data and setup
- **Coverage Reports**: Track test coverage metrics

## Recent Improvements

### Enhanced API Validation
- **Enum-Based Validation**: Query parameters now use Python Enum classes for robust validation
- **Proper Error Responses**: Invalid sort parameters return 422 validation errors
- **Type Safety**: Strong typing with `SortOrder`, `NoteSortBy`, and `ItemSortBy` enums

### Test Reliability
- **SQLAlchemy Compatibility**: Fixed raw SQL execution with proper `text()` wrapper
- **Timestamp Testing**: Resolved timing-sensitive test assertions
- **Coverage Achievement**: **100% code coverage** - all application code is tested
- **Complete Test Suite**: 109 tests covering every line of production code

## Running Tests

### Prerequisites

**1. Install test dependencies:**
```bash
cd backend
poetry install  # Installs dev dependencies including pytest
```

**2. Set up PostgreSQL test database:**
```bash
# Make sure PostgreSQL is running, then create test database
psql -U postgres -f scripts/setup_test_db.sql
```

This creates:
- Test database: `notes_test`
- Test user: `notes_user` with password `notes_password`
- Proper permissions for testing

### Basic Usage

Run all tests (from backend directory):
```bash
pytest
```

Run with verbose output:
```bash
pytest -v
```

Run specific test categories:
```bash
# API tests only
pytest tests/test_api/

# Integration tests only  
pytest tests/test_integration.py

# Specific test file
pytest tests/test_api/test_notes_api.py

# Specific test method
pytest tests/test_api/test_notes_api.py::TestNotesAPI::test_create_note_quick
```

### Coverage Reports

Generate coverage report:
```bash
pytest --cov=app --cov-report=html
```

View coverage in browser:
```bash
open htmlcov/index.html
```

### Advanced Options

Run tests with coverage and fail if below 100%:
```bash
pytest --cov=app --cov-fail-under=100
```

Run only fast tests (skip slow integration tests):
```bash
pytest -m "not slow"
```

Stop on first failure:
```bash
pytest -x
```

## Test Categories

### API Tests (`test_api/`)

Test HTTP endpoints with complete request/response validation:

- **Notes API** (`test_notes_api.py`):
  - CRUD operations (Create, Read, Update, Delete)
  - Query parameters (filtering, sorting, pagination)
  - Validation errors and edge cases
  - Note-notebook relationships

- **Notebooks API** (`test_notebooks_api.py`):
  - Notebook management operations
  - Cascade delete behavior
  - Nested note relationships
  - Error handling

- **Items API** (`test_items_api.py`):
  - Unified timeline view
  - Mixed content sorting with enum validation
  - Advanced pagination
  - Complex filtering scenarios
  - Robust query parameter validation

### CRUD Tests (`test_crud/`)

Test database operations directly:

- **Note CRUD** (`test_crud_note.py`):
  - Database create, read, update, delete
  - Query filtering and sorting
  - Pagination logic
  - Data integrity

- **Item CRUD** (`test_crud_item.py`):
  - Combined notes and notebooks retrieval
  - Complex sorting with fallback handling
  - Pagination for mixed content types
  - Edge cases and empty database scenarios

### Model Tests (`test_models/`)

Test SQLAlchemy model behavior:

- **Note Model** (`test_note_model.py`):
  - Model creation and validation
  - Relationship handling
  - Constraint enforcement
  - Timestamp behavior

### Application Tests (`test_main.py`)

Test FastAPI application lifecycle and configuration:

- **Application Creation**: FastAPI app instantiation and configuration
- **Startup/Shutdown Events**: Database initialization and cleanup
- **API Router Integration**: Endpoint routing and middleware
- **Documentation Endpoints**: OpenAPI and ReDoc accessibility
- **Error Handling**: Application-level error scenarios

### Database Tests (`test_db/`)

Test database session management and initialization:

- **Session Management** (`test_session.py`):
  - Database connection handling
  - Session cleanup and lifecycle
  - Database initialization functions
  - Mock testing for database operations

### Integration Tests (`test_integration.py`)

Test complete user workflows:

- **Complete Workflows**: End-to-end user scenarios
- **Cascade Operations**: Complex database relationships
- **Error Handling**: Comprehensive error scenarios
- **Data Consistency**: Cross-operation data integrity

## Test Data & Fixtures

### Shared Fixtures (`conftest.py`)

- `test_db`: Fresh PostgreSQL test database session per test
- `client`: FastAPI test client with database override
- `sample_notebook`: Pre-created notebook for testing
- `sample_note`: Pre-created note for testing
- `sample_note_in_notebook`: Note associated with notebook
- `sample_notebook_with_notes`: Notebook containing multiple notes
- `multiple_notes`: Set of notes for pagination/sorting tests
- `multiple_notebooks`: Set of notebooks for testing

### Test Factories (`utils/factories.py`)

Factory functions for creating realistic test data:

```python
# Create test notebook
notebook = create_notebook_in_db(db, name="Test Notebook")

# Create test note
note = create_note_in_db(db, title="Test Note", content="Content")

# Create notebook with multiple notes
notebook = create_notebook_with_notes(db, note_count=5)

# Create mixed test data
data = create_mixed_notes_and_notebooks(db)
```

### Helper Functions (`utils/helpers.py`)

Utility functions for common test operations:

```python
# Assert response status with detailed errors
assert_response_status(response, 200)

# Assert pagination response structure
assert_pagination_response(data, expected_total=10)

# Assert model timestamps are valid
assert_timestamps_valid(note)

# Create comprehensive test dataset
data = create_test_data_set(db)
```

## Writing New Tests

### Test Naming Convention

- **Files**: `test_*.py`
- **Classes**: `Test*` (e.g., `TestNotesAPI`)
- **Methods**: `test_*` (e.g., `test_create_note_success`)

### Example Test Structure

```python
class TestNotesAPI:
    """Test cases for Notes API endpoints."""
    
    def test_create_note_success(self, client):
        """Test successful note creation."""
        note_data = {"title": "Test Note", "content": "Content"}
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 201)
        
        data = response.json()
        assert data["title"] == "Test Note"
        assert data["content"] == "Content"
        assert "id" in data
    
    def test_create_note_validation_error(self, client):
        """Test note creation with validation errors."""
        note_data = {}  # Missing required title
        
        response = client.post("/api/v1/notes/", json=note_data)
        assert_response_status(response, 422)
    
    def test_invalid_sort_parameters(self, client):
        """Test API validation with invalid enum values."""
        response = client.get("/api/v1/notes/?sort_by=invalid_field")
        assert_response_status(response, 422)  # Enum validation error
```

### Best Practices

1. **One Assertion Per Concept**: Test one thing at a time
2. **Clear Test Names**: Describe what is being tested
3. **Arrange-Act-Assert**: Structure tests clearly
4. **Use Fixtures**: Leverage shared test data
5. **Test Edge Cases**: Include error conditions and validation errors
6. **Mock External Dependencies**: Keep tests isolated
7. **Test Enum Validation**: Verify proper 422 responses for invalid enum values

## Configuration

### Pytest Configuration (`../pytest.ini`)

The pytest configuration is located in the backend root directory and includes:

- Test discovery patterns
- Coverage settings (90% minimum)
- Output formatting
- Test markers for categorization
- HTML coverage report generation

### Test Dependencies (`../pyproject.toml`)

Test dependencies are defined in the dev dependencies section:

- `pytest`: Testing framework
- `pytest-asyncio`: Async test support
- `httpx`: HTTP client for FastAPI testing
- `pytest-cov`: Coverage reporting
- `factory-boy`: Test data factories

### Test Coverage Breakdown

**Current coverage status: 100% overall** 🎯

- **100% Coverage**: All application modules including:
  - API endpoints (notes, notebooks, items)
  - CRUD operations (notes, notebooks, items)
  - Database models and schemas
  - Database session management
  - FastAPI application lifecycle
  - Configuration and settings
  - Error handling and validation

## Continuous Integration

The test suite is designed for CI/CD environments:

```yaml
# Example GitHub Actions workflow
- name: Install Dependencies
  run: |
    cd backend
    poetry install
    
- name: Run Tests
  run: |
    cd backend
    pytest --cov=app --cov-report=xml
    
- name: Upload Coverage
  uses: codecov/codecov-action@v1
  with:
    file: ./backend/coverage.xml
```

## Test Performance

### Typical Performance

- **Individual Tests**: 10-50ms each
- **Full Suite**: ~6 seconds (109 tests)
- **Test Count**: 109 tests with **100% code coverage**
- **Database**: PostgreSQL test database with automatic cleanup
- **Parallelization**: Fully supported

### Optimization Tips

- Use fixtures for expensive setup
- Mark slow tests with `@pytest.mark.slow`
- Leverage pytest-xdist for parallel execution
- Keep database operations minimal

## Troubleshooting

### Common Issues

**Import Errors**: Ensure you're in the backend directory:
```bash
cd backend && pytest
```

**Database Errors**: Check that models are imported in conftest.py

**Fixture Errors**: Verify fixture dependencies and scopes

**Coverage Issues**: Ensure all source files are included in coverage

### Debug Mode

Run tests in debug mode with detailed output:
```bash
pytest -vvv --tb=long --capture=no
```

Add debugging breakpoints:
```python
import pytest; pytest.set_trace()
```

## Contributing

When adding new features to the Notes App:

1. **Write Tests First**: TDD approach recommended
2. **Update Fixtures**: Add new test data as needed
3. **Test All Scenarios**: Include success and error cases
4. **Update Documentation**: Keep this README current
5. **Check Coverage**: Maintain high test coverage

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)
- [Factory Boy](https://factoryboy.readthedocs.io/)