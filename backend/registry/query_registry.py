from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, Optional


class BaseQueryRegistry(ABC):
    """Abstract query registry for handling database calls and data fetching."""

    @abstractmethod
    async def fetch_query_data(
        self,
        query: str,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute database queries and return fetched data."""
        pass


class QueryRegistry(BaseQueryRegistry):
    """Query Registry responsible for executing DB calls against MongoDB."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path

    async def fetch_query_data(
        self,
        query: str,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        from database.documents import JourneyDocument, ChatDocument, UserDocument

        query_str = query.strip()
        if not query_str:
            return {
                "query": query,
                "user_id": user_id,
                "records": [],
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        # 1. Search Users directly from users collection
        db = JourneyDocument.get_settings().pymongo_db
        users_cursor = db.users.find(
            {
                "$or": [
                    {"first_name": {"$regex": query_str, "$options": "i"}},
                    {"last_name": {"$regex": query_str, "$options": "i"}},
                    {"username": {"$regex": query_str, "$options": "i"}}
                ]
            }
        )
        users = await users_cursor.to_list(length=100)

        # 2. Search Chats directly from chats collection (including message search)
        msg_matches_cursor = db.messages.find({"content": {"$regex": query_str, "$options": "i"}})
        msg_matches = await msg_matches_cursor.to_list(length=500)
        matching_chat_ids = set()
        if msg_matches:
            msg_ids = [m["id"] for m in msg_matches]
            cm_cursor = db.chat_messages.find({"message_id": {"$in": msg_ids}})
            cm_list = await cm_cursor.to_list(length=1000)
            for cm in cm_list:
                matching_chat_ids.add(cm["chat_id"])

        chats_cursor = db.chats.find(
            {
                "$or": [
                    {"title": {"$regex": query_str, "$options": "i"}},
                    {"id": {"$in": list(matching_chat_ids)}}
                ]
            }
        )
        chats = await chats_cursor.to_list(length=100)

        # 3. Search Journeys directly from journeys collection
        journeys_cursor = db.journeys.find(
            {
                "$or": [
                    {"name": {"$regex": query_str, "$options": "i"}},
                    {"description": {"$regex": query_str, "$options": "i"}}
                ]
            }
        )
        journeys = await journeys_cursor.to_list(length=100)

        # 4. Search Tasks directly from tasks collection
        db = JourneyDocument.get_settings().pymongo_db
        tasks_cursor = db.tasks.find(
            {
                "$or": [
                    {"title": {"$regex": query_str, "$options": "i"}},
                    {"shortDescription": {"$regex": query_str, "$options": "i"}},
                    {"longDescription": {"$regex": query_str, "$options": "i"}},
                    {"status": {"$regex": query_str, "$options": "i"}},
                    {"category": {"$regex": query_str, "$options": "i"}},
                    {"tags": {"$regex": query_str, "$options": "i"}}
                ]
            }
        )
        tasks = await tasks_cursor.to_list(length=100)
        matching_tasks = []
        for t in tasks:
            # Look up journey_id from task_journeys
            tj = await db.task_journeys.find_one({"task_id": t["id"]})
            journey_id = tj["journey_id"] if tj else ""

            # Look up journey name
            journey_name = ""
            if journey_id:
                j_doc = await db.journeys.find_one({"id": journey_id})
                if j_doc:
                    journey_name = j_doc["name"]

            matching_tasks.append({
                "type": "task",
                "id": t["id"],
                "title": t["title"],
                "shortDescription": t.get("shortDescription"),
                "longDescription": t.get("longDescription"),
                "status": t["status"],
                "priority": t["priority"],
                "category": t["category"],
                "progress": t.get("progress", 0),
                "journey_name": journey_name,
                "journey_id": journey_id
            })

        # Build combined records list
        records = []
        for u in users:
            records.append({
                "type": "user",
                "id": u.get("user_id") or str(u.get("emp_id")),
                "name": f"{u.get('first_name', '')} {u.get('last_name', '')}".strip(),
                "role": u.get("role") or "Employee",
                "username": u["username"]
            })
        for j in journeys:
            records.append({
                "type": "journey",
                "id": j["id"],
                "name": j["name"],
                "description": j.get("description", "")
            })
        for c in chats:
            c_id = c["id"]
            cm_cursor = db.chat_messages.find({"chat_id": c_id})
            cm_list = await cm_cursor.to_list(length=1000)
            msg_ids = [cm["message_id"] for cm in cm_list]
            messages = []
            if msg_ids:
                msg_cursor = db.messages.find({"id": {"$in": msg_ids}})
                msg_list = await msg_cursor.to_list(length=1000)
                msg_list.sort(key=lambda m: m.get("timestamp", ""))
                for m in msg_list:
                    role = "user" if m.get("username") == "admin" else "assistant"
                    messages.append({
                        "id": m["id"],
                        "role": role,
                        "timestamp": m.get("timestamp"),
                        "content": m["content"]
                    })
            records.append({
                "type": "chat",
                "id": c_id,
                "title": c.get("title", "Conversation"),
                "messages": messages
            })
        records.extend(matching_tasks)

        return {
            "query": query,
            "user_id": user_id,
            "records": records,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
