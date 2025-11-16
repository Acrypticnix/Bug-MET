"""
Core MCP Server implementation for Neko MCP Server
"""
import asyncio
import importlib
import os
import time
from typing import Any, Dict, Optional, List
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from utils.logger import get_logger


logger = get_logger(__name__)


class MCPServer:
    """Core MCP Server class that handles Model Context Protocol operations"""

    def __init__(self):
        self._mcp: Optional[FastMCP] = None
        self._initialized: bool = False
        self._start_time: Optional[float] = None
        self._active_clients: int = 0
        self._tools: Dict[str, Any] = {}
        self._tool_functions: List[Any] = []

    async def initialize(self):
        """Initialize the MCP server and its components"""
        logger.info("Initializing MCP Server...")

        # Create the FastMCP instance
        self._mcp = FastMCP("Neko MCP Server - Enterprise Edition")
        self._start_time = time.time()

        # Load and register tools from the tools directory
        await self._load_tools()

        self._initialized = True
        logger.info("MCP Server initialized successfully")

    async def _load_tools(self):
        """Dynamically load and register tools from the tools directory"""
        logger.info("Loading tools from tools directory...")

        tools_dir = Path(__file__).parent.parent / "tools"
        if not tools_dir.exists():
            logger.warning(f"Tools directory does not exist: {tools_dir}")
            return

        # Import all Python files in the tools directory
        for tool_file in tools_dir.glob("*.py"):
            if tool_file.name.startswith("__"):
                continue  # Skip __init__.py and other special files

            try:
                # Convert file path to module name
                module_name = f"tools.{tool_file.stem}"

                # Import the module
                module = importlib.import_module(module_name)

                # Check if the module has a register_tools function
                if hasattr(module, 'register_tools'):
                    await module.register_tools(self._mcp)
                    logger.info(f"Registered tools from module: {module_name}")
                else:
                    # Look for any functions with @mcp.tool decorator in the module
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        # If it has the mcp tool attribute, it's been decorated
                        if hasattr(attr, '_mcp_tool'):
                            self._tool_functions.append(attr)
                            logger.debug(f"Found tool function: {attr_name}")

            except ImportError as e:
                logger.error(f"Failed to import tool module {module_name}: {e}")
            except Exception as e:
                logger.error(f"Error loading tools from {tool_file}: {e}")

    async def cleanup(self):
        """Clean up MCP server resources"""
        logger.info("Cleaning up MCP Server...")

        # Stop any running tasks
        self._initialized = False
        self._mcp = None
        self._start_time = None
        self._tool_functions.clear()

        logger.info("MCP Server cleanup complete")

    async def get_uptime(self) -> float:
        """Get server uptime in seconds"""
        if self._start_time:
            return time.time() - self._start_time
        return 0.0

    async def get_client_count(self) -> int:
        """Get the number of connected clients"""
        return self._active_clients

    async def get_status(self) -> Dict[str, Any]:
        """Get detailed server status"""
        return {
            "uptime": await self.get_uptime(),
            "initialized": self._initialized,
            "active_clients": self._active_clients,
            "tools_registered": len(self._tool_functions),
            "timestamp": time.time()
        }

    @property
    def mcp(self) -> Optional[FastMCP]:
        """Get the MCP instance"""
        return self._mcp