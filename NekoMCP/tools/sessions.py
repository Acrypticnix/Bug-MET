"""
Session management tool for Neko MCP Server
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel
from typing import List, Dict, Any

from core.metasploit_client import MetasploitClient
from utils.logger import get_logger


logger = get_logger(__name__)
msf_client = MetasploitClient()


class ListSessionsRequest(BaseModel):
    pass


async def register_tools(mcp: FastMCP):
    """Register the sessions tool with the MCP server"""
    
    @mcp.tool(
        description="List active Metasploit sessions",
        input_schema={
            "type": "object",
            "properties": {},
            "required": []
        }
    )
    async def list_sessions() -> List[Dict[str, Any]]:
        """
        List active Metasploit sessions.
        
        Returns:
            List of active session information with details like ID, type, tunnel info, etc.
        """
        logger.info("MCP tool: list_sessions called")
        
        # Initialize Metasploit client if needed
        if not await msf_client.initialize():
            return [{"status": "error", "message": "Could not connect to Metasploit"}]
        
        # Call the actual implementation
        result = await msf_client.list_sessions()
        logger.info(f"list_sessions returned {len(result)} results")
        return result
    
    @mcp.tool(
        description="Run an exploit against a target",
        input_schema={
            "type": "object",
            "properties": {
                "exploit_name": {
                    "type": "string",
                    "description": "Name of the exploit module to run (e.g., 'exploit/windows/smb/ms17_010_eternalblue')"
                },
                "options": {
                    "type": "object",
                    "description": "Options for the exploit module (e.g., {'RHOSTS': '192.168.1.100', 'RPORT': 445})"
                },
                "payload_name": {
                    "type": "string",
                    "description": "Optional payload name (e.g., 'windows/x64/meterpreter/reverse_tcp')"
                },
                "payload_options": {
                    "type": "object",
                    "description": "Optional payload options (e.g., {'LHOST': '192.168.1.10', 'LPORT': 4444})"
                }
            },
            "required": ["exploit_name", "options"]
        }
    )
    async def run_exploit(exploit_name: str, options: Dict[str, Any], payload_name: str = "", payload_options: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run an exploit with specified options and optional payload.
        
        Args:
            exploit_name: Name of the exploit module to run (e.g., 'exploit/windows/smb/ms17_010_eternalblue')
            options: Options for the exploit module (e.g., {'RHOSTS': '192.168.1.100', 'RPORT': 445})
            payload_name: Optional payload name (e.g., 'windows/x64/meterpreter/reverse_tcp')
            payload_options: Optional payload options (e.g., {'LHOST': '192.168.1.10', 'LPORT': 4444})
            
        Returns:
            Dictionary with status and execution information.
        """
        logger.info(f"MCP tool: run_exploit called with exploit_name='{exploit_name}'")
        
        # Initialize Metasploit client if needed
        if not await msf_client.initialize():
            return {"status": "error", "message": "Could not connect to Metasploit"}
        
        # Call the actual implementation
        result = await msf_client.run_exploit(exploit_name, options, payload_name, payload_options)
        logger.info(f"run_exploit completed with status: {result.get('status', 'unknown')}")
        return result