"""
Test to verify Neko MCP Server basic functionality
"""
import sys
import os

# Add the NekoMCP directory to the path so we can import from it
sys.path.insert(0, '/workspaces/Bug-MET/NekoMCP')

def test_imports():
    """Test that all modules can be imported without errors"""
    try:
        from neko_mcp_server import app
        print("✓ Main application imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import main application: {e}")
        return False
    
    try:
        from core.mcp_server import MCPServer
        print("✓ MCP Server imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import MCP Server: {e}")
        return False
    
    try:
        from core.metasploit_client import MetasploitClient
        print("✓ Metasploit Client imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Metasploit Client: {e}")
        return False
    
    try:
        from security.auth import AuthManager
        print("✓ Auth Manager imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Auth Manager: {e}")
        return False
    
    try:
        from context.manager import ContextManager
        print("✓ Context Manager imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Context Manager: {e}")
        return False
    
    # Try to import tools
    try:
        from tools import exploits
        print("✓ Exploits tool imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Exploits tool: {e}")
        return False
    
    try:
        from tools import payloads
        print("✓ Payloads tool imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Payloads tool: {e}")
        return False
    
    try:
        from tools import sessions
        print("✓ Sessions tool imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Sessions tool: {e}")
        return False
    
    return True


if __name__ == "__main__":
    print("Testing Neko MCP Server imports...")
    success = test_imports()
    
    if success:
        print("\n✓ All modules imported successfully!")
    else:
        print("\n✗ Some modules failed to import")
        sys.exit(1)