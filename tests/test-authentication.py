#!/usr/bin/env python3
"""
Authentication System Tests
Comprehensive test suite for the new authentication system
"""

import pytest
import asyncio
import jwt
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

# Import the authentication service
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ai-backend'))

from app.services.auth_service import auth_service, UserCreate, UserLogin, UserRole, Permission
from app.middleware.auth_middleware import auth_middleware

class TestAuthService:
    """Test cases for the authentication service"""
    
    def setup_method(self):
        """Setup before each test"""
        # Clear any existing data
        auth_service.users.clear()
        auth_service.sessions.clear()
        auth_service.refresh_tokens.clear()
        auth_service.failed_attempts.clear()
        auth_service.lockouts.clear()
    
    def test_user_registration(self):
        """Test user registration functionality"""
        # Test data
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            password="securepassword123",
            role=UserRole.PATIENT,
            preferred_language="en"
        )
        
        # Register user
        result = asyncio.run(auth_service.register_user(user_data))
        
        # Assertions
        assert result.success is True
        assert result.user.email == "test@example.com"
        assert result.user.username == "testuser"
        assert result.user.role == UserRole.PATIENT
        assert result.access_token is not None
        assert result.refresh_token is not None
        assert len(result.permissions) > 0
    
    def test_user_login(self):
        """Test user login functionality"""
        # First register a user
        user_data = UserCreate(
            email="login@example.com",
            username="loginuser",
            full_name="Login User",
            password="securepassword123",
            role=UserRole.DOCTOR
        )
        asyncio.run(auth_service.register_user(user_data))
        
        # Test login
        login_data = UserLogin(
            email="login@example.com",
            password="securepassword123"
        )
        
        result = asyncio.run(auth_service.login_user(login_data))
        
        # Assertions
        assert result.success is True
        assert result.user.email == "login@example.com"
        assert result.user.role == UserRole.DOCTOR
        assert result.access_token is not None
        assert result.refresh_token is not None
    
    def test_invalid_login(self):
        """Test login with invalid credentials"""
        login_data = UserLogin(
            email="nonexistent@example.com",
            password="wrongpassword"
        )
        
        with pytest.raises(ValueError, match="Invalid credentials"):
            asyncio.run(auth_service.login_user(login_data))
    
    def test_account_lockout(self):
        """Test account lockout after failed attempts"""
        # Register a user first
        user_data = UserCreate(
            email="lockout@example.com",
            username="lockoutuser",
            full_name="Lockout User",
            password="securepassword123"
        )
        asyncio.run(auth_service.register_user(user_data))
        
        # Attempt multiple failed logins
        for i in range(5):
            login_data = UserLogin(
                email="lockout@example.com",
                password="wrongpassword"
            )
            try:
                asyncio.run(auth_service.login_user(login_data))
            except ValueError:
                pass
        
        # Check if account is locked
        assert auth_service._is_account_locked("lockout@example.com") is True
    
    def test_token_refresh(self):
        """Test token refresh functionality"""
        # Register and login user
        user_data = UserCreate(
            email="refresh@example.com",
            username="refreshuser",
            full_name="Refresh User",
            password="securepassword123"
        )
        register_result = asyncio.run(auth_service.register_user(user_data))
        
        # Refresh token
        refresh_result = asyncio.run(auth_service.refresh_token(register_result.refresh_token))
        
        # Assertions
        assert refresh_result.success is True
        assert refresh_result.access_token != register_result.access_token
        assert refresh_result.refresh_token != register_result.refresh_token
    
    def test_token_validation(self):
        """Test JWT token validation"""
        # Register user
        user_data = UserCreate(
            email="token@example.com",
            username="tokenuser",
            full_name="Token User",
            password="securepassword123"
        )
        result = asyncio.run(auth_service.register_user(user_data))
        
        # Validate token
        payload = asyncio.run(auth_service.verify_token(result.access_token))
        
        # Assertions
        assert payload is not None
        assert payload.get("user_id") == result.user.id
        assert payload.get("email") == result.user.email
    
    def test_expired_token(self):
        """Test expired token handling"""
        # Create an expired token
        expired_payload = {
            "user_id": "test_user",
            "email": "test@example.com",
            "exp": datetime.utcnow() - timedelta(hours=1)
        }
        expired_token = jwt.encode(expired_payload, auth_service.secret_key, algorithm=auth_service.algorithm)
        
        # Verify expired token
        result = asyncio.run(auth_service.verify_token(expired_token))
        
        # Should return None for expired token
        assert result is None
    
    def test_user_logout(self):
        """Test user logout functionality"""
        # Register and login user
        user_data = UserCreate(
            email="logout@example.com",
            username="logoutuser",
            full_name="Logout User",
            password="securepassword123"
        )
        result = asyncio.run(auth_service.register_user(user_data))
        
        # Logout
        logout_result = asyncio.run(auth_service.logout_user(result.refresh_token))
        
        # Assertions
        assert logout_result is True
        
        # Try to refresh with invalidated token
        with pytest.raises(ValueError):
            asyncio.run(auth_service.refresh_token(result.refresh_token))
    
    def test_password_change(self):
        """Test password change functionality"""
        # Register user
        user_data = UserCreate(
            email="password@example.com",
            username="passworduser",
            full_name="Password User",
            password="oldpassword123"
        )
        result = asyncio.run(auth_service.register_user(user_data))
        
        # Change password
        success = asyncio.run(auth_service.change_password(
            result.user.id, 
            "oldpassword123", 
            "newpassword123"
        ))
        
        # Assertions
        assert success is True
        
        # Try to login with old password (should fail)
        login_data = UserLogin(
            email="password@example.com",
            password="oldpassword123"
        )
        with pytest.raises(ValueError):
            asyncio.run(auth_service.login_user(login_data))
        
        # Try to login with new password (should succeed)
        login_data = UserLogin(
            email="password@example.com",
            password="newpassword123"
        )
        login_result = asyncio.run(auth_service.login_user(login_data))
        assert login_result.success is True
    
    def test_role_permissions(self):
        """Test role-based permissions"""
        # Test patient permissions
        patient_permissions = auth_service.get_user_permissions(UserRole.PATIENT)
        assert "view_own_profile" in patient_permissions
        assert "upload_reports" in patient_permissions
        assert "manage_users" not in patient_permissions
        
        # Test doctor permissions
        doctor_permissions = auth_service.get_user_permissions(UserRole.DOCTOR)
        assert "view_patient_profiles" in doctor_permissions
        assert "provide_consultation" in doctor_permissions
        
        # Test admin permissions
        admin_permissions = auth_service.get_user_permissions(UserRole.ADMIN)
        assert "manage_users" in admin_permissions
        assert "system_config" in admin_permissions
    
    def test_permission_checking(self):
        """Test permission checking functionality"""
        # Test with valid permission
        assert auth_service.has_permission(
            ["view_own_profile", "upload_reports"], 
            Permission.VIEW_OWN_PROFILE
        ) is True
        
        # Test with invalid permission
        assert auth_service.has_permission(
            ["view_own_profile"], 
            Permission.MANAGE_USERS
        ) is False
    
    def test_user_profile_update(self):
        """Test user profile update functionality"""
        # Register user
        user_data = UserCreate(
            email="profile@example.com",
            username="profileuser",
            full_name="Profile User",
            password="securepassword123"
        )
        result = asyncio.run(auth_service.register_user(user_data))
        
        # Update profile
        updates = {
            "full_name": "Updated Name",
            "preferred_language": "ta",
            "phone_number": "+1234567890"
        }
        
        updated_user = asyncio.run(auth_service.update_user_profile(result.user.id, updates))
        
        # Assertions
        assert updated_user is not None
        assert updated_user.full_name == "Updated Name"
        assert updated_user.preferred_language == "ta"
        assert updated_user.phone_number == "+1234567890"

class TestAuthMiddleware:
    """Test cases for the authentication middleware"""
    
    def setup_method(self):
        """Setup before each test"""
        self.mock_request = Mock()
        self.mock_request.headers = {}
        self.mock_request.state = Mock()
    
    def test_missing_auth_header(self):
        """Test middleware with missing authorization header"""
        result = asyncio.run(auth_middleware.authenticate_request(self.mock_request))
        assert result is None
    
    def test_invalid_auth_header(self):
        """Test middleware with invalid authorization header"""
        self.mock_request.headers = {"Authorization": "Invalid token"}
        result = asyncio.run(auth_middleware.authenticate_request(self.mock_request))
        assert result is None
    
    def test_valid_auth_header(self):
        """Test middleware with valid authorization header"""
        # Create a valid token
        user_data = UserCreate(
            email="middleware@example.com",
            username="middlewareuser",
            full_name="Middleware User",
            password="securepassword123"
        )
        auth_result = asyncio.run(auth_service.register_user(user_data))
        
        self.mock_request.headers = {
            "Authorization": f"Bearer {auth_result.access_token}"
        }
        
        result = asyncio.run(auth_middleware.authenticate_request(self.mock_request))
        
        # Assertions
        assert result is not None
        assert result["user"].email == "middleware@example.com"
        assert len(result["permissions"]) > 0

class TestIntegration:
    """Integration tests for the complete authentication flow"""
    
    def test_complete_auth_flow(self):
        """Test complete authentication flow from registration to logout"""
        # 1. Register user
        user_data = UserCreate(
            email="integration@example.com",
            username="integrationuser",
            full_name="Integration User",
            password="securepassword123",
            role=UserRole.DOCTOR
        )
        register_result = asyncio.run(auth_service.register_user(user_data))
        
        # 2. Login user
        login_data = UserLogin(
            email="integration@example.com",
            password="securepassword123"
        )
        login_result = asyncio.run(auth_service.login_user(login_data))
        
        # 3. Verify tokens are different
        assert register_result.access_token != login_result.access_token
        
        # 4. Refresh token
        refresh_result = asyncio.run(auth_service.refresh_token(login_result.refresh_token))
        
        # 5. Update profile
        updates = {"full_name": "Updated Integration User"}
        updated_user = asyncio.run(auth_service.update_user_profile(login_result.user.id, updates))
        
        # 6. Change password
        success = asyncio.run(auth_service.change_password(
            login_result.user.id,
            "securepassword123",
            "newpassword123"
        ))
        
        # 7. Logout
        logout_result = asyncio.run(auth_service.logout_user(refresh_result.refresh_token))
        
        # Assertions
        assert register_result.success is True
        assert login_result.success is True
        assert refresh_result.success is True
        assert updated_user.full_name == "Updated Integration User"
        assert success is True
        assert logout_result is True

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"]) 