"""
Configuration settings for Neko MCP Server
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables or defaults"""

    # Application settings
    app_name: str = "Neko MCP Server"
    app_version: str = "1.0.0"
    debug_mode: bool = False

    # Server settings
    server_host: str = "0.0.0.0"
    server_port: int = 8080

    # Logging settings
    log_level: str = "INFO"

    # Metasploit connection settings
    msf_host: str = os.getenv("MSF_HOST", "127.0.0.1")
    msf_port: int = int(os.getenv("MSF_PORT", "55553"))
    msf_password: str = os.getenv("MSF_PASSWORD", "yourpassword")
    msf_ssl: bool = os.getenv("MSF_SSL", "false").lower() == "true"

    # Security settings
    jwt_secret: str = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30

    # Context settings
    context_retention_hours: int = 24  # How long to retain context data

    # API Rate limiting
    rate_limit_requests: int = 100  # Requests per minute per client
    rate_limit_window: int = 60  # Time window in seconds

    # Timeouts
    msf_connection_timeout: int = 30  # Timeout for MSF connections in seconds
    msf_command_timeout: int = 60  # Timeout for MSF commands in seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings instance"""
    return Settings()