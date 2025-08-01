# hushh_mcp/auth/simple_auth.py

import hashlib
import secrets
import time
from typing import Optional, Dict, Tuple
from hushh_mcp.types import UserID
from hushh_mcp.config import SECRET_KEY

# Simple in-memory user store (in production, use a database)
_users: Dict[str, Dict] = {}
_sessions: Dict[str, Dict] = {}

class SimpleAuth:
    """Simple authentication system for the hackathon"""
    
    @staticmethod
    def register_user(email: str, password: str, name: str) -> UserID:
        """Register a new user"""
        if email in _users:
            raise ValueError("User already exists")
        
        user_id = UserID(f"user_{hashlib.sha256(email.encode()).hexdigest()[:12]}")
        password_hash = hashlib.sha256((password + SECRET_KEY).encode()).hexdigest()
        
        _users[email] = {
            "user_id": user_id,
            "email": email,
            "name": name,
            "password_hash": password_hash,
            "created_at": int(time.time() * 1000)
        }
        
        return user_id
    
    @staticmethod
    def login(email: str, password: str) -> Tuple[bool, Optional[str], Optional[UserID]]:
        """Login user and return session token"""
        if email not in _users:
            return False, "User not found", None
        
        user = _users[email]
        password_hash = hashlib.sha256((password + SECRET_KEY).encode()).hexdigest()
        
        if user["password_hash"] != password_hash:
            return False, "Invalid password", None
        
        # Create session
        session_token = secrets.token_urlsafe(32)
        _sessions[session_token] = {
            "user_id": user["user_id"],
            "email": email,
            "created_at": int(time.time() * 1000),
            "expires_at": int(time.time() * 1000) + (24 * 60 * 60 * 1000)  # 24 hours
        }
        
        return True, session_token, user["user_id"]
    
    @staticmethod
    def validate_session(session_token: str) -> Tuple[bool, Optional[UserID]]:
        """Validate session token"""
        if session_token not in _sessions:
            return False, None
        
        session = _sessions[session_token]
        if int(time.time() * 1000) > session["expires_at"]:
            del _sessions[session_token]
            return False, None
        
        return True, session["user_id"]
    
    @staticmethod
    def get_user_info(user_id: UserID) -> Optional[Dict]:
        """Get user information"""
        for user_data in _users.values():
            if user_data["user_id"] == user_id:
                return {
                    "user_id": user_data["user_id"],
                    "email": user_data["email"],
                    "name": user_data["name"]
                }
        return None
    
    @staticmethod
    def logout(session_token: str) -> bool:
        """Logout user"""
        if session_token in _sessions:
            del _sessions[session_token]
            return True
        return False