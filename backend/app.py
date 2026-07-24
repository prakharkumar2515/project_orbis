from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from database.connection import init_db
from database.seed import seed_db
from routers import api_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: connect to MongoDB and seed initial data."""
    await init_db(uri=settings.MONGO_URI, db_name=settings.MONGO_DB_NAME)
    await seed_db()
    yield
    # Shutdown: nothing to clean up for the POC


app = FastAPI(
    title=settings.APP_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include main router
app.include_router(api_router)
app.include_router(api_router, prefix=settings.API_V1_STR)
