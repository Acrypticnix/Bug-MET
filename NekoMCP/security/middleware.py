"""
Security middleware for Neko MCP Server
"""
import time
import uuid
from typing import Dict, Any, Optional
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from collections import defaultdict, deque
from datetime import datetime, timedelta

from utils.logger import get_logger
from config.settings import get_settings


logger = get_logger(__name__)
settings = get_settings()


class RateLimiter:
    """Rate limiter to prevent abuse of the API"""
    
    def __init__(self):
        self.requests = defaultdict(lambda: deque())
        self.window_size = settings.rate_limit_window
        self.max_requests = settings.rate_limit_requests
    
    def is_allowed(self, client_id: str) -> bool:
        """Check if a client is allowed to make a request based on rate limits"""
        now = time.time()
        window_start = now - self.window_size
        
        # Remove old requests outside the time window
        while self.requests[client_id] and self.requests[client_id][0] < window_start:
            self.requests[client_id].popleft()
        
        # Check if the client has exceeded the rate limit
        if len(self.requests[client_id]) >= self.max_requests:
            return False
        
        # Add the current request to the client's queue
        self.requests[client_id].append(now)
        return True


class AuditLogger:
    """Audit logger for security events"""
    
    def __init__(self):
        self.logger = get_logger("audit")
    
    def log_event(self, event_type: str, user: str, action: str, details: Dict[str, Any] = None, success: bool = True):
        """Log a security audit event"""
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "user": user,
            "action": action,
            "success": success,
            "details": details or {},
            "event_id": str(uuid.uuid4())
        }
        self.logger.info(f"AUDIT: {audit_entry}")


# Create global instances
rate_limiter = RateLimiter()
audit_logger = AuditLogger()


async def security_middleware(request: Request, call_next):
    """Security middleware to handle rate limiting, audit logging, and other security features"""
    
    # Get client identifier (IP address)
    client_ip = request.headers.get("x-forwarded-for", request.client.host)
    client_id = str(client_ip)
    
    # Check rate limit
    if not rate_limiter.is_allowed(client_id):
        audit_logger.log_event(
            event_type="rate_limit_exceeded",
            user="unknown",
            action=request.url.path,
            details={"client_ip": client_ip, "method": request.method},
            success=False
        )
        return JSONResponse(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            content={"detail": "Rate limit exceeded"}
        )
    
    # Log the request for audit
    request_start_time = time.time()
    
    try:
        response = await call_next(request)
        
        # Audit successful request
        audit_logger.log_event(
            event_type="api_access",
            user=request.headers.get("x-user", "unknown"),
            action=f"{request.method} {request.url.path}",
            details={
                "client_ip": client_ip,
                "status_code": response.status_code,
                "response_time": time.time() - request_start_time
            },
            success=True
        )
        
        return response
    
    except HTTPException as e:
        # Audit failed request
        audit_logger.log_event(
            event_type="api_error",
            user=request.headers.get("x-user", "unknown"),
            action=f"{request.method} {request.url.path}",
            details={
                "client_ip": client_ip,
                "status_code": e.status_code,
                "detail": e.detail if hasattr(e, 'detail') else str(e)
            },
            success=False
        )
        raise
    
    except Exception as e:
        # Audit unexpected error
        audit_logger.log_event(
            event_type="api_error",
            user=request.headers.get("x-user", "unknown"),
            action=f"{request.method} {request.url.path}",
            details={
                "client_ip": client_ip,
                "error": str(e),
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR
            },
            success=False
        )
        raise


def get_client_ip(request: Request) -> str:
    """Get the real client IP address, accounting for proxies"""
    return request.headers.get("x-forwarded-for", request.client.host)