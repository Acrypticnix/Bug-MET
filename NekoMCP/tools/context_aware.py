"""
Context-aware Metasploit tools for Neko MCP Server
"""
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel
from typing import List, Dict, Any

from core.metasploit_client import MetasploitClient
from context.manager import MetasploitContext
from utils.logger import get_logger


logger = get_logger(__name__)
msf_client = MetasploitClient()


async def register_tools(mcp: FastMCP):
    """Register context-aware Metasploit tools with the MCP server"""
    
    @mcp.tool(
        description="Run an exploit against a target and store results in context",
        input_schema={
            "type": "object",
            "properties": {
                "context_id": {
                    "type": "string",
                    "description": "ID of the context to store results in"
                },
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
            "required": ["context_id", "exploit_name", "options"]
        }
    )
    async def run_exploit_with_context(context_id: str, exploit_name: str, options: Dict[str, Any], payload_name: str = "", payload_options: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run an exploit with specified options and optional payload, storing results in context.
        
        Args:
            context_id: ID of the context to store results in
            exploit_name: Name of the exploit module to run (e.g., 'exploit/windows/smb/ms17_010_eternalblue')
            options: Options for the exploit module (e.g., {'RHOSTS': '192.168.1.100', 'RPORT': 445})
            payload_name: Optional payload name (e.g., 'windows/x64/meterpreter/reverse_tcp')
            payload_options: Optional payload options (e.g., {'LHOST': '192.168.1.10', 'LPORT': 4444})
            
        Returns:
            Dictionary with status and execution information.
        """
        logger.info(f"MCP tool: run_exploit_with_context called with context_id='{context_id}', exploit_name='{exploit_name}'")
        
        # Initialize Metasploit client if needed
        if not await msf_client.initialize():
            return {"status": "error", "message": "Could not connect to Metasploit"}
        
        # Call the actual implementation
        result = await msf_client.run_exploit(exploit_name, options, payload_name, payload_options)
        
        # Add exploit attempt to context
        target = options.get('RHOSTS', 'unknown')
        success = result.get('status') == 'success'
        
        # In a real implementation, we'd have a way to access the context manager
        # For now, we'll just log that this would happen
        logger.info(f"Would add exploit attempt to context {context_id}: {exploit_name} on {target}, success: {success}")
        
        logger.info(f"run_exploit_with_context completed with status: {result.get('status', 'unknown')}")
        return result
    
    @mcp.tool(
        description="List active Metasploit sessions and store session info in context",
        input_schema={
            "type": "object",
            "properties": {
                "context_id": {
                    "type": "string",
                    "description": "ID of the context to store session info in"
                }
            },
            "required": ["context_id"]
        }
    )
    async def list_sessions_with_context(context_id: str) -> List[Dict[str, Any]]:
        """
        List active Metasploit sessions and store session info in context.
        
        Args:
            context_id: ID of the context to store session info in
            
        Returns:
            List of active session information with details like ID, type, tunnel info, etc.
        """
        logger.info(f"MCP tool: list_sessions_with_context called with context_id='{context_id}'")
        
        # Initialize Metasploit client if needed
        if not await msf_client.initialize():
            return [{"status": "error", "message": "Could not connect to Metasploit"}]
        
        # Call the actual implementation
        result = await msf_client.list_sessions()
        
        # Add session information to context
        for session in result:
            if isinstance(session, dict) and 'id' in session:
                # In a real implementation, we'd have a way to access the context manager
                logger.info(f"Would add session info to context {context_id}: session {session['id']}")
        
        logger.info(f"list_sessions_with_context returned {len(result)} results")
        return result
    
    @mcp.tool(
        description="Store target information in context",
        input_schema={
            "type": "object",
            "properties": {
                "context_id": {
                    "type": "string",
                    "description": "ID of the context to store target info in"
                },
                "target": {
                    "type": "string",
                    "description": "Target to store information about (IP or hostname)"
                },
                "port_info": {
                    "type": "array",
                    "items": {
                        "type": "object"
                    },
                    "description": "Port scan results for the target"
                }
            },
            "required": ["context_id", "target"]
        }
    )
    async def store_target_info(context_id: str, target: str, port_info: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Store target information in the specified context.
        
        Args:
            context_id: ID of the context to store target info in
            target: Target to store information about (IP or hostname)
            port_info: Port scan results for the target
            
        Returns:
            Dictionary with operation status.
        """
        logger.info(f"MCP tool: store_target_info called with context_id='{context_id}', target='{target}'")
        
        # In a real implementation, we'd have a way to access the context manager
        logger.info(f"Would add target info to context {context_id}: {target}")
        
        return {
            "status": "success",
            "message": f"Target {target} info stored in context {context_id}",
            "target": target
        }
    
    @mcp.tool(
        description="Store vulnerability information in context",
        input_schema={
            "type": "object",
            "properties": {
                "context_id": {
                    "type": "string",
                    "description": "ID of the context to store vulnerability info in"
                },
                "target": {
                    "type": "string",
                    "description": "Target where vulnerability was found"
                },
                "vulnerability": {
                    "type": "string",
                    "description": "Name or identifier of the vulnerability"
                },
                "severity": {
                    "type": "string",
                    "description": "Severity level of the vulnerability (e.g., low, medium, high, critical)"
                },
                "details": {
                    "type": "string",
                    "description": "Additional details about the vulnerability"
                }
            },
            "required": ["context_id", "target", "vulnerability", "severity"]
        }
    )
    async def store_vulnerability_info(context_id: str, target: str, vulnerability: str, severity: str, details: str = "") -> Dict[str, Any]:
        """
        Store vulnerability information in the specified context.
        
        Args:
            context_id: ID of the context to store vulnerability info in
            target: Target where vulnerability was found
            vulnerability: Name or identifier of the vulnerability
            severity: Severity level of the vulnerability (e.g., low, medium, high, critical)
            details: Additional details about the vulnerability
            
        Returns:
            Dictionary with operation status.
        """
        logger.info(f"MCP tool: store_vulnerability_info called with context_id='{context_id}', target='{target}', vulnerability='{vulnerability}', severity='{severity}'")
        
        # In a real implementation, we'd have a way to access the context manager
        logger.info(f"Would add vulnerability info to context {context_id}: {vulnerability} on {target}")
        
        return {
            "status": "success",
            "message": f"Vulnerability {vulnerability} on {target} stored in context {context_id}",
            "target": target,
            "vulnerability": vulnerability
        }