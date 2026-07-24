"""
Seed script — runs on startup and loads mock data into MongoDB if collections are empty.
Safe to re-run (idempotent).
"""
import json
from pathlib import Path

from database.documents import JourneyDocument, ChatDocument, UserDocument


MOCK_FILE = Path(__file__).resolve().parent.parent / "mock_data" / "journey.py"

# Hardcoded seed user (matches existing auth_registry credentials)
SEED_USER = {
    "user_id": "emp_001",
    "username": "admin",
    "password": "admin",  # Plain text for POC
    "role": "Enterprise Admin",
    "name": "Prakhar Kumar",
}


async def seed_db() -> None:
    """Seed MongoDB with mock journey + user data if collections are empty."""
    await _seed_journeys()
    await _seed_users()


async def _seed_journeys() -> None:
    count = await JourneyDocument.count()
    if count > 0:
        print(f"[seed] journeys collection already has {count} documents — skipping seed.")
        return

    if not MOCK_FILE.exists():
        print(f"[seed] Mock file not found at {MOCK_FILE} — skipping journey seed.")
        return

    with open(MOCK_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    journeys = data.get("journeys", [])
    for j in journeys:
        # Create and save all chats for this journey first
        chat_links = []
        for c in j.get("chats", []):
            chat_doc = ChatDocument(
                chat_id=c["id"],
                title=c["title"],
                datetime=c.get("datetime", "2026-07-23T12:00:00Z"),
                lastInteractionTime=c.get("lastInteractionTime", "2026-07-23T12:00:00Z"),
                participants=c.get("participants", []),
                messages=c.get("messages", []),
            )
            await chat_doc.insert()
            chat_links.append(chat_doc)
        
        # Create the journey referencing these chats
        doc = JourneyDocument(
            journey_id=j["id"],
            name=j["name"],
            description=j.get("description", ""),
            icon=j.get("icon", ""),
            chats=chat_links,
            tasks=j.get("tasks", []),
        )
        await doc.insert()
        
    print(f"[seed] Seeded {len(journeys)} journeys and their chats into MongoDB.")


async def _seed_users() -> None:
    count = await UserDocument.count()
    if count > 0:
        print(f"[seed] users collection already has {count} documents — skipping seed.")
        return

    user = UserDocument(**SEED_USER)
    await user.insert()
    print("[seed] Seeded admin user into MongoDB.")
