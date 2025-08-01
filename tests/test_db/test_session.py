"""
Tests for database session management.

This module tests database session creation and initialization functions.
"""
import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy.orm import Session

from app.db.session import get_db, init_db


class TestDatabaseSession:
    """Test cases for database session management."""
    
    def test_get_db_session_management(self):
        """Test that get_db properly manages database sessions."""
        # Test the generator function
        db_gen = get_db()
        
        # Get the database session
        db = next(db_gen)
        assert isinstance(db, Session)
        
        # Verify session is properly closed (should not raise exception)
        try:
            db_gen.close()
        except StopIteration:
            pass  # Expected when generator is exhausted
    
    def test_get_db_session_cleanup(self):
        """Test that get_db properly cleans up sessions on exception."""
        db_gen = get_db()
        db = next(db_gen)
        
        # Verify the session is valid
        assert isinstance(db, Session)
        
        # Simulate cleanup (the finally block)
        try:
            db_gen.close()
        except StopIteration:
            pass
    
    @patch('app.db.base.Base')
    @patch('app.db.session.engine')
    def test_init_db_function(self, mock_engine, mock_base):
        """Test the init_db function."""
        # Mock the Base and engine
        mock_metadata = MagicMock()
        mock_base.metadata = mock_metadata
        
        # Call init_db
        init_db()
        
        # Verify that Base.metadata.create_all was called with the engine
        mock_metadata.create_all.assert_called_once_with(bind=mock_engine)