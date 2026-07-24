from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseAuthRegistry(ABC):
    """Abstract auth registry for validating credentials."""

    @abstractmethod
    async def validate_credentials(
        self, username: str, password: str
    ) -> Optional[Dict[str, str]]:
        """Validate user credentials and return user info if valid."""
        pass


class MongoAuthRegistry(BaseAuthRegistry):
    """Auth Registry backed by MongoDB via Beanie."""

    def __init__(self, db) -> None:
        self.db = db

    async def validate_credentials(
        self, username: str, password: str
    ) -> Optional[Dict[str, str]]:
        db = self.db

        # Query creds collection
        cred = await db.creds.find_one({"username": username})
        if not cred or cred.get("password") != password:
            return None

        # Query users collection
        user = await db.users.find_one({"username": username})
        if not user:
            return None

        # Query roles
        role_name = "Employee"
        user_role = await db.user_roles.find_one({"username": username})
        if user_role:
            role = await db.roles.find_one({"role_id": user_role["role_id"]})
            if role:
                role_name = "Enterprise Admin" if role["name"] == "admin" else role["name"].capitalize()

        return {
            "user_id": f"emp_{user['emp_id']}" if user.get("emp_id") else "emp_001",
            "username": user["username"],
            "role": role_name,
            "name": f"{user.get('first_name', '')} {user.get('last_name', '')}".strip(),
        }

