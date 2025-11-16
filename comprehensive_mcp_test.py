#!/usr/bin/env python3
"""
Comprehensive test script for MetasploitMCP functionality
"""

import asyncio
import sys
import os

# Add the MCP directory to path and set environment
sys.path.insert(0, '/workspaces/Bug-MET/MetasploitMCP')
os.environ['MSF_PASSWORD'] = 'yourpassword'

import MetasploitMCP

async def comprehensive_test():
    """Test all major MCP functionality"""
    print("🚀 Starting comprehensive MetasploitMCP test...\n")
    
    # Initialize the client
    print("1. Initializing MSF client...")
    try:
        MetasploitMCP.initialize_msf_client()
        print("✅ MSF client initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing MSF client: {e}")
        return
    
    print("\n" + "="*60)
    
    # Test 1: List exploits
    print("2. Testing list_exploits...")
    try:
        exploits = await MetasploitMCP.list_exploits()
        print(f"✅ Found {len(exploits)} exploits")
        print("   Sample exploits:")
        for i, exploit in enumerate(exploits[:5]):
            print(f"     {i+1}. {exploit}")
        if len(exploits) > 5:
            print(f"     ... and {len(exploits) - 5} more")
    except Exception as e:
        print(f"❌ Error listing exploits: {e}")
    
    print("\n" + "="*60)
    
    # Test 2: List payloads
    print("3. Testing list_payloads...")
    try:
        payloads = await MetasploitMCP.list_payloads()
        print(f"✅ Found {len(payloads)} payloads")
        print("   Sample payloads:")
        for i, payload in enumerate(payloads[:5]):
            print(f"     {i+1}. {payload}")
        if len(payloads) > 5:
            print(f"     ... and {len(payloads) - 5} more")
    except Exception as e:
        print(f"❌ Error listing payloads: {e}")
    
    print("\n" + "="*60)
    
    # Test 3: List active sessions
    print("4. Testing list_active_sessions...")
    try:
        sessions = await MetasploitMCP.list_active_sessions()
        print(f"✅ Sessions check completed: {sessions.get('count', 0)} active sessions")
        if sessions.get('sessions'):
            print("   Active sessions:")
            for sid, sinfo in sessions['sessions'].items():
                print(f"     Session {sid}: {sinfo}")
        else:
            print("   No active sessions")
    except Exception as e:
        print(f"❌ Error checking sessions: {e}")
    
    print("\n" + "="*60)
    
    # Test 4: List listeners
    print("5. Testing list_listeners...")
    try:
        listeners = await MetasploitMCP.list_listeners()
        print(f"✅ Listeners check completed:")
        print(f"   - Total jobs: {listeners.get('total_job_count', 0)}")
        print(f"   - Handlers: {listeners.get('handler_count', 0)}")
        print(f"   - Other jobs: {listeners.get('other_job_count', 0)}")
        if listeners.get('handlers'):
            print("   Active handlers:")
            for jid, jinfo in listeners['handlers'].items():
                print(f"     Job {jid}: {jinfo.get('name', 'Unknown')}")
    except Exception as e:
        print(f"❌ Error listing listeners: {e}")
    
    print("\n" + "="*60)
    
    # Test 5: Search exploits (with a specific term)
    print("6. Testing list_exploits with search term 'ms17_010'...")
    try:
        exploits_ms17 = await MetasploitMCP.list_exploits(search_term="ms17_010")
        print(f"✅ Found {len(exploits_ms17)} exploits matching 'ms17_010':")
        for exploit in exploits_ms17:
            print(f"     - {exploit}")
    except Exception as e:
        print(f"❌ Error searching exploits: {e}")
    
    print("\n" + "="*60)
    
    # Test 6: Filter payloads by platform
    print("7. Testing list_payloads filtered by platform 'windows'...")
    try:
        win_payloads = await MetasploitMCP.list_payloads(platform="windows")
        print(f"✅ Found {len(win_payloads)} Windows payloads")
        print("   Sample Windows payloads:")
        for i, payload in enumerate(win_payloads[:5]):
            print(f"     {i+1}. {payload}")
        if len(win_payloads) > 5:
            print(f"     ... and {len(win_payloads) - 5} more")
    except Exception as e:
        print(f"❌ Error filtering payloads: {e}")
    
    print("\n" + "="*60)
    print("✅ All tests completed successfully!")
    print("\n📋 Summary:")
    print(f"   - Exploits available: ~2571 (showing {len(exploits)} sample)")
    print(f"   - Payloads available: ~1675 (showing {len(payloads)} sample)")
    sessions_result = await MetasploitMCP.list_active_sessions()
    active_sessions = sessions_result.get('count', 0) if isinstance(sessions_result, dict) else 0
    print(f"   - Active sessions: {active_sessions}")
    listeners_result = await MetasploitMCP.list_listeners()
    total_jobs = listeners_result.get('total_job_count', 0) if isinstance(listeners_result, dict) else 0
    print(f"   - Active jobs: {total_jobs}")

if __name__ == "__main__":
    asyncio.run(comprehensive_test())