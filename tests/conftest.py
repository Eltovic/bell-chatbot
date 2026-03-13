import pytest
import os
from pathlib import Path

# Ensure we're using test config
os.environ.setdefault("ENVIRONMENT", "test")

@pytest.fixture
def test_session_id():
    """Provide a test session ID"""
    return "test-session-123"

@pytest.fixture
def test_password():
    """Provide the test admin password"""
    return "changeme123"
