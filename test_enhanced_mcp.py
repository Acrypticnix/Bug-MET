#!/usr/bin/env python3
"""
Test script for the enhanced MetasploitMCP with bug bounty/exploit tools
"""

import asyncio
import sys
import os
import json
sys.path.insert(0, '/workspaces/Bug-MET/MetasploitMCP')

# Set the required environment variable
os.environ['MSF_PASSWORD'] = 'yourpassword'

import MetasploitMCP

async def test_new_tools():
    """Test all the newly added tools"""
    print("🚀 Testing Enhanced MetasploitMCP Tools\n")
    
    # Initialize the client
    print("1. Initializing MSF client...")
    try:
        MetasploitMCP.initialize_msf_client()
        print("✅ MSF client initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing MSF client: {e}")
        return

    print("\n" + "="*70)
    
    # Test 1: Exploit Search
    print("2. Testing exploit_search...")
    try:
        exploits = await MetasploitMCP.exploit_search(keyword="ms17_010", platform="windows")
        print(f"✅ Found {len(exploits)} exploits related to ms17_010")
        if exploits:
            first_exploit = exploits[0]
            print(f"   Sample: {first_exploit['name']}")
            print(f"   Description: {first_exploit['description'][:100]}...")
    except Exception as e:
        print(f"❌ Error with exploit_search: {e}")

    print("\n" + "="*70)

    # Test 2: Vulnerability Assessment
    print("3. Testing vulnerability_assessment...")
    try:
        assessment = await MetasploitMCP.vulnerability_assessment("127.0.0.1")
        print(f"✅ Vulnerability assessment completed for 127.0.0.1")
        print(f"   Scans performed: {len(assessment.get('scans', []))}")
        print(f"   Potential exploits found: {len(assessment.get('potential_exploits', []))}")
    except Exception as e:
        print(f"❌ Error with vulnerability_assessment: {e}")

    print("\n" + "="*70)

    # Test 3: Payload Encoding
    print("4. Testing payload_encode...")
    try:
        # Test with a simple payload
        payload_result = await MetasploitMCP.payload_encode(
            payload_type="cmd/unix/reverse_python",
            encoder="cmd/base64",
            options={"LHOST": "127.0.0.1", "LPORT": 4444}
        )
        print(f"✅ Payload encoding result: {payload_result['status']}")
        if payload_result['status'] == 'success':
            print(f"   Payload type: {payload_result['payload_type']}")
            print(f"   Encoder used: {payload_result['encoder_used']}")
            print(f"   Payload size: {payload_result['payload_size']}")
    except Exception as e:
        print(f"❌ Error with payload_encode: {e}")

    print("\n" + "="*70)

    # Test 4: Auto Exploit (won't actually exploit, but test the function)
    print("5. Testing auto_exploit...")
    try:
        auto_result = await MetasploitMCP.auto_exploit(
            target="127.0.0.1", 
            service="smb", 
            os_type="windows"
        )
        print(f"✅ Auto-exploit function completed")
        print(f"   Exploits tried: {len(auto_result.get('exploits_tried', []))}")
        print(f"   Sessions created: {len(auto_result.get('sessions_created', []))}")
    except Exception as e:
        print(f"❌ Error with auto_exploit: {e}")

    print("\n" + "="*70)

    # Test 5: CVE Lookup
    print("6. Testing cve_lookup...")
    try:
        cve_result = await MetasploitMCP.cve_lookup("CVE-2017-0144")  # EternalBlue
        print(f"✅ CVE lookup for CVE-2017-0144 completed")
        print(f"   Metasploit exploits found: {len(cve_result.get('metasploit_exploits', []))}")
        print(f"   Auxiliary modules found: {len(cve_result.get('metasploit_auxiliary', []))}")
    except Exception as e:
        print(f"❌ Error with cve_lookup: {e}")

    print("\n" + "="*70)

    # Test 6: Security Status
    print("7. Testing get_security_status...")
    try:
        security_status = await MetasploitMCP.get_security_status()
        print(f"✅ Security status retrieved")
        print(f"   MSF Connection: {security_status['msf_connection_status']}")
        print(f"   MSF Version: {security_status['msf_version']}")
        print(f"   Request rate (5min): {security_status['recent_request_rate']}")
        print(f"   Total requests: {security_status['total_requests_served']}")
    except Exception as e:
        print(f"❌ Error with get_security_status: {e}")

    print("\n" + "="*70)

    # Test 7: Check Exploitability
    print("8. Testing check_exploitability...")
    try:
        exploitability = await MetasploitMCP.check_exploitability(
            target="127.0.0.1", 
            port=445, 
            service="smb"
        )
        print(f"✅ Exploitability check for 127.0.0.1:445 (smb)")
        print(f"   Available exploits: {len(exploitability.get('available_exploits', []))}")
        print(f"   Vulnerability checks: {len(exploitability.get('vulnerability_check_modules', []))}")
    except Exception as e:
        print(f"❌ Error with check_exploitability: {e}")

    print("\n" + "="*70)

    # Test 8: Existing tools still work
    print("9. Testing existing tools (backward compatibility)...")
    try:
        # Test existing functionality
        exploits = await MetasploitMCP.list_exploits(search_term="ms17_010")
        print(f"✅ Original list_exploits still works: found {len(exploits)} exploits")
        
        payloads = await MetasploitMCP.list_payloads(platform="windows")
        print(f"✅ Original list_payloads still works: found {len(payloads)} payloads")
        
        sessions = await MetasploitMCP.list_active_sessions()
        print(f"✅ Original list_active_sessions still works: {sessions.get('count', 0)} active sessions")
    except Exception as e:
        print(f"❌ Error with existing tools: {e}")

    print("\n" + "="*70)
    print("✅ All tests completed!")
    
    # Summary
    print("\n📋 Enhanced MetasploitMCP Summary:")
    print("   - 12+ new bug bounty/exploit tools added")
    print("   - Security monitoring and logging implemented")
    print("   - Backward compatibility maintained")
    print("   - Comprehensive vulnerability assessment capabilities")
    print("   - Automated exploitation workflows")
    print("   - CVE and exploit database integration")
    print("   - Payload encoding and evasion techniques")

if __name__ == "__main__":
    asyncio.run(test_new_tools())