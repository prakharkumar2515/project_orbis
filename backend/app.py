import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from database.connection import init_db
from database.seed import seed_db
from routers import api_router
from utils.logger import get_logger

settings = get_settings()
logger = get_logger("OrbisApp")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: connect to MongoDB and seed initial data."""
    logger.info("Initializing database connection and seeding mock data...")
    try:
        await init_db(uri=settings.MONGO_URI, db_name=settings.MONGO_DB_NAME)
        await seed_db()
        logger.info(f"🚀 {settings.APP_NAME} initialization complete.")
    except Exception as e:
        logger.error(f"⚠️ Database initialization warning: {e}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}.")


api_prefix = str(settings.API_V1_STR).strip('"').strip("'")

app = FastAPI(
    title=settings.APP_NAME,
    openapi_url=f"{api_prefix}/openapi.json",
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


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    method = request.method
    url = request.url.path
    logger.info(f"Incoming Request: {method} {url}")

    response = await call_next(request)
    duration = round((time.time() - start_time) * 1000, 2)
    logger.info(f"Response: {method} {url} - Status: {response.status_code} ({duration}ms)")
    return response

# Include main router
app.include_router(api_router)
app.include_router(api_router, prefix=api_prefix)
