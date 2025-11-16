"""
Security and authentication module for Neko MCP Server
"""
import jwt
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from passlib.context import CryptContext

from config.settings import get_settings
from utils.logger import get_logger
from .policies import SecurityPolicy, apply_security_policies
from .middleware import audit_logger


logger = get_logger(__name__)
settings = get_settings()


class AuthManager:
    """Authentication and authorization manager for Neko MCP Server"""
    
    def __init__(self):
        self._initialized: bool = False
        self._pwd_context: CryptContext = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self._jwt_secret: str = settings.jwt_secret
        self._jwt_algorithm: str = settings.jwt_algorithm
        self._active_tokens: set = set()
        
    async def initialize(self):
        """Initialize the authentication manager"""
        logger.info("Initializing Auth Manager...")
        
        # Load or create user database
        # For now, we'll implement a basic system - in production this would connect to a database
        self._users: Dict[str, Dict[str, Any]] = {}
        
        # Add default admin user (in production, this should be disabled by default)
        if settings.debug_mode:
            await self._create_default_user()
        
        self._initialized = True
        logger.info("Auth Manager initialized successfully")
    
    async def _create_default_user(self):
        """Create a default user for development purposes"""
        default_user = {
            "username": "admin",
            "password_hash": self._pwd_context.hash("admin123"),
            "role": "admin",
            "permissions": ["read", "write", "execute", "admin"],
            "created_at": datetime.utcnow(),
            "last_login": None
        }
        self._users["admin"] = default_user
        logger.warning("Default admin user created - change password in production!")
    
    async def cleanup(self):
        """Clean up authentication resources"""
        logger.info("Cleaning up Auth Manager...")
        
        # Clear active tokens
        self._active_tokens.clear()
        self._initialized = False
        
        logger.info("Auth Manager cleanup complete")
    
    async def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate a user with username and password"""
        if not self._initialized:
            raise RuntimeError("AuthManager not initialized")
        
        user = self._users.get(username)
        if not user:
            logger.warning(f"Authentication failed: user {username} not found")
            return None
        
        if not self._pwd_context.verify(password, user["password_hash"]):
            logger.warning(f"Authentication failed: invalid password for user {username}")
            return None
        
        # Update last login
        user["last_login"] = datetime.utcnow()
        logger.info(f"User {username} authenticated successfully")
        return user
    
    async def create_access_token(self, username: str, role: str) -> str:
        """Create a JWT access token for the authenticated user"""
        if not self._initialized:
            raise RuntimeError("AuthManager not initialized")
        
        expire = datetime.utcnow() + timedelta(minutes=settings.jwt_expiration_minutes)
        to_encode = {
            "sub": username,
            "role": role,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        
        encoded_jwt = jwt.encode(to_encode, self._jwt_secret, algorithm=self._jwt_algorithm)
        self._active_tokens.add(encoded_jwt)
        
        logger.info(f"Access token created for user {username}")
        return encoded_jwt
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify a JWT token and return user information"""
        if not self._initialized:
            raise RuntimeError("AuthManager not initialized")
        
        if token not in self._active_tokens:
            logger.warning("Token verification failed: token not in active tokens set")
            return None
        
        try:
            payload = jwt.decode(token, self._jwt_secret, algorithms=[self._jwt_algorithm])
            username: str = payload.get("sub")
            role: str = payload.get("role")
            
            if username is None or role is None:
                logger.warning("Token verification failed: missing user info in token")
                return None
            
            # Check if token is expired (jwt.decode already handles this, but we'll log it)
            user = self._users.get(username)
            if not user:
                logger.warning("Token verification failed: user not found in system")
                return None
            
            logger.info(f"Token verified successfully for user {username}")
            return {
                "username": username,
                "role": role,
                "user_data": user
            }
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token verification failed: token expired")
            self._active_tokens.discard(token)  # Remove expired token
            return None
        except jwt.JWTError as e:
            logger.warning(f"Token verification failed: {e}")
            self._active_tokens.discard(token)  # Remove invalid token
            return None
    
    async def revoke_token(self, token: str) -> bool:
        """Revoke a JWT token"""
        if token in self._active_tokens:
            self._active_tokens.discard(token)
            logger.info("Token revoked successfully")
            return True
        return False
    
    async def get_user_permissions(self, username: str) -> List[str]:
        """Get permissions for a specific user"""
        user = self._users.get(username)
        if user:
            return user.get("permissions", [])
        return []
    
    async def check_permission(self, username: str, permission: str) -> bool:
        """Check if a user has a specific permission"""
        permissions = await self.get_user_permissions(username)
        return permission in permissions