from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from registry.journey_registry import MongoJourneyRegistry



class JourneyService:
    """Concrete Journey Service utilizing injected JourneyRegistry."""

    def __init__(self, journey_registry: MongoJourneyRegistry) -> None:
        self.journey_registry = journey_registry

    async def get_all_journeys(self) -> List[Dict[str, Any]]:
        # get_journeys was commented out, so we can return empty or run a query if needed
        return []

    async def get_user_chats(self, username: str) -> List[Dict[str, Any]]:
        # 1. Get all journey IDs for the user
        journey_ids = await self.journey_registry.get_journey_ids_by_username(username)
        if not journey_ids:
            return []

        # Get journey names mapping
        journeys = await self.journey_registry.get_journey_names_by_journey_ids(journey_ids)
        journey_name_map = {j["id"]: j["name"] for j in journeys}

        # 2. Get chat IDs (excluding task chats) by journey ID
        all_chat_journey_items = []
        for jid in journey_ids:
            chat_items = await self.journey_registry.get_chat_ids_by_journey_id_and_username(jid, username)
            all_chat_journey_items.extend(chat_items)

        if not all_chat_journey_items:
            return []

        chat_ids = [item["chat_id"] for item in all_chat_journey_items]
        chat_details = await self.journey_registry.get_chat_details_by_chat_ids(chat_ids)
        chat_details_map = {c["id"]: c for c in chat_details}

        result = []
        for item in all_chat_journey_items:
            cid = item["chat_id"]
            jid = item["journey_id"]
            detail = chat_details_map.get(cid)
            if detail:
                result.append({
                    "id": cid,
                    "title": detail.get("title") or f"Conversation {cid}",
                    "lastInteractionTime": detail.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                    "journeyId": jid,
                    "journeyName": journey_name_map.get(jid) or jid
                })

        # Sort by lastInteractionTime descending
        result.sort(key=lambda x: x["lastInteractionTime"], reverse=True)
        return result

    async def get_user_tasks(self, username: str) -> List[Dict[str, Any]]:
        # 1. Get all journey IDs for the user
        journey_ids = await self.journey_registry.get_journey_ids_by_username(username)
        if not journey_ids:
            return []

        # Get journey names mapping
        journeys = await self.journey_registry.get_journey_names_by_journey_ids(journey_ids)
        journey_name_map = {j["id"]: j["name"] for j in journeys}

        # 2. Get task IDs by journey ID
        all_task_journey_items = []
        for jid in journey_ids:
            task_items = await self.journey_registry.get_task_ids_by_journey_id_and_username(jid, username)
            all_task_journey_items.extend(task_items)

        if not all_task_journey_items:
            return []

        task_ids = [item["task_id"] for item in all_task_journey_items]
        task_details = await self.journey_registry.get_task_details_by_task_ids(task_ids)
        task_details_map = {t["id"]: t for t in task_details}

        result = []
        for item in all_task_journey_items:
            tid = item["task_id"]
            jid = item["journey_id"]
            detail = task_details_map.get(tid)
            if detail:
                result.append({
                    "id": tid,
                    "title": detail.get("title") or f"Task {tid}",
                    "name": detail.get("title") or f"Task {tid}",
                    "status": detail.get("status") or "Open",
                    "assignedTime": detail.get("assignedOn") or "2026-07-23T12:00:00Z",
                    "assignedOn": detail.get("assignedOn") or "2026-07-23T12:00:00Z",
                    "journeyId": jid,
                    "journeyName": journey_name_map.get(jid) or jid
                })

        return result

    async def get_user_journeys(self, username: str) -> List[Dict[str, Any]]:
        # 1. Get all journey IDs for the user
        journey_ids = await self.journey_registry.get_journey_ids_by_username(username)
        if not journey_ids:
            return []

        # 2. Fetch details of only those journeys
        journeys = await self.journey_registry.get_journey_names_by_journey_ids(journey_ids)
        
        result = []
        for j in journeys:
            result.append({
                "id": j["id"],
                "name": j["name"],
                "description": j.get("description", ""),
                "icon": j.get("icon", "rocket"),
                "chats": [],
                "tasks": []
            })
        return result

    async def get_journey_chats_and_messages(self, username: str, journey_id: str) -> Dict[str, Any]:
        # 3. get all chat_ids by using repositry fxn get_chat_ids_by_journey_id_and_username
        chat_journey_items = await self.journey_registry.get_chat_ids_by_journey_id_and_username(journey_id, username)

        # Get journey name mapping
        journeys = await self.journey_registry.get_journey_names_by_journey_ids([journey_id])
        journey_name = journeys[0]["name"] if journeys else journey_id

        chats_list = []
        if chat_journey_items:
            # 4. get each chat detail by fxn get_chat_details_by_chat_ids and sort in descending order by lastinteractiontime
            chat_ids = [item["chat_id"] for item in chat_journey_items]
            chat_details = await self.journey_registry.get_chat_details_by_chat_ids(chat_ids)
            chat_details.sort(key=lambda x: x.get("lastInteractionTime", ""), reverse=True)

            # 5. for the first chat get all messages by fxn get_messages_by_chat_id
            for index, chat in enumerate(chat_details):
                chat_id = chat["id"]
                messages = []
                if index == 0:
                    raw_messages = await self.journey_registry.get_messages_by_chat_id(chat_id)
                    for msg in raw_messages:
                        role = "user" if msg.get("sender") in ["user", "admin"] else "assistant"
                        messages.append({
                            "id": msg["id"],
                            "role": role,
                            "content": msg["content"],
                            "timestamp": msg["timestamp"]
                        })

                chats_list.append({
                    "id": chat_id,
                    "title": chat.get("title") or f"Conversation {chat_id}",
                    "lastInteractionTime": chat.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                    "journeyId": journey_id,
                    "journeyName": journey_name,
                    "messages": messages
                })

        # Get tasks for this journey and user
        task_journey_items = await self.journey_registry.get_task_ids_by_journey_id_and_username(journey_id, username)
        tasks_list = []
        if task_journey_items:
            task_ids = [item["task_id"] for item in task_journey_items]
            task_details = await self.journey_registry.get_task_details_by_task_ids(task_ids)
            task_details_map = {t["id"]: t for t in task_details}

            for item in task_journey_items:
                tid = item["task_id"]
                jid = item["journey_id"]
                detail = task_details_map.get(tid)
                if detail:
                    tasks_list.append({
                        "id": tid,
                        "title": detail.get("title") or f"Task {tid}",
                        "name": detail.get("title") or f"Task {tid}",
                        "status": detail.get("status") or "Open",
                        "assignedTime": detail.get("assignedOn") or "2026-07-23T12:00:00Z",
                        "assignedOn": detail.get("assignedOn") or "2026-07-23T12:00:00Z",
                        "journeyId": jid,
                        "journeyName": journey_name
                    })

        # 6. combine the details in service
        return {"chats": chats_list, "tasks": tasks_list}

    async def get_chat_messages(self, chat_id: str) -> List[Dict[str, Any]]:
        raw_messages = await self.journey_registry.get_messages_by_chat_id(chat_id)
        messages = []
        for msg in raw_messages:
            role = "user" if msg.get("sender") in ["user", "admin"] else "assistant"
            messages.append({
                "id": msg["id"],
                "role": role,
                "content": msg["content"],
                "timestamp": msg["timestamp"]
            })
        return messages

    async def get_task_details(self, task_id: str) -> Optional[Dict[str, Any]]:
        return await self.journey_registry.get_task_details_by_id(task_id)
