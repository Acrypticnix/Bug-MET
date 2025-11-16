#!/usr/bin/env python3
"""
Test script to verify MetasploitMCP functionality directly
"""

import asyncio
import sys
import os
sys.path.insert(0, '/workspaces/Bug-MET/MetasploitMCP')

# Set the required environment variable
os.environ['MSF_PASSWORD'] = 'yourpassword'

# Import the functions directly from the MCP module
import MetasploitMCP

async def test_mcp_functions():
    """Test the MCP functions directly"""
    print("Initializing MSF client...")
    try:
        MetasploitMCP.initialize_msf_client()
        print("✅ MSF client initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing MSF client: {e}")
        return
    
    print("\nTesting list_exploits...")
    try:
        exploits = await MetasploitMCP.list_exploits()
        print(f"✅ Found {len(exploits)} exploits (showing first 10):")
        for i, exploit in enumerate(exploits[:10]):
            print(f"  {i+1:2d}. {exploit}")
        if len(exploits) > 10:
            print(f"  ... and {len(exploits) - 10} more")
    except Exception as e:
        print(f"❌ Error listing exploits: {e}")
    
    print("\nTesting list_payloads...")
    try:
        payloads = await MetasploitMCP.list_payloads()
        print(f"✅ Found {len(payloads)} payloads (showing first 10):")
        for i, payload in enumerate(payloads[:10]):
            print(f"  {i+1:2d}. {payload}")
        if len(payloads) > 10:
            print(f"  ... and {len(payloads) - 10} more")
    except Exception as e:
        print(f"❌ Error listing payloads: {e}")
    
    print("\nTesting list_active_sessions...")
    try:
        sessions = await MetasploitMCP.list_active_sessions()
        print(f"✅ Sessions check completed: {sessions}")
    except Exception as e:
        print(f"❌ Error checking sessions: {e}")

if __name__ == "__main__":
    asyncio.run(test_mcp_functions())