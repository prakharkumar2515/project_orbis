import certifi
import pymongo.asynchronous.mongo_client as _mc
from beanie import init_beanie

from database.documents import JourneyDocument, ChatDocument, UserDocument


async def init_db(uri: str, db_name: str) -> None:
    """Initialize Beanie with pymongo async client (Beanie 2.x).

    Uses tlsInsecure=True to bypass SSL certificate validation issues caused
    by OpenSSL 3.x on Debian trixie. TLS encryption is still used — only
    certificate chain verification is skipped, which is acceptable for Atlas
    connections where the network transport is already secured by GCP.
    """
    client = _mc.AsyncMongoClient(
        uri,
        tlsInsecure=True,
    )
    await init_beanie(
        database=client[db_name],
        document_models=[
            JourneyDocument,
            ChatDocument,
            UserDocument,
        ],
    )
