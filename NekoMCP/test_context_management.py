"""
Test for Metasploit context management in Neko MCP Server
"""
import sys
import os
import asyncio
from datetime import datetime

# Add the NekoMCP directory to the path so we can import from it
sys.path.insert(0, '/workspaces/Bug-MET/NekoMCP')

from context.manager import ContextManager, MetasploitContext


async def test_context_management():
    """Test the enhanced Metasploit context management"""
    print("Testing Metasploit Context Management...")
    
    # Create context manager
    ctx_manager = ContextManager()
    
    # Initialize it
    await ctx_manager.initialize()
    print("✓ Context Manager initialized")
    
    # Create a test context
    context = await ctx_manager.create_context("test_user", {"test": "data"})
    print(f"✓ Created context: {context.id}")
    
    # Test Metasploit-specific functionality
    await ctx_manager.add_exploit_attempt(context.id, "exploit/test_module", "192.168.1.100", True)
    print("✓ Added exploit attempt to context")
    
    await ctx_manager.add_session_info(context.id, 1, "meterpreter", "Windows x64 session")
    print("✓ Added session info to context")
    
    await ctx_manager.add_target_info(context.id, "192.168.1.100", [{"port": 445, "service": "smb"}])
    print("✓ Added target info to context")
    
    await ctx_manager.add_vulnerability(context.id, "192.168.1.100", "MS17-010", "critical", "SMB vulnerability")
    print("✓ Added vulnerability to context")
    
    # Retrieve and verify the context
    retrieved_context = await ctx_manager.get_context(context.id)
    if retrieved_context:
        metadata = retrieved_context.metadata
        print(f"✓ Retrieved context with {len(metadata['exploit_history'])} exploit attempts")
        print(f"✓ Context has {len(metadata['session_history'])} sessions")
        print(f"✓ Context has {len(metadata['targets_scanned'])} targets")
        print(f"✓ Context has {len(metadata['vulnerabilities_found'])} vulnerabilities")
        
        # Verify specific data
        if metadata['exploit_history']:
            exploit = metadata['exploit_history'][0]
            assert exploit['exploit'] == 'exploit/test_module'
            assert exploit['target'] == '192.168.1.100'
            assert exploit['success'] == True
            print("✓ Exploit data verified")
        
        if metadata['vulnerabilities_found']:
            vuln = metadata['vulnerabilities_found'][0]
            assert vuln['vulnerability'] == 'MS17-010'
            assert vuln['severity'] == 'critical'
            print("✓ Vulnerability data verified")
    
    # Test context data updates
    await ctx_manager.update_context(context.id, {"new": "value", "updated": datetime.utcnow().isoformat()})
    print("✓ Updated context with new data")
    
    # List contexts
    contexts = await ctx_manager.list_contexts("test_user")
    print(f"✓ Listed {len(contexts)} contexts for test_user")
    
    # Cleanup
    await ctx_manager.delete_context(context.id)
    print("✓ Deleted test context")
    
    # Cleanup manager
    await ctx_manager.cleanup()
    print("✓ Context Manager cleaned up")
    
    print("\n✓ All Metasploit context management tests passed!")


if __name__ == "__main__":
    asyncio.run(test_context_management())