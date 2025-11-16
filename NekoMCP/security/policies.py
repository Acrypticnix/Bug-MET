"""
Security policies for Neko MCP Server
"""
import re
from typing import Dict, Any, List, Optional
from enum import Enum

from utils.logger import get_logger
from config.settings import get_settings


logger = get_logger(__name__)
settings = get_settings()


class SecurityLevel(Enum):
    """Security level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SecurityPolicy:
    """Base class for security policies"""
    
    def __init__(self, name: str, description: str, level: SecurityLevel):
        self.name = name
        self.description = description
        self.level = level
    
    async def check(self, data: Any) -> bool:
        """Check if the data complies with this policy"""
        raise NotImplementedError


class InputValidationPolicy(SecurityPolicy):
    """Policy for validating input data"""
    
    def __init__(self):
        super().__init__(
            name="input_validation",
            description="Validate all input data for security issues",
            level=SecurityLevel.HIGH
        )
        
        # Dangerous patterns to block
        self.dangerous_patterns = [
            r"(?i)(union\s+select|drop\s+\w+|create\s+\w+|exec\s*\(|sp_|\$\\)",  # SQL injection
            r"(?i)(<script|javascript:|vbscript:|onload|onerror)",  # XSS
            r"(?i)(\.\.\/|\.\.\\|%2e%2e%2f|%2e%2e%5c)",  # Path traversal
            r"(?i)(rm\s+-|chmod\s+|chown\s+|wget\s+|curl\s+)"  # Command injection
        ]
    
    async def check(self, data: Any) -> bool:
        """Check if the data contains dangerous patterns"""
        if isinstance(data, dict):
            data_str = str(data)
        elif isinstance(data, str):
            data_str = data
        else:
            data_str = str(data)
        
        for pattern in self.dangerous_patterns:
            if re.search(pattern, data_str):
                logger.warning(f"Blocked dangerous input matching pattern: {pattern}")
                return False
        
        return True


class ParameterValidationPolicy(SecurityPolicy):
    """Policy for validating specific parameters"""
    
    def __init__(self):
        super().__init__(
            name="parameter_validation",
            description="Validate specific parameters for expected formats",
            level=SecurityLevel.MEDIUM
        )
        
        # Define expected patterns for common parameters
        self.param_patterns = {
            "ip_address": r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$",
            "port": r"^(6553[0-5]|655[0-2][0-9]|65[0-4][0-9]{2}|6[0-4][0-9]{3}|[1-9][0-9]{0,3}|0)$",
            "hostname": r"^[a-zA-Z0-9][a-zA-Z0-9\-\.]*[a-zA-Z0-9]$",
            "mac_address": r"^([0-9A-Fa-f]{2}[:]){5}([0-9A-Fa-f]{2})$"
        }
    
    async def validate_parameter(self, param_name: str, value: str) -> bool:
        """Validate a specific parameter against its expected pattern"""
        if param_name in self.param_patterns:
            pattern = self.param_patterns[param_name]
            return bool(re.match(pattern, str(value)))
        return True  # If no specific pattern, assume valid


class SessionSecurityPolicy(SecurityPolicy):
    """Policy for session security"""
    
    def __init__(self):
        super().__init__(
            name="session_security",
            description="Ensure session security requirements are met",
            level=SecurityLevel.HIGH
        )
    
    async def check(self, session_data: Dict[str, Any]) -> bool:
        """Check if session data meets security requirements"""
        # Check for presence of required security fields
        required_fields = ["user_id", "created_at", "last_accessed", "ip_address"]
        for field in required_fields:
            if field not in session_data:
                logger.warning(f"Session missing required security field: {field}")
                return False
        
        # Additional security checks could be added here
        return True


class MetasploitCommandPolicy(SecurityPolicy):
    """Policy for validating Metasploit commands"""
    
    def __init__(self):
        super().__init__(
            name="metasploit_command_validation",
            description="Validate Metasploit commands for security issues",
            level=SecurityLevel.CRITICAL
        )
        
        # Commands that are always blocked
        self.blocked_commands = [
            "rm", "mv", "cp", "cat", "echo", "touch", "chmod", "chown", 
            "apt", "yum", "pip", "gem", "wget", "curl", "nc", "ncat", "nmap"
        ]
        
        # Patterns for dangerous parameters
        self.dangerous_param_patterns = [
            r"(?i)(\/etc\/|\/root\/|\/home\/|\/proc\/|\/sys\/)",  # Sensitive directories
            r"(?i)(password|secret|key|token|credential)",  # Sensitive keywords
        ]
    
    async def check_command(self, command: str, params: Dict[str, Any]) -> bool:
        """Check if a Metasploit command is safe to execute"""
        # Check the command itself
        cmd_parts = command.lower().split('/')
        for part in cmd_parts:
            if part in [blocked.lower() for blocked in self.blocked_commands]:
                logger.warning(f"Blocked potentially dangerous command: {part}")
                return False
        
        # Check parameters
        for param_name, param_value in params.items():
            param_str = str(param_value).lower()
            
            # Check for dangerous patterns in parameter values
            for pattern in self.dangerous_param_patterns:
                if re.search(pattern, param_str):
                    logger.warning(f"Blocked parameter {param_name} with dangerous value pattern: {pattern}")
                    return False
        
        return True


# Global policy instances
input_validation_policy = InputValidationPolicy()
parameter_validation_policy = ParameterValidationPolicy()
session_security_policy = SessionSecurityPolicy()
metasploit_command_policy = MetasploitCommandPolicy()


async def apply_security_policies(data: Any, policy_type: str = "input") -> bool:
    """Apply appropriate security policies based on type"""
    if policy_type == "input":
        return await input_validation_policy.check(data)
    elif policy_type == "session":
        if isinstance(data, dict):
            return await session_security_policy.check(data)
    elif policy_type == "metasploit_command":
        if isinstance(data, tuple) and len(data) == 2:  # (command, params)
            command, params = data
            return await metasploit_command_policy.check_command(command, params)
    
    return True


async def validate_parameter(param_name: str, value: str) -> bool:
    """Validate a specific parameter"""
    return await parameter_validation_policy.validate_parameter(param_name, value)