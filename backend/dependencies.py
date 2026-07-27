from pathlib import Path
from fastapi import Depends, HTTPException, status

from agent.orbis_agent import OrbisLangGraphAgent, create_orbis_agent
from config import get_settings
from registry.query_registry import BaseQueryRegistry, QueryRegistry
from registry.auth_registry import BaseAuthRegistry, MongoAuthRegistry
from registry.journey_registry import MongoJourneyRegistry
from services.query_service import BaseQueryService, QueryService
from services.auth_service import BaseAuthService, AuthService
from services.journey_service import JourneyService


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


def get_mongo_db():
    """Return the pymongo database from the Beanie document settings.

    Raises HTTP 503 if the database was not initialized on startup (e.g. due to
    a transient MongoDB connection failure). This prevents opaque 500 errors from
    a CollectionWasNotInitialized exception propagating to the client.
    """
    try:
        from beanie.exceptions import CollectionWasNotInitialized
        from database.documents import JourneyDocument
        return JourneyDocument.get_settings().pymongo_db
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not available. The service is starting up or the database connection failed.",
        )



def get_auth_registry(db = Depends(get_mongo_db)) -> BaseAuthRegistry:
    """Dependency provider for AuthRegistry — MongoDB-backed."""
    return MongoAuthRegistry(db)


def get_auth_service(
    auth_registry: BaseAuthRegistry = Depends(get_auth_registry),
) -> BaseAuthService:
    """Dependency provider for AuthService with AuthRegistry injected."""
    return AuthService(auth_registry=auth_registry)


def get_journey_registry(db = Depends(get_mongo_db)) -> MongoJourneyRegistry:
    """Dependency provider for JourneyRegistry — MongoDB-backed."""
    return MongoJourneyRegistry(db)


def get_journey_service(
    journey_registry: MongoJourneyRegistry = Depends(get_journey_registry),
) -> JourneyService:
    """Dependency provider for JourneyService."""
    return JourneyService(journey_registry=journey_registry)
