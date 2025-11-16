"""
Payload listing tool for Neko MCP Server
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel
from typing import List

from core.metasploit_client import MetasploitClient
from utils.logger import get_logger


logger = get_logger(__name__)
msf_client = MetasploitClient()


class ListPayloadsRequest(BaseModel):
    platform: str = ""
    arch: str = ""


async def register_tools(mcp: FastMCP):
    """Register the payloads tool with the MCP server"""
    
    @mcp.tool(
        description="List available Metasploit payloads, optionally filtered by platform and/or architecture",
        input_schema={
            "type": "object",
            "properties": {
                "platform": {
                    "type": "string", 
                    "description": "Optional platform filter (e.g., 'windows', 'linux', 'python', 'php')"
                },
                "arch": {
                    "type": "string", 
                    "description": "Optional architecture filter (e.g., 'x86', 'x64', 'cmd', 'meterpreter')"
                }
            },
            "required": []
        }
    )
    async def list_payloads(platform: str = "", arch: str = "") -> List[str]:
        """
        List available Metasploit payloads, optionally filtered by platform and/or architecture.
        
        Args:
            platform: Optional platform filter (e.g., 'windows', 'linux', 'python', 'php').
            arch: Optional architecture filter (e.g., 'x86', 'x64', 'cmd', 'meterpreter').
            
        Returns:
            List of payload names matching filters (max 100).
        """
        logger.info(f"MCP tool: list_payloads called with platform='{platform}', arch='{arch}'")
        
        # Initialize Metasploit client if needed
        if not await msf_client.initialize():
            return ["Error: Could not connect to Metasploit"]
        
        # Call the actual implementation
        result = await msf_client.list_payloads(platform, arch)
        logger.info(f"list_payloads returned {len(result)} results")
        return result