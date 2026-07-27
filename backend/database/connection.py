import certifi
import pymongo.asynchronous.mongo_client as _mc
from beanie import init_beanie

from database.documents import JourneyDocument, ChatDocument, UserDocument


async def init_db(uri: str, db_name: str) -> None:
    """Initialize Beanie with pymongo async client (Beanie 2.x).

    OpenSSL SECLEVEL is patched to 1 in the container image via the Dockerfile,
    so a standard TLS connection with certifi CA verification works for MongoDB Atlas.
    """
    client = _mc.AsyncMongoClient(
        uri,
        tls=True,
        tlsCAFile=certifi.where(),
    )
    await init_beanie(
        database=client[db_name],
        document_models=[
            JourneyDocument,
            ChatDocument,
            UserDocument,
        ],
    )
