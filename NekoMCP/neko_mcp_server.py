#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neko MCP Server - Enterprise-grade Model Context Protocol Server for Metasploit
==============================================================================

This is the main entry point for the Neko MCP Server, an enterprise-grade MCP implementation
designed for bug bounty and exploitation workflows with Metasploit Framework.
"""

import asyncio
import logging
import sys
import os
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from config.settings import get_settings
from core.mcp_server import MCPServer
from security.auth import AuthManager
from context.manager import ContextManager, MetasploitContext
from utils.logger import setup_logger


# Initialize application settings
settings = get_settings()

# Set up logging
logger = setup_logger("neko_mcp_server", settings.log_level)


class ServerStatus(BaseModel):
    """Model for server status responses"""
    status: str
    version: str
    connected_clients: int
    uptime: float


# Initialize FastAPI application
app = FastAPI(
    title="Neko MCP Server",
    description="Enterprise-grade Model Context Protocol Server for Metasploit",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "mcp",
            "description": "Model Context Protocol operations"
        },
        {
            "name": "health",
            "description": "Server health and status"
        }
    ]
)


# Initialize core components
mcp_server = MCPServer()
auth_manager = AuthManager()
context_manager = ContextManager()


@app.on_event("startup")
async def startup_event():
    """Initialize server components on startup"""
    logger.info("Starting up Neko MCP Server...")
    
    # Initialize authentication manager
    await auth_manager.initialize()
    
    # Initialize context manager
    await context_manager.initialize()
    
    # Initialize MCP server
    await mcp_server.initialize()
    
    logger.info("Neko MCP Server started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up server components on shutdown"""
    logger.info("Shutting down Neko MCP Server...")
    
    # Cleanup MCP server
    await mcp_server.cleanup()
    
    # Cleanup context manager
    await context_manager.cleanup()
    
    # Cleanup authentication manager
    await auth_manager.cleanup()
    
    logger.info("Neko MCP Server shutdown complete")


@app.get("/health", response_model=ServerStatus, tags=["health"])
async def health_check():
    """Health check endpoint to verify server status"""
    try:
        uptime = await mcp_server.get_uptime()
        connected_clients = await mcp_server.get_client_count()
        
        return ServerStatus(
            status="healthy",
            version=settings.app_version,
            connected_clients=connected_clients,
            uptime=uptime
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Server health check failed")


@app.get("/status", tags=["health"])
async def server_status():
    """Detailed server status information"""
    return await mcp_server.get_status()


# Include API routes
from api.router import router as api_router
app.include_router(api_router, prefix="/mcp", tags=["mcp"])


if __name__ == "__main__":
    import uvicorn
    
    # For development/testing purposes
    uvicorn.run(
        "neko_mcp_server:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=settings.debug_mode,
        log_level=settings.log_level.lower()
    )