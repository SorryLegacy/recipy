from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import requests
import logging
import os
import base64
import json

logger = logging.getLogger(__name__)

# Security configuration
security = HTTPBearer()

# Keycloak configuration
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://localhost:8080")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "recipe-finder")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "recipe-finder-client")
KEYCLOAK_CLIENT_SECRET = os.getenv("KEYCLOAK_CLIENT_SECRET", "your-client-secret")

# Pydantic models
class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user: dict


class AuthService:
    def __init__(self):
        self.token_url = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token"
        self.userinfo_url = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/userinfo"
        self.introspect_url = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/token/introspect"

    async def login_user(self, username: str, password: str) -> dict:
        """Login user through Keycloak"""
        try:
            logger.info(f"Attempting login for user: {username}")
            logger.info(f"Token URL: {self.token_url}")
            logger.info(f"Client ID: {KEYCLOAK_CLIENT_ID}")
            
            # Prepare token request
            data = {
                "grant_type": "password",
                "client_id": KEYCLOAK_CLIENT_ID,
                "client_secret": KEYCLOAK_CLIENT_SECRET,
                "username": username,
                "password": password,
                "scope": "openid profile email"
            }

            # Make request to Keycloak
            response = requests.post(
                self.token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=10
            )

            logger.info(f"Keycloak response status: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"Keycloak login failed: {response.status_code} - {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )

            token_data = response.json()
            access_token = token_data.get("access_token")

            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="No access token received"
                )

            # Get user info and roles from token
            logger.info("Getting user info...")
            user_info = await self.get_user_info(access_token)
            logger.info(f"User info retrieved: {user_info}")
            
            # Extract roles from token directly
            roles = self.extract_roles_from_token(access_token)
            user_info["roles"] = roles
            logger.info(f"Final user info with roles: {user_info}")
            
            return {
                "token": access_token,
                "user": user_info
            }

        except requests.RequestException as e:
            logger.error(f"Keycloak request failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication service unavailable"
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Login error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Login failed"
            )

    async def get_user_info(self, token: str) -> dict:
        """Get user information from Keycloak"""
        try:
            logger.info(f"Getting user info from: {self.userinfo_url}")
            response = requests.get(
                self.userinfo_url,
                headers={"Authorization": f"Bearer {token}"},
                timeout=10
            )

            logger.info(f"User info response status: {response.status_code}")
            if response.status_code != 200:
                logger.error(f"User info request failed: {response.status_code} - {response.text}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token"
                )

            user_data = response.json()
            
            return {
                "id": user_data.get("sub", ""),
                "username": user_data.get("preferred_username", ""),
                "email": user_data.get("email"),
                "roles": []  # Roles will be extracted from token separately
            }

        except requests.RequestException as e:
            logger.error(f"Failed to get user info: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="User info service unavailable"
            )

    async def verify_token(self, token: str) -> bool:
        """Verify token with Keycloak"""
        try:
            data = {
                "token": token,
                "client_id": KEYCLOAK_CLIENT_ID,
                "client_secret": KEYCLOAK_CLIENT_SECRET
            }

            response = requests.post(
                self.introspect_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code != 200:
                return False

            token_info = response.json()
            return token_info.get("active", False)

        except Exception as e:
            logger.error(f"Token verification failed: {e}")
            return False

    def extract_roles_from_token(self, token: str) -> list:
        """Extract roles from JWT token"""
        try:
            # Split token and get payload (middle part)
            parts = token.split('.')
            if len(parts) != 3:
                logger.error("Invalid JWT token format")
                return []
            
            # Decode payload (add padding if needed)
            payload = parts[1]
            # Add padding if needed
            payload += '=' * (4 - len(payload) % 4)
            
            decoded_payload = base64.b64decode(payload)
            token_data = json.loads(decoded_payload)
            
            # Extract roles from realm_access
            roles = []
            if "realm_access" in token_data and "roles" in token_data["realm_access"]:
                roles = token_data["realm_access"]["roles"]
            
            # Filter out default roles and get only our custom roles
            custom_roles = [role for role in roles if role not in ["offline_access", "uma_authorization", "default-roles-recipe-finder"]]
            
            logger.info(f"Extracted roles from token: {custom_roles}")
            return custom_roles
            
        except Exception as e:
            logger.error(f"Error extracting roles from token: {e}")
            return []

    def get_current_user(self, credentials: HTTPAuthorizationCredentials = Depends(security)):
        """Get current authenticated user"""
        try:
            token = credentials.credentials
            
            # Verify token
            import asyncio
            is_valid = asyncio.run(self.verify_token(token))
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token"
                )
            
            # Get user info
            user_info = asyncio.run(self.get_user_info(token))
            
            # Extract roles from token
            roles = self.extract_roles_from_token(token)
            user_info["roles"] = roles
            
            return user_info
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"User authentication error: {e}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication failed"
            )

    def require_role(self, required_role: str):
        """Decorator to require specific role"""
        def role_checker(current_user: dict = Depends(self.get_current_user)):
            user_roles = current_user.get("roles", [])
            if required_role not in user_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role '{required_role}' required"
                )
            return current_user
        return role_checker

    def require_any_role(self, required_roles: list):
        """Decorator to require any of the specified roles"""
        def role_checker(current_user: dict = Depends(self.get_current_user)):
            user_roles = current_user.get("roles", [])
            if not any(role in user_roles for role in required_roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"One of roles {required_roles} required"
                )
            return current_user
        return role_checker


# Global auth service instance
auth_service = AuthService()

# Dependency functions
get_current_user = auth_service.get_current_user
require_admin = auth_service.require_role("admin")
require_user_or_admin = auth_service.require_any_role(["user", "admin"])

# Auth endpoints
from fastapi import APIRouter

auth_router = APIRouter(prefix="/api/auth", tags=["authentication"])

@auth_router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """Login user through Keycloak"""
    try:
        result = await auth_service.login_user(
            login_data.username, 
            login_data.password
        )
        return LoginResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@auth_router.post("/verify")
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify token validity"""
    try:
        token = credentials.credentials
        is_valid = await auth_service.verify_token(token)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return {"valid": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token verification failed"
        )

@auth_router.get("/profile")
async def get_profile(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get user profile"""
    try:
        token = credentials.credentials
        user_info = await auth_service.get_user_info(token)
        return user_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profile endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get profile"
        )

@auth_router.get("/me")
async def get_current_user_info(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user information"""
    try:
        token = credentials.credentials
        user_info = await auth_service.get_user_info(token)
        return user_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get user info error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user info"
        )

@auth_router.get("/check")
async def check_auth(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Check if user is authenticated"""
    try:
        token = credentials.credentials
        is_valid = await auth_service.verify_token(token)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        return {"authenticated": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Auth check error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Auth check failed"
        )

@auth_router.post("/logout")
async def logout():
    """Logout user"""
    return {"message": "Logged out successfully"}