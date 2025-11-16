"""
API routes for Neko MCP Server
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any, Optional

from security.auth import AuthManager
from context.manager import ContextManager
from config.settings import get_settings
from utils.logger import get_logger
from security.policies import apply_security_policies, validate_parameter


router = APIRouter()
security = HTTPBearer()
logger = get_logger(__name__)
settings = get_settings()


# Dependency to get the auth manager
async def get_auth_manager() -> AuthManager:
    # In a real implementation, this would come from application state
    # For now, we'll create a temporary instance for demo purposes
    auth_manager = AuthManager()
    await auth_manager.initialize()
    return auth_manager


# Dependency to get the context manager
async def get_context_manager() -> ContextManager:
    # In a real implementation, this would come from application state
    # For now, we'll create a temporary instance for demo purposes
    context_manager = ContextManager()
    await context_manager.initialize()
    return context_manager


async def verify_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_manager: AuthManager = Depends(get_auth_manager)
) -> Dict[str, Any]:
    """Verify the JWT token from the Authorization header"""
    token = credentials.credentials
    user_info = await auth_manager.verify_token(token)

    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_info


@router.get("/ping", tags=["mcp"])
async def ping():
    """Simple ping endpoint to verify server is running"""
    return {"message": "Neko MCP Server is running", "status": "ok"}


@router.post("/context", tags=["mcp"])
async def create_context(
    data: Dict[str, Any] = None,
    user_info: Dict[str, Any] = Depends(verify_token),
    context_manager: ContextManager = Depends(get_context_manager)
):
    """Create a new context"""
    # Apply security policies
    if not await apply_security_policies(data, "input"):
        raise HTTPException(status_code=400, detail="Input validation failed")

    owner = user_info["username"]
    context = await context_manager.create_context(owner, data)
    return context.to_dict()


@router.get("/context/{context_id}", tags=["mcp"])
async def get_context(
    context_id: str,
    user_info: Dict[str, Any] = Depends(verify_token),
    context_manager: ContextManager = Depends(get_context_manager)
):
    """Get a context by ID"""
    # Validate the context ID
    if not await validate_parameter("context_id", context_id):
        raise HTTPException(status_code=400, detail="Invalid context ID format")

    context = await context_manager.get_context(context_id)
    if not context:
        raise HTTPException(status_code=404, detail="Context not found")

    # Check if the user owns this context
    if context.owner != user_info["username"] and user_info["role"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")

    return context.to_dict()


@router.put("/context/{context_id}", tags=["mcp"])
async def update_context(
    context_id: str,
    data: Dict[str, Any],
    user_info: Dict[str, Any] = Depends(verify_token),
    context_manager: ContextManager = Depends(get_context_manager)
):
    """Update a context with new data"""
    # Validate the context ID
    if not await validate_parameter("context_id", context_id):
        raise HTTPException(status_code=400, detail="Invalid context ID format")

    # Apply security policies
    if not await apply_security_policies(data, "input"):
        raise HTTPException(status_code=400, detail="Input validation failed")

    context = await context_manager.get_context(context_id)
    if not context:
        raise HTTPException(status_code=404, detail="Context not found")

    # Check if the user owns this context
    if context.owner != user_info["username"] and user_info["role"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")

    success = await context_manager.update_context(context_id, data)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update context")

    updated_context = await context_manager.get_context(context_id)
    return updated_context.to_dict()


@router.delete("/context/{context_id}", tags=["mcp"])
async def delete_context(
    context_id: str,
    user_info: Dict[str, Any] = Depends(verify_token),
    context_manager: ContextManager = Depends(get_context_manager)
):
    """Delete a context"""
    # Validate the context ID
    if not await validate_parameter("context_id", context_id):
        raise HTTPException(status_code=400, detail="Invalid context ID format")

    context = await context_manager.get_context(context_id)
    if not context:
        raise HTTPException(status_code=404, detail="Context not found")

    # Check if the user owns this context
    if context.owner != user_info["username"] and user_info["role"] != "admin":
        raise HTTPException(status_code=403, detail="Access denied")

    success = await context_manager.delete_context(context_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete context")

    return {"message": "Context deleted successfully"}


@router.get("/contexts", tags=["mcp"])
async def list_contexts(
    user_info: Dict[str, Any] = Depends(verify_token),
    context_manager: ContextManager = Depends(get_context_manager)
):
    """List contexts for the current user"""
    owner = user_info["username"] if user_info["role"] != "admin" else None
    contexts = await context_manager.list_contexts(owner)
    return [ctx.to_dict() for ctx in contexts]