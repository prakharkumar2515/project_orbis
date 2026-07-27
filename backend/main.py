import os
import uvicorn
from config import get_settings


def main():
    """Entrypoint to run the Project Orbis FastAPI server."""
    settings = get_settings()
    host = str(settings.HOST).strip('"').strip("'")
    port = int(os.environ.get("PORT", settings.PORT))
    print(f"🚀 Starting {settings.APP_NAME} on http://{host}:{port}")
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=False,
    )


if __name__ == "__main__":
    main()
