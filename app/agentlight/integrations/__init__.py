"""Built-in agent integrations."""
from agentlight.integrations import claude_code, copilot, cursor  # noqa: F401  (registers)
from agentlight.integrations.base import Integration, available, get_integration, normalize, register

__all__ = ["Integration", "available", "get_integration", "normalize", "register"]
