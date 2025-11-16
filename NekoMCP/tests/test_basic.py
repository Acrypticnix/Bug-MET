"""
Basic tests for Neko MCP Server
"""
import pytest
import asyncio
from fastapi.testclient import TestClient

# Import the main app
from neko_mcp_server import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    """Test the health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert "version" in data
    assert "connected_clients" in data
    assert "uptime" in data
    assert data["status"] == "healthy"


def test_ping_endpoint(client):
    """Test the MCP ping endpoint"""
    response = client.get("/mcp/ping")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "status" in data
    assert data["message"] == "Neko MCP Server is running"
    assert data["status"] == "ok"


def test_server_status(client):
    """Test the server status endpoint"""
    response = client.get("/status")
    assert response.status_code == 200
    
    data = response.json()
    assert "uptime" in data
    assert "initialized" in data
    assert "active_clients" in data
    assert "tools_registered" in data
    assert "timestamp" in data