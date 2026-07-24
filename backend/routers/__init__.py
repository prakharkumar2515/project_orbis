from fastapi import APIRouter
from routers.health import router as health_router
from routers.query import router as query_router
from routers.auth import router as auth_router
from routers.journey import router as journey_router

api_router = APIRouter()

# Include feature routers
api_router.include_router(health_router)
api_router.include_router(query_router)
api_router.include_router(auth_router)
api_router.include_router(journey_router)


