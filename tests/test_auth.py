# tests/test_auth.py

import pytest
from hushh_mcp.auth.simple_auth import SimpleAuth

def test_user_registration():
    """Test user registration"""
    user_id = SimpleAuth.register_user("test@example.com", "password123", "Test User")
    assert user_id.startswith("user_")
    
    # Test duplicate registration
    with pytest.raises(ValueError, match="User already exists"):
        SimpleAuth.register_user("test@example.com", "password123", "Test User")

def test_user_login():
    """Test user login"""
    # Register user first
    user_id = SimpleAuth.register_user("login@example.com", "password123", "Login User")
    
    # Test successful login
    success, session_token, returned_user_id = SimpleAuth.login("login@example.com", "password123")
    assert success is True
    assert session_token is not None
    assert returned_user_id == user_id
    
    # Test failed login
    success, session_token, returned_user_id = SimpleAuth.login("login@example.com", "wrongpassword")
    assert success is False
    assert session_token == "Invalid password"
    assert returned_user_id is None

def test_session_validation():
    """Test session validation"""
    # Register and login
    user_id = SimpleAuth.register_user("session@example.com", "password123", "Session User")
    success, session_token, _ = SimpleAuth.login("session@example.com", "password123")
    
    # Test valid session
    valid, validated_user_id = SimpleAuth.validate_session(session_token)
    assert valid is True
    assert validated_user_id == user_id
    
    # Test invalid session
    valid, validated_user_id = SimpleAuth.validate_session("invalid_token")
    assert valid is False
    assert validated_user_id is None

def test_user_info_retrieval():
    """Test getting user information"""
    user_id = SimpleAuth.register_user("info@example.com", "password123", "Info User")
    
    user_info = SimpleAuth.get_user_info(user_id)
    assert user_info is not None
    assert user_info["email"] == "info@example.com"
    assert user_info["name"] == "Info User"
    assert user_info["user_id"] == user_id

def test_logout():
    """Test user logout"""
    # Register and login
    SimpleAuth.register_user("logout@example.com", "password123", "Logout User")
    success, session_token, _ = SimpleAuth.login("logout@example.com", "password123")
    
    # Logout
    logout_success = SimpleAuth.logout(session_token)
    assert logout_success is True
    
    # Verify session is invalid after logout
    valid, _ = SimpleAuth.validate_session(session_token)
    assert valid is False