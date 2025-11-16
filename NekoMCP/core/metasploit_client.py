"""
Base Metasploit integration for Neko MCP Server
"""
import asyncio
import os
from typing import Any, Dict, List, Optional
from pymetasploit3.msfrpc import MsfRpcClient, MsfRpcError

from config.settings import get_settings
from utils.logger import get_logger


logger = get_logger(__name__)
settings = get_settings()


class MetasploitClient:
    """Metasploit client wrapper for safe, async operations"""
    
    def __init__(self):
        self._client: Optional[MsfRpcClient] = None
        self._initialized: bool = False
        
    async def initialize(self):
        """Initialize the Metasploit client connection"""
        if self._initialized and self._client:
            return True
            
        try:
            logger.info(f"Connecting to Metasploit RPC at {settings.msf_host}:{settings.msf_port}")
            
            self._client = MsfRpcClient(
                password=settings.msf_password,
                server=settings.msf_host,
                port=settings.msf_port,
                ssl=settings.msf_ssl
            )
            
            # Test the connection
            version_info = self._client.core.version
            msf_version = version_info.get('version', 'unknown')
            logger.info(f"Connected to Metasploit RPC, version: {msf_version}")
            
            self._initialized = True
            return True
        except MsfRpcError as e:
            logger.error(f"Failed to connect to Metasploit RPC: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error connecting to Metasploit: {e}")
            return False
    
    async def ensure_connection(self) -> bool:
        """Ensure that we have an active Metasploit connection"""
        if not self._initialized:
            return await self.initialize()
        if self._client is None:
            return await self.initialize()
        return True
    
    async def list_exploits(self, search_term: str = "") -> List[str]:
        """List available Metasploit exploits, optionally filtered by search term"""
        if not await self.ensure_connection():
            logger.error("Could not connect to Metasploit for list_exploits")
            return ["Error: Could not connect to Metasploit"]
        
        try:
            logger.info(f"Listing exploits (search term: '{search_term or 'None'}')")
            
            # Add timeout to prevent hanging
            exploits = await asyncio.wait_for(
                asyncio.to_thread(lambda: self._client.modules.exploits),
                timeout=settings.msf_command_timeout
            )
            
            if search_term:
                term_lower = search_term.lower()
                filtered_exploits = [e for e in exploits if term_lower in e.lower()]
                logger.info(f"Found {len(filtered_exploits)} exploits matching '{search_term}'")
                return filtered_exploits[:200]  # Limit results
            else:
                logger.info(f"Returning first 100 of {len(exploits)} total exploits")
                return exploits[:100]
        except asyncio.TimeoutError:
            error_msg = f"Timeout while listing exploits from Metasploit server"
            logger.error(error_msg)
            return [f"Error: {error_msg}"]
        except MsfRpcError as e:
            logger.error(f"Metasploit RPC error while listing exploits: {e}")
            return [f"Error: Metasploit RPC error: {e}"]
        except Exception as e:
            logger.exception("Unexpected error listing exploits")
            return [f"Error: Unexpected error listing exploits: {e}"]
    
    async def list_payloads(self, platform: str = "", arch: str = "") -> List[str]:
        """List available Metasploit payloads, optionally filtered by platform and/or architecture"""
        if not await self.ensure_connection():
            logger.error("Could not connect to Metasploit for list_payloads")
            return ["Error: Could not connect to Metasploit"]
        
        try:
            logger.info(f"Listing payloads (platform: '{platform or 'Any'}', arch: '{arch or 'Any'}')")
            
            # Add timeout to prevent hanging
            payloads = await asyncio.wait_for(
                asyncio.to_thread(lambda: self._client.modules.payloads),
                timeout=settings.msf_command_timeout
            )
            
            filtered = payloads
            if platform:
                plat_lower = platform.lower()
                filtered = [p for p in filtered if plat_lower in p.lower()]
            if arch:
                arch_lower = arch.lower()
                filtered = [p for p in filtered if arch_lower in p.lower()]
            
            logger.info(f"Found {len(filtered)} payloads matching filters")
            return filtered[:100]  # Limit results
        except asyncio.TimeoutError:
            error_msg = f"Timeout while listing payloads from Metasploit server"
            logger.error(error_msg)
            return [f"Error: {error_msg}"]
        except MsfRpcError as e:
            logger.error(f"Metasploit RPC error while listing payloads: {e}")
            return [f"Error: Metasploit RPC error: {e}"]
        except Exception as e:
            logger.exception("Unexpected error listing payloads")
            return [f"Error: Unexpected error listing payloads: {e}"]

    async def run_exploit(self, exploit_name: str, options: Dict[str, Any], payload_name: str = "", payload_options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Run an exploit with specified options and optional payload"""
        if not await self.ensure_connection():
            logger.error("Could not connect to Metasploit for run_exploit")
            return {"status": "error", "message": "Could not connect to Metasploit"}
        
        try:
            logger.info(f"Running exploit '{exploit_name}' with options: {options}")
            
            # Get the exploit module
            exploit_module = self._client.modules.use('exploit', exploit_name)
            
            # Set the options
            for key, value in options.items():
                exploit_module[key] = value
            
            # If a payload is specified, set it up
            if payload_name:
                exploit_module.execute(payload=payload_name, opts=payload_options or {})
            else:
                exploit_module.execute()
            
            return {
                "status": "success",
                "exploit": exploit_name,
                "message": f"Exploit {exploit_name} started successfully"
            }
        except MsfRpcError as e:
            logger.error(f"Metasploit RPC error running exploit: {e}")
            return {"status": "error", "message": f"Metasploit RPC error: {e}"}
        except Exception as e:
            logger.exception("Unexpected error running exploit")
            return {"status": "error", "message": f"Unexpected error: {e}"}

    async def list_sessions(self) -> List[Dict[str, Any]]:
        """List active Metasploit sessions"""
        if not await self.ensure_connection():
            logger.error("Could not connect to Metasploit for list_sessions")
            return [{"status": "error", "message": "Could not connect to Metasploit"}]
        
        try:
            logger.info("Listing active Metasploit sessions")
            
            sessions = self._client.sessions.list
            
            session_list = []
            for sid, session_info in sessions.items():
                session_list.append({
                    "id": sid,
                    "type": session_info.get('type', 'unknown'),
                    "tunnel_local": session_info.get('tunnel_local', 'unknown'),
                    "tunnel_peer": session_info.get('tunnel_peer', 'unknown'),
                    "info": session_info.get('info', ''),
                    "workspace": session_info.get('workspace', ''),
                    "session_port": session_info.get('session_port', ''),
                    "platform": session_info.get('platform', '')
                })
            
            logger.info(f"Found {len(session_list)} active sessions")
            return session_list
        except MsfRpcError as e:
            logger.error(f"Metasploit RPC error listing sessions: {e}")
            return [{"status": "error", "message": f"Metasploit RPC error: {e}"}]
        except Exception as e:
            logger.exception("Unexpected error listing sessions")
            return [{"status": "error", "message": f"Unexpected error: {e}"}]