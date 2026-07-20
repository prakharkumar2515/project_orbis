from fastapi import Depends

from agent.orbis_agent import OrbisLangGraphAgent, create_orbis_agent
from config import get_settings
from registry.query_registry import BaseQueryRegistry, QueryRegistry
from services.query_service import BaseQueryService, QueryService


def get_query_registry() -> BaseQueryRegistry:
    """Dependency provider for QueryRegistry (handles DB calls)."""
    settings = get_settings()
    return QueryRegistry(db_path=settings.KUZU_DB_PATH)


def get_orbis_agent(
    query_registry: BaseQueryRegistry = Depends(get_query_registry),
) -> OrbisLangGraphAgent:
    """Dependency provider for OrbisLangGraphAgent with QueryRegistry injected."""
    return create_orbis_agent(query_registry=query_registry)


def get_query_service(
    agent: OrbisLangGraphAgent = Depends(get_orbis_agent),
) -> BaseQueryService:
    """Dependency provider for BaseQueryService with OrbisLangGraphAgent injected."""
    return QueryService(agent=agent)
