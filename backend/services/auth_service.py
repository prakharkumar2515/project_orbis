from abc import ABC, abstractmethod
from typing import Dict, Optional

from registry.auth_registry import BaseAuthRegistry


class BaseAuthService(ABC):
    """Abstract base class for authentication service."""

    @abstractmethod
    async def login(self, username: str, password: str) -> Optional[Dict[str, str]]:
        """Log in a user and return user session/token info."""
        pass


class AuthService(BaseAuthService):
    """Concrete Authentication Service using injected AuthRegistry."""

    def __init__(self, auth_registry: BaseAuthRegistry) -> None:
        self.auth_registry = auth_registry

    async def login(self, username: str, password: str) -> Optional[Dict[str, str]]:
        user_info = await self.auth_registry.validate_credentials(username, password)
        if not user_info:
            return None

        # Here we could generate a JWT token. For now, we return a mock token.
        return {
            "access_token": "mock-jwt-token-for-admin-session-12345",
            "token_type": "bearer",
            "user": user_info,
        }
