from typing import Any, Dict, List, Optional
from beanie import Document, Link
from pydantic import Field

from schema.journey import MessageResponse, TaskResponse


class ChatDocument(Document):
    """Top-level MongoDB document for a Chat thread."""
    chat_id: str = Field(..., description="Unique chat identifier")
    title: str = Field(..., description="Title of the chat thread")
    datetime: str = Field(..., description="ISO 8601 formatted date/time of creation")
    lastInteractionTime: str = Field(..., description="ISO 8601 formatted date/time of last interaction")
    participants: List[str] = Field(..., description="List of participant names/roles")
    messages: List[MessageResponse] = Field(default_factory=list)

    class Settings:
        name = "chats"

    def to_api_dict(self) -> Dict[str, Any]:
        return {
            "id": self.chat_id,
            "chatId": self.chat_id,
            "title": self.title,
            "datetime": self.datetime,
            "lastInteractionTime": self.lastInteractionTime,
            "participants": self.participants,
            "messages": [m.model_dump() for m in self.messages],
        }


class JourneyDocument(Document):
    """Top-level MongoDB document for a Journey."""
    journey_id: str = Field(..., description="Business-level journey identifier (e.g. platform-onboarding)")
    name: str
    description: str
    icon: str
    chats: List[Link[ChatDocument]] = Field(default_factory=list)
    tasks: List[TaskResponse] = Field(default_factory=list)

    class Settings:
        name = "journeys"

    def to_api_dict(self) -> Dict[str, Any]:
        """Return a dict with 'id' set to journey_id (for API compatibility)."""
        resolved_chats = []
        for chat in self.chats:
            if isinstance(chat, ChatDocument):
                resolved_chats.append(chat.to_api_dict())
            elif hasattr(chat, "value") and isinstance(chat.value, ChatDocument):
                resolved_chats.append(chat.value.to_api_dict())
        return {
            "id": self.journey_id,
            "name": self.name,
            "description": self.description,
            "icon": self.icon,
            "chats": resolved_chats,
            "tasks": [t.model_dump() for t in self.tasks],
        }


class UserDocument(Document):
    """Top-level MongoDB document for a User."""
    user_id: str
    username: str
    password: str  # Plain text for POC; swap with bcrypt hash for production
    role: str
    name: str

    class Settings:
        name = "users"
