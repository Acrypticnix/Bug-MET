# Neko MCP Server

An enterprise-grade Model Context Protocol (MCP) server for Metasploit Framework integration, designed for bug bounty and exploitation workflows.

## Overview

Neko MCP Server is a sophisticated Model Context Protocol implementation that provides a secure bridge between AI assistants and the Metasploit Framework. It enables natural language interaction with complex penetration testing workflows while maintaining enterprise-grade security and audit capabilities.

## Features

### Security & Authentication
- JWT-based authentication with configurable expiration
- Role-based access control (RBAC)
- Secure token management with revocation
- Encrypted communications

### Context Management
- Persistent context storage with TTL
- Multi-user context isolation
- Automatic context cleanup
- Context metadata tracking

### MCP Protocol Support
- Standard Model Context Protocol operations
- Metasploit Framework integration
- Extensible tool registration system
- Real-time communication capabilities

### Enterprise Features
- Comprehensive logging and audit trails
- Rate limiting per client
- Health checks and monitoring
- Configuration management

## Architecture

The server follows a modular architecture with these main components:

- **API Layer**: FastAPI-based RESTful endpoints
- **Core MCP**: Model Context Protocol implementation
- **Security**: Authentication and authorization
- **Context**: Context management system
- **Utilities**: Logging, configuration, and helpers

## Prerequisites

- Python 3.10 or higher
- Metasploit Framework with RPC service running
- Compatible MCP client (e.g., Claude Desktop)

## Installation

1. Clone this repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

The server can be configured through environment variables:

```bash
# Server settings
NEKO_HOST=0.0.0.0
NEKO_PORT=8080
NEKO_LOG_LEVEL=INFO
NEKO_DEBUG_MODE=false

# Metasploit settings
MSF_HOST=127.0.0.1
MSF_PORT=55553
MSF_PASSWORD=yourpassword
MSF_SSL=false

# Security settings
JWT_SECRET=your-super-secret-key-change-in-production
JWT_EXPIRATION_MINUTES=30

# Context settings
CONTEXT_RETENTION_HOURS=24
RATE_LIMIT_REQUESTS=100
```

## Usage

Start the Metasploit RPC service:
```bash
msfrpcd -P yourpassword -S -a 127.0.0.1 -p 55553
```

Run the Neko MCP Server:
```bash
cd NekoMCP
python neko_mcp_server.py
```

The server will start on the configured host and port (default: http://localhost:8080).

## MCP Client Integration

### Claude Desktop

For Claude Desktop integration, configure `claude_desktop_config.json`:

```json
{
    "mcpServers": {
        "neko-mcp": {
            "command": "python",
            "args": [
                "/path/to/NekoMCP/neko_mcp_server.py"
            ],
            "env": {
                "MSF_PASSWORD": "yourpassword"
            }
        }
    }
}
```

## API Endpoints

- `GET /health` - Server health check
- `GET /status` - Detailed server status
- `GET /mcp/ping` - MCP server ping
- `POST /mcp/context` - Create a new context
- `GET /mcp/context/{id}` - Get a context
- `PUT /mcp/context/{id}` - Update a context
- `DELETE /mcp/context/{id}` - Delete a context
- `GET /mcp/contexts` - List contexts

## Security Considerations

⚠️ **IMPORTANT SECURITY WARNING**:

This tool provides direct access to Metasploit Framework capabilities, which include powerful exploitation features. Use responsibly and only in environments where you have explicit permission to perform security testing.

- Always validate and review all commands before execution
- Only run in segregated test environments or with proper authorization
- Be aware that post-exploitation commands can result in significant system modifications
- Use strong authentication and secure network connections
- Regularly audit logs for unauthorized access

## Development

### Running Tests

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=.
```

### Code Formatting

```bash
# Format code with black
black .

# Sort imports
isort .

# Check for linting issues
flake8 .
```

## License

Apache 2.0