from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from agent.orbis_agent import OrbisLangGraphAgent


class BaseQueryService(ABC):
    """Abstract base class for query services."""

    @abstractmethod
    async def process_query(
        self,
        query: str,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Process natural language query using LangGraph agent."""
        pass


class QueryService(BaseQueryService):
    """Concrete Query Service using injected LangGraph agent."""

    def __init__(self, agent: OrbisLangGraphAgent) -> None:
        self.agent = agent

    async def process_query(
        self,
        query: str,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        # Execute injected LangGraph agent graph workflow
        result = await self.agent.run(
            query=query,
            user_id=user_id,
            filters=filters,
        )

        return {
            "query": query,
            "history": result.get("history", []),
            "answer": result.get("answer", f"Processed query: '{query}'"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
