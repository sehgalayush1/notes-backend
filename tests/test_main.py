"""
Tests for the main FastAPI application.

This module tests the main application setup, lifecycle management,
and core endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from contextlib import asynccontextmanager

from app.main import app


class TestMainApplication:
    """Test cases for the main FastAPI application."""
    
    def test_app_creation(self):
        """Test that the FastAPI app is created with correct configuration."""
        assert app.title == "Notes API"
        assert app.openapi_url == "/openapi.json"
        # Lifespan is configured but not directly accessible for testing
    
    def test_root_endpoint(self):
        """Test the root endpoint returns welcome message."""
        with TestClient(app) as client:
            response = client.get("/")
            assert response.status_code == 200
            
            data = response.json()
            assert "message" in data
            assert "Welcome to Notes API" in data["message"]
    
    def test_api_router_included(self):
        """Test that API v1 routes are properly included."""
        with TestClient(app) as client:
            # Test that v1 routes are accessible
            response = client.get("/api/v1/notes/")
            # Should return 200 (empty list) or redirect, not 404
            assert response.status_code in [200, 422]  # 422 might occur due to validation
    
    @patch('app.main.init_db')
    @patch('app.main.logger')
    def test_lifespan_startup_success(self, mock_logger, mock_init_db):
        """Test successful application startup."""
        # Mock init_db to succeed
        mock_init_db.return_value = None
        
        # Create a test client which will trigger lifespan
        with TestClient(app) as client:
            # Verify init_db was called
            mock_init_db.assert_called_once()
            
            # Verify logging messages
            mock_logger.info.assert_any_call("Application startup: Initializing database...")
            mock_logger.info.assert_any_call("Database initialization complete (tables checked/created).")
    
    @patch('app.main.init_db')
    @patch('app.main.logger')
    def test_lifespan_startup_failure(self, mock_logger, mock_init_db):
        """Test application startup with database initialization failure."""
        # Mock init_db to raise an exception
        mock_init_db.side_effect = Exception("Database connection failed")
        
        # Create a test client which will trigger lifespan
        with TestClient(app) as client:
            # Verify init_db was called
            mock_init_db.assert_called_once()
            
            # Verify error logging
            mock_logger.info.assert_any_call("Application startup: Initializing database...")
            mock_logger.error.assert_called_once()
            
            # Check that error message contains the exception
            error_call_args = mock_logger.error.call_args[0][0]
            assert "Error during database initialization" in error_call_args
            assert "Database connection failed" in error_call_args
    
    @patch('app.main.logger')
    def test_lifespan_shutdown(self, mock_logger):
        """Test application shutdown logging."""
        with TestClient(app) as client:
            pass  # Context manager exit will trigger shutdown
        
        # Verify shutdown logging
        mock_logger.info.assert_any_call("Application shutdown.")
    
    @patch('app.main.init_db')
    @patch('app.main.logger')
    def test_lifespan_full_cycle(self, mock_logger, mock_init_db):
        """Test complete application lifecycle (startup and shutdown)."""
        mock_init_db.return_value = None
        
        with TestClient(app) as client:
            # Test that the app is functional during its lifecycle
            response = client.get("/")
            assert response.status_code == 200
        
        # Verify both startup and shutdown were logged
        mock_logger.info.assert_any_call("Application startup: Initializing database...")
        mock_logger.info.assert_any_call("Database initialization complete (tables checked/created).")
        mock_logger.info.assert_any_call("Application shutdown.")
    
    def test_openapi_documentation_accessible(self):
        """Test that OpenAPI documentation is accessible."""
        with TestClient(app) as client:
            # Test OpenAPI JSON endpoint
            response = client.get("/openapi.json")
            assert response.status_code == 200
            
            openapi_data = response.json()
            assert "openapi" in openapi_data
            assert "info" in openapi_data
            assert openapi_data["info"]["title"] == "Notes API"
    
    def test_docs_endpoints_accessible(self):
        """Test that documentation endpoints are accessible."""
        with TestClient(app) as client:
            # Test Swagger UI
            response = client.get("/docs")
            assert response.status_code == 200
            assert "text/html" in response.headers.get("content-type", "")
            
            # Test ReDoc
            response = client.get("/redoc")
            assert response.status_code == 200
            assert "text/html" in response.headers.get("content-type", "")


class TestApplicationIntegration:
    """Integration tests for the full application."""
    
    def test_api_endpoints_integration(self):
        """Test that main API endpoints are properly integrated."""
        with TestClient(app) as client:
            # Test notes endpoint
            response = client.get("/api/v1/notes/")
            assert response.status_code == 200
            
            # Test notebooks endpoint
            response = client.get("/api/v1/notebooks/")
            assert response.status_code == 200
            
            # Test items endpoint
            response = client.get("/api/v1/items/")
            assert response.status_code == 200
    
    def test_application_settings_integration(self):
        """Test that application uses settings correctly."""
        from app.core.config import settings
        
        # Verify the app title matches settings
        assert app.title == settings.PROJECT_NAME
    
    @patch('app.main.init_db')
    def test_database_initialization_during_startup(self, mock_init_db):
        """Test that database initialization is called during app startup."""
        mock_init_db.return_value = None
        
        with TestClient(app):
            # Just creating the client should trigger startup
            pass
        
        # Verify init_db was called exactly once
        mock_init_db.assert_called_once()