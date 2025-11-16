"""
Context management module for Neko MCP Server
"""
import asyncio
import time
from typing import Any, Dict, Optional, List
from datetime import datetime, timedelta

from utils.logger import get_logger
from config.settings import get_settings


logger = get_logger(__name__)
settings = get_settings()


class MetasploitContext:
    """Enhanced context specifically for Metasploit operations"""

    def __init__(self, context_id: str, owner: str, data: Dict[str, Any]):
        self.id = context_id
        self.owner = owner
        self.data = data
        self.created_at = datetime.utcnow()
        self.last_accessed = datetime.utcnow()
        self.metadata = {
            "type": "metasploit",
            "exploit_history": [],
            "session_history": [],
            "targets_scanned": [],
            "vulnerabilities_found": []
        }

    def update_access_time(self):
        """Update the last accessed time"""
        self.last_accessed = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert context to dictionary for serialization"""
        return {
            "id": self.id,
            "owner": self.owner,
            "data": self.data,
            "created_at": self.created_at.isoformat(),
            "last_accessed": self.last_accessed.isoformat(),
            "metadata": self.metadata
        }

    def add_exploit_attempt(self, exploit_name: str, target: str, success: bool):
        """Add an exploit attempt to the context history"""
        self.metadata["exploit_history"].append({
            "exploit": exploit_name,
            "target": target,
            "success": success,
            "timestamp": datetime.utcnow().isoformat()
        })

    def add_session_info(self, session_id: int, session_type: str, info: str):
        """Add session information to the context"""
        self.metadata["session_history"].append({
            "id": session_id,
            "type": session_type,
            "info": info,
            "timestamp": datetime.utcnow().isoformat()
        })

    def add_target_info(self, target: str, port_info: List[Dict[str, Any]] = None):
        """Add target scan information to the context"""
        target_info = {
            "target": target,
            "ports": port_info or [],
            "timestamp": datetime.utcnow().isoformat()
        }
        self.metadata["targets_scanned"].append(target_info)

    def add_vulnerability(self, target: str, vulnerability: str, severity: str, details: str = ""):
        """Add vulnerability information to the context"""
        vuln_info = {
            "target": target,
            "vulnerability": vulnerability,
            "severity": severity,
            "details": details,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.metadata["vulnerabilities_found"].append(vuln_info)


class ContextManager:
    """Manages contexts for the MCP server with special handling for Metasploit operations"""

    def __init__(self):
        self._contexts: Dict[str, MetasploitContext] = {}
        self._initialized: bool = False
        self._cleanup_task: Optional[asyncio.Task] = None

    async def initialize(self):
        """Initialize the context manager"""
        logger.info("Initializing Context Manager...")

        # Start the cleanup task to remove old contexts
        self._cleanup_task = asyncio.create_task(self._context_cleanup_loop())

        self._initialized = True
        logger.info("Context Manager initialized successfully")

    async def cleanup(self):
        """Clean up context manager resources"""
        logger.info("Cleaning up Context Manager...")

        # Cancel cleanup task
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                logger.debug("Context cleanup task cancelled")

        # Clear all contexts
        self._contexts.clear()
        self._initialized = False

        logger.info("Context Manager cleanup complete")

    async def create_context(self, owner: str, initial_data: Dict[str, Any] = None) -> MetasploitContext:
        """Create a new Metasploit context for a user"""
        if not self._initialized:
            raise RuntimeError("ContextManager not initialized")

        # Generate a unique context ID
        context_id = f"msfctx_{int(time.time() * 1000000)}_{owner}"

        # Create the Metasploit context
        context_data = initial_data or {}
        context = MetasploitContext(context_id, owner, context_data)

        # Store the context
        self._contexts[context_id] = context

        logger.info(f"Created new Metasploit context {context_id} for user {owner}")
        return context

    async def get_context(self, context_id: str) -> Optional[MetasploitContext]:
        """Get a context by ID"""
        if not self._initialized:
            raise RuntimeError("ContextManager not initialized")

        context = self._contexts.get(context_id)
        if context:
            context.update_access_time()
            logger.debug(f"Retrieved context {context_id}")
        else:
            logger.warning(f"Attempted to access non-existent context {context_id}")

        return context

    async def update_context(self, context_id: str, data: Dict[str, Any]) -> bool:
        """Update a context with new data"""
        if not self._initialized:
            raise RuntimeError("ContextManager not initialized")

        context = self._contexts.get(context_id)
        if context:
            context.data.update(data)
            context.update_access_time()
            logger.debug(f"Updated context {context_id}")
            return True
        else:
            logger.warning(f"Attempted to update non-existent context {context_id}")
            return False

    async def delete_context(self, context_id: str) -> bool:
        """Delete a context by ID"""
        if not self._initialized:
            raise RuntimeError("ContextManager not initialized")

        if context_id in self._contexts:
            del self._contexts[context_id]
            logger.info(f"Deleted context {context_id}")
            return True
        else:
            logger.warning(f"Attempted to delete non-existent context {context_id}")
            return False

    async def list_contexts(self, owner: str = None) -> List[MetasploitContext]:
        """List contexts, optionally filtered by owner"""
        if not self._initialized:
            raise RuntimeError("ContextManager not initialized")

        if owner:
            contexts = [ctx for ctx in self._contexts.values() if ctx.owner == owner]
        else:
            contexts = list(self._contexts.values())

        logger.debug(f"Listed {len(contexts)} contexts")
        return contexts

    async def _context_cleanup_loop(self):
        """Background task to clean up old contexts"""
        cleanup_interval = 3600  # 1 hour
        while True:
            try:
                await asyncio.sleep(cleanup_interval)
                await self._cleanup_old_contexts()
            except asyncio.CancelledError:
                logger.info("Context cleanup loop cancelled")
                break
            except Exception as e:
                logger.error(f"Error in context cleanup loop: {e}")

    async def _cleanup_old_contexts(self):
        """Remove contexts that have exceeded the retention time"""
        if not self._initialized:
            return

        retention_cutoff = datetime.utcnow() - timedelta(hours=settings.context_retention_hours)
        expired_contexts = [
            ctx_id for ctx_id, ctx in self._contexts.items()
            if ctx.last_accessed < retention_cutoff
        ]

        for ctx_id in expired_contexts:
            del self._contexts[ctx_id]
            logger.info(f"Expired context {ctx_id} removed")

        if expired_contexts:
            logger.info(f"Cleaned up {len(expired_contexts)} expired contexts")

    # Metasploit-specific methods
    async def add_exploit_attempt(self, context_id: str, exploit_name: str, target: str, success: bool) -> bool:
        """Add an exploit attempt to a context's history"""
        context = await self.get_context(context_id)
        if context:
            context.add_exploit_attempt(exploit_name, target, success)
            logger.debug(f"Added exploit attempt to context {context_id}")
            return True
        return False

    async def add_session_info(self, context_id: str, session_id: int, session_type: str, info: str) -> bool:
        """Add session information to a context"""
        context = await self.get_context(context_id)
        if context:
            context.add_session_info(session_id, session_type, info)
            logger.debug(f"Added session info to context {context_id}")
            return True
        return False

    async def add_target_info(self, context_id: str, target: str, port_info: List[Dict[str, Any]] = None) -> bool:
        """Add target scan information to a context"""
        context = await self.get_context(context_id)
        if context:
            context.add_target_info(target, port_info)
            logger.debug(f"Added target info to context {context_id}")
            return True
        return False

    async def add_vulnerability(self, context_id: str, target: str, vulnerability: str, severity: str, details: str = "") -> bool:
        """Add vulnerability information to a context"""
        context = await self.get_context(context_id)
        if context:
            context.add_vulnerability(target, vulnerability, severity, details)
            logger.debug(f"Added vulnerability to context {context_id}")
            return True
        return False