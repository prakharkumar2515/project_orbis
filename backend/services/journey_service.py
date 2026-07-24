from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import asyncio
import json
import time

from registry.journey_registry import MongoJourneyRegistry
from utils.orbis_uuid import generate_prefixed_uuid, generate_uuidv7_str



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

    async def generate_id(self, entity_type: str) -> str:
        """
        Generate a prefixed UUIDv7 using functional dependency injection from the registry.
        """
        return await generate_prefixed_uuid(
            entity_type=entity_type,
            get_prefix_fn=self.journey_registry.get_prefix_by_type,
            uuid_fn=generate_uuidv7_str
        )

    async def verify_access(self, username: str, journey_id: str) -> None:
        """
        Verify if the given user has access to the specified journey.
        """
        has_access = await self.journey_registry.verify_user_journey_access(username, journey_id)
        if not has_access:
            raise ValueError(f"User '{username}' does not have access to journey '{journey_id}'")

    async def create_new_chat(self, chat_id: str, title: str, current_time: str, username: str, journey_id: str) -> None:
        """
        Insert chat and its participant/journey linkages in MongoDB.
        """
        # Insert to chats table
        await self.journey_registry.db.chats.insert_one({
            "id": chat_id,
            "title": title,
            "lastInteractionTime": current_time,
            "datetime": current_time
        })

        # Insert to chat_users table
        await self.journey_registry.db.chat_users.insert_one({
            "chat_id": chat_id,
            "username": username
        })

        # Insert to chat_journeys table
        await self.journey_registry.db.chat_journeys.insert_one({
            "chat_id": chat_id,
            "journey_id": journey_id
        })

    async def create_new_message(self, message_id: str, chat_id: str, content: str, current_time: str, username: str) -> None:
        """
        Insert message and its chat linkage in MongoDB.
        """
        # Insert to messages table
        await self.journey_registry.db.messages.insert_one({
            "id": message_id,
            "content": content,
            "timestamp": current_time,
            "username": username
        })

        # Insert to chat_messages table
        await self.journey_registry.db.chat_messages.insert_one({
            "chat_id": chat_id,
            "message_id": message_id
        })

    async def create_chat_record(
        self,
        username: str,
        journey_id: str,
        client_chat_id: str,
        client_message_id: str,
        message_content: str
    ) -> Dict[str, Any]:
        """
        Verify access, create chat, message, and linkage records in MongoDB using helpers.
        """
        # 1. Verify user journey access
        await self.verify_access(username, journey_id)

        # 2. Setup ID and times
        chat_id = await self.generate_id("chat")
        message_id = await self.generate_id("message")
        current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        title = message_content[:50]

        # 3. Create chat and message records
        await self.create_new_chat(chat_id, title, current_time, username, journey_id)
        await self.create_new_message(message_id, chat_id, message_content, current_time, username)

        # 4. Format API response structure
        return {
            "username": username,
            "journey_id": journey_id,
            "client_chat_id": client_chat_id,
            "client_message_id": client_message_id,
            "message_content": message_content,
            "added_record": {
                "username": username,
                "journey_id": journey_id,
                "chat_id": chat_id,
                "messages": [
                    {
                        "id": message_id,
                        "role": username,
                        "content": message_content,
                        "timestamp": current_time
                    }
                ]
            }
        }

    async def create_message_record(
        self,
        username: str,
        journey_id: str,
        chat_id: str,
        client_message_id: str,
        message_content: str
    ) -> Dict[str, Any]:
        """
        Verify access, create chat, message, and linkage records in MongoDB using helpers.
        """
        # 1. Verify user journey access
        await self.verify_access(username, journey_id)

        # 2. Setup ID and times
        message_id = await self.generate_id("message")
        current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # 3. Create chat and message records
        await self.create_new_message(message_id, chat_id, message_content, current_time, username)

        # 4. Format API response structure
        return {
            "username": username,
            "journey_id": journey_id,
            "chat_id": chat_id,
            "client_message_id": client_message_id,
            "message_content": message_content,
            "added_record": {
                "username": username,
                "journey_id": journey_id,
                "chat_id": chat_id,
                "messages": [
                    {
                        "id": message_id,
                        "role": username,
                        "content": message_content,
                        "timestamp": current_time
                    }
                ]
            }
        }

    async def orchestrate_stream_setup(
        self,
        username: str,
        journey_id: str,
        client_chat_id: Optional[str],
        chat_id: Optional[str],
        client_message_id: str,
        message_content: str
    ) -> tuple[str, str, str, str]:
        """
        Verify access, create chat if new, save user message, and resolve assistant message details.
        Returns: (chat_id, user_message_id, assistant_message_id, assistant_timestamp)
        """
        # 1. Verify user journey access
        await self.verify_access(username, journey_id)

        # 2. Resolve chat ID
        resolved_chat_id = chat_id
        if client_chat_id:
            resolved_chat_id = await self.generate_id("chat")
            current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            title = message_content[:50]
            await self.create_new_chat(resolved_chat_id, title, current_time, username, journey_id)

        # 3. Create user message record
        user_message_id = await self.generate_id("message")
        current_time = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        await self.create_new_message(user_message_id, resolved_chat_id, message_content, current_time, username)

        # 4. Generate assistant message details (currenttime_2)
        assistant_message_id = await self.generate_id("message")
        current_time_2 = time.time() + 2
        assistant_timestamp = datetime.fromtimestamp(current_time_2, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        return resolved_chat_id, user_message_id, assistant_message_id, assistant_timestamp

    async def get_streaming_agent_response(
        self,
        chat_id: str,
        assistant_message_id: str,
        assistant_timestamp: str,
        message_content: str,
        task_id: Optional[str] = None
    ):
        """
        Stream mock agent response word-by-word and save the completed message to MongoDB.
        """
        task_suffix = f" for task {task_id}" if task_id else ""
        mock_response = (
            f"Hello! I am Orbis AI, your digital assistant for the journey. "
            f"I have received your message: '{message_content}'. Let's work together to complete your tasks!{task_suffix}"
        )

        words = mock_response.split(" ")
        accumulated_content = ""

        for i, word in enumerate(words):
            chunk = word if i == 0 else " " + word
            accumulated_content += chunk

            yield f"data: {json.dumps({'content': chunk, 'id': assistant_message_id, 'username': 'orbis', 'timestamp': assistant_timestamp, 'chat_id': chat_id})}\n\n"
            await asyncio.sleep(0.08)

        # Store message to DB
        await self.create_new_message(
            message_id=assistant_message_id,
            chat_id=chat_id,
            content=accumulated_content,
            current_time=assistant_timestamp,
            username="orbis"
        )

        yield "data: [DONE]\n\n"

