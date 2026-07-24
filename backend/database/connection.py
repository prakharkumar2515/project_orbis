import pymongo.asynchronous.mongo_client as _mc
from beanie import init_beanie

from database.documents import JourneyDocument, ChatDocument, UserDocument


async def init_db(uri: str, db_name: str) -> None:
    """Initialize Beanie with pymongo async client (Beanie 2.x)."""
    client = _mc.AsyncMongoClient(uri)
    await init_beanie(
        database=client[db_name],
        document_models=[
            JourneyDocument,
            ChatDocument,
            UserDocument,
        ],
    )
