import uvicorn
from config import get_settings


def main():
    """Entrypoint to run the Project Orbis FastAPI server."""
    settings = get_settings()
    print(f"🚀 Starting {settings.APP_NAME} on http://{settings.HOST}:{settings.PORT}")
    uvicorn.run(
        "app:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )


if __name__ == "__main__":
    main()
