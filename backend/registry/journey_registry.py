from typing import Any, Dict, List, Optional
from utils.orbis_uuid import generate_prefixed_uuid, generate_uuidv7_str

class MongoJourneyRegistry:
    """Journey Registry backed by MongoDB via Beanie, supporting fully normalized schemas."""

    def __init__(self, db) -> None:
        self.db = db
    '''
    async def get_journeys(self, journey_ids: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        db = self.db

        # 1. Fetch journeys from journeys collection (optionally filtered by IDs)
        query = {}
        if journey_ids is not None:
            query["id"] = {"$in": journey_ids}

        journeys_cursor = db.journeys.find(query)
        journeys = await journeys_cursor.to_list(length=100)

        # 2. Fetch all users for lookup
        users_cursor = db.users.find({})
        users_list = await users_cursor.to_list(length=100)
        users_map = {str(u["emp_id"]): u for u in users_list}

        # 3. For each journey, construct the payload
        api_journeys = []
        for j in journeys:
            j_id = j["id"]

            # Map icon based on journey_id
            icon = "rocket"
            if "compliance" in j_id:
                icon = "shield"
            elif "incident" in j_id:
                icon = "activity"

            # A. Fetch chats for this journey
            cj_cursor = db.chat_journeys.find({"journey_id": j_id})
            cj_list = await cj_cursor.to_list(length=100)
            chat_ids = [cj["chat_id"] for cj in cj_list]

            chats = []
            if chat_ids:
                chats_cursor = db.chats.find({"id": {"$in": chat_ids}})
                chats_list = await chats_cursor.to_list(length=100)
                for c in chats_list:
                    c_id = c["id"]
                    # Fetch messages for this chat
                    cm_cursor = db.chat_messages.find({"chat_id": c_id})
                    cm_list = await cm_cursor.to_list(length=1000)
                    msg_ids = [cm["message_id"] for cm in cm_list]

                    messages = []
                    if msg_ids:
                        msg_cursor = db.messages.find({"id": {"$in": msg_ids}})
                        msg_list = await msg_cursor.to_list(length=1000)
                        # Sort messages by timestamp ascending
                        msg_list.sort(key=lambda m: m.get("timestamp", ""))
                        for m in msg_list:
                            # Map username to role: 'admin' -> 'user', 'orbis' -> 'assistant'
                            role = "user" if m.get("username") == "admin" else "assistant"
                            messages.append({
                                "id": m["id"],
                                "role": role,
                                "timestamp": m.get("timestamp") or c.get("datetime", "2026-07-23T12:00:00Z"),
                                "content": m["content"]
                            })

                    chats.append({
                        "id": c_id,
                        "chatId": c_id,
                        "title": c.get("title", "Conversation"),
                        "datetime": c.get("datetime") or c.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                        "lastInteractionTime": c.get("lastInteractionTime") or c.get("datetime") or "2026-07-23T12:00:00Z",
                        "participants": c.get("participants") or ["Employee", "Orbis AI"],
                        "messages": messages
                    })

            # B. Fetch tasks for this journey
            tj_cursor = db.task_journeys.find({"journey_id": j_id})
            tj_list = await tj_cursor.to_list(length=100)
            task_ids = [tj["task_id"] for tj in tj_list]

            tasks = []
            if task_ids:
                tasks_cursor = db.tasks.find({"id": {"$in": task_ids}})
                tasks_list = await tasks_cursor.to_list(length=100)
                for t in tasks_list:
                    t_id = t["id"]

                    # Fetch related resources
                    rt_cursor = db.resource_tasks.find({"task_id": t_id})
                    rt_list = await rt_cursor.to_list(length=100)
                    res_ids = [rt["resource_id"] for rt in rt_list]

                    related_resources = []
                    if res_ids:
                        res_cursor = db.resources.find({"id": {"$in": res_ids}})
                        res_list = await res_cursor.to_list(length=100)
                        for r in res_list:
                            related_resources.append({
                                "id": r["id"],
                                "label": r["label"],
                                "type": r.get("type", "Link"),
                                "url": r["url"]
                            })

                    # Fetch task chat
                    task_chat = None
                    tc_doc = await db.task_chats.find_one({"task_id": t_id})
                    if tc_doc:
                        tc_chat = await db.chats.find_one({"id": tc_doc["chat_id"]})
                        if tc_chat:
                            tc_id = tc_chat["id"]
                            # Fetch messages for task chat
                            tcm_cursor = db.chat_messages.find({"chat_id": tc_id})
                            tcm_list = await tcm_cursor.to_list(length=1000)
                            tc_msg_ids = [tcm["message_id"] for tcm in tcm_list]

                            tc_messages = []
                            if tc_msg_ids:
                                tc_msg_cursor = db.messages.find({"id": {"$in": tc_msg_ids}})
                                tc_msg_list = await tc_msg_cursor.to_list(length=1000)
                                tc_msg_list.sort(key=lambda m: m.get("timestamp", ""))
                                for m in tc_msg_list:
                                    role = "user" if m.get("username") == "admin" else "assistant"
                                    tc_messages.append({
                                        "id": m["id"],
                                        "role": role,
                                        "timestamp": m.get("timestamp") or tc_chat.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                                        "content": m["content"]
                                    })

                            task_chat = {
                                "chatId": tc_id,
                                "lastInteractionTime": tc_chat.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                                "messages": tc_messages
                            }

                    # Map assignedBy
                    assigned_by = None
                    created_by_id = str(t.get("assignedBy", ""))
                    if created_by_id in users_map:
                        u = users_map[created_by_id]
                        assigned_by = {
                            "id": str(u["emp_id"]),
                            "name": f"{u['first_name']} {u['last_name']}",
                            "designation": "Manager" if u["username"] == "admin" else "Assistant"
                        }

                    # Map assignedTo
                    assigned_to = None
                    assigned_to_id = str(t.get("assignedTo", ""))
                    if assigned_to_id in users_map:
                        u = users_map[assigned_to_id]
                        assigned_to = {
                            "id": str(u["emp_id"]),
                            "name": f"{u['first_name']} {u['last_name']}"
                        }

                    # Fallbacks for optional fields not in collections
                    tasks.append({
                        "id": t_id,
                        "title": t["title"],
                        "shortDescription": t.get("shortDescription"),
                        "longDescription": t.get("longDescription"),
                        "status": t["status"],
                        "priority": t["priority"],
                        "category": t["category"],
                        "progress": t.get("progress", 0),
                        "assignedBy": assigned_by,
                        "assignedTo": assigned_to,
                        "assignedOn": t.get("assignedOn"),
                        "startDate": t.get("startDate") or t.get("assignedOn"),
                        "deadline": t.get("deadline"),
                        "completedOn": t.get("completedOn"),
                        "estimatedDuration": t.get("estimatedDuration"),
                        "actualDuration": t.get("actualDuration"),
                        "tags": t.get("tags", []),
                        "relatedResources": related_resources,
                        "dependencies": [],
                        "checklist": [],
                        "attachments": [],
                        "taskChat": task_chat,
                        "history": [],
                        "metadata": None
                    })

            api_journeys.append({
                "id": j_id,
                "name": j["name"],
                "description": j.get("description", ""),
                "icon": icon,
                "chats": chats,
                "tasks": tasks
            })

        return api_journeys
        '''

    async def generate_id(self, entity_type: str) -> str:
        return await generate_prefixed_uuid(
            entity_type=entity_type,
            get_prefix_fn=self.get_prefix_by_type,
            uuid_fn=generate_uuidv7_str
        )

    async def get_user_full_name_by_username(self, username: str) -> str:
        db = self.db
        user_doc = await db.users.find_one({"username": username})
        if not user_doc:
            return username
        first = user_doc.get("first_name", "")
        last = user_doc.get("last_name", "")
        if first or last:
            return f"{first} {last}".strip()
        return user_doc.get("name") or username

    async def get_journey_ids_by_username(self, username: str) -> List[str]:
        db = self.db
        cursor = db.user_journeys.find({"username": username})
        docs = await cursor.to_list(length=100)
        return [doc["journey_id"] for doc in docs]
    
    async def get_journey_names_by_journey_ids(self, journey_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.journeys.find({"id": {"$in": journey_ids}})
        docs = await cursor.to_list(length=1000)
        return [{
            "id": doc["id"],
            "name": doc["name"],
            "description": doc.get("description", ""),
            "icon": doc.get("icon", "rocket")
        } for doc in docs]

    async def get_chat_ids_by_journey_id_and_username(self, journey_id: str, username: str) -> List[str]:
        db = self.db
        # use chat_users to get all chat_ids for a username
        cursor = db.chat_users.find({"username": username})
        docs = await cursor.to_list(length=1000)
        chat_ids = [doc["chat_id"] for doc in docs]
        # 2. use chat_journeys to get all where journey_id is given journey_id and chat_id is in chat_ids
        cursor = db.chat_journeys.find({"journey_id": journey_id, "chat_id": {"$in": chat_ids}})
        docs = await cursor.to_list(length=1000)
        chat_journey_dict = [{"chat_id" : doc["chat_id"], "journey_id" : doc["journey_id"]} for doc in docs]
        
        given_chat_ids = [item["chat_id"] for item in chat_journey_dict]
        if not given_chat_ids:
            return []

        # Find which of the given_chat_ids are present in task_chats
        tc_cursor = db.task_chats.find({"chat_id": {"$in": given_chat_ids}})
        tc_docs = await tc_cursor.to_list(length=1000)
        task_chat_ids = {doc["chat_id"] for doc in tc_docs}

        # Filter out the task chats
        normal_chat_ids = [cid for cid in given_chat_ids if cid not in task_chat_ids]
        return [i for i in chat_journey_dict if i["chat_id"] in normal_chat_ids]

    async def get_chat_details_by_chat_ids(self, chat_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.chats.find({"id": {"$in": chat_ids}})
        docs = await cursor.to_list(length=1000)
        return [{"id": doc["id"], "title": doc["title"], "lastInteractionTime": doc["lastInteractionTime"]} for doc in docs]

    # TODO get all messages by chat_id
    async def get_messages_by_chat_id(self, chat_id: str) -> List[Dict[str, Any]]:
        db = self.db
        # 1. Try to find message IDs in chat_messages mapping table first
        tcm_cursor = db.chat_messages.find({"chat_id": chat_id})
        tcm_list = await tcm_cursor.to_list(length=1000)
        if tcm_list:
            msg_ids = [tcm["message_id"] for tcm in tcm_list]
            msg_cursor = db.messages.find({"id": {"$in": msg_ids}})
            docs = await msg_cursor.to_list(length=1000)
            docs.sort(key=lambda m: m.get("timestamp", ""))
            return [{
                "id": doc["id"],
                "content": doc["content"],
                "sender": doc.get("sender") or ("user" if doc.get("username") == "admin" else "assistant"),
                "timestamp": doc.get("timestamp") or "2026-07-23T12:00:00Z"
            } for doc in docs]

        # 2. Fallback to direct lookup on messages by chat_id
        cursor = db.messages.find({"chat_id": chat_id})
        docs = await cursor.to_list(length=1000)
        docs.sort(key=lambda m: m.get("timestamp", ""))
        return [{
            "id": doc["id"],
            "content": doc["content"],
            "sender": doc.get("sender") or doc.get("username") or "assistant",
            "timestamp": doc.get("timestamp") or "2026-07-23T12:00:00Z"
        } for doc in docs]

    async def get_task_ids_by_journey_id_and_username(self, journey_id: str, username: str) -> List[Dict[str, str]]:
        db = self.db
        cursor = db.task_users.find({"username": username})
        docs = await cursor.to_list(length=1000)
        task_ids = [doc["task_id"] for doc in docs]

        # Normalize private space journey_id
        journey_ids = [journey_id]
        if journey_id == "emp_001_spaec":
            journey_ids.append("emp_001_space")
        elif journey_id == "emp_001_space":
            journey_ids.append("emp_001_spaec")

        # task_journeys: get journey_id for each task matching the filtered journey_ids
        cursor = db.task_journeys.find({"task_id": {"$in": task_ids}, "journey_id": {"$in": journey_ids}})
        docs = await cursor.to_list(length=1000)
        task_journey_dict = [{"task_id" : doc["task_id"], "journey_id" : doc["journey_id"]} for doc in docs]

        return task_journey_dict

    async def get_task_details_by_task_ids(self, task_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.tasks.find({"id": {"$in": task_ids}})
        docs = await cursor.to_list(length=1000)
        return [{"id": doc["id"], "shortDescription": doc["shortDescription"], "status": doc["status"], "title": doc["title"], "assignedOn": doc["assignedOn"]} for doc in docs]




    # TODO get all chat id by journey id
    async def get_chat_ids_by_journey_id(self, journey_id: str) -> List[str]:
        db = self.db
        cursor = db.chat_journeys.find({"journey_id": journey_id})
        docs = await cursor.to_list(length=1000)
        return [doc["chat_id"] for doc in docs]
        
    async def get_chat_journeys_by_journey_ids(self, journey_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.chat_journeys.find({"journey_id": {"$in": journey_ids}})
        return await cursor.to_list(length=1000)
    
    async def get_chat_details_by_chat_ids(self, chat_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.chats.find({"id": {"$in": chat_ids}})
        docs = await cursor.to_list(length=1000)
        return [{"id": doc["id"], "title": doc["title"], "lastInteractionTime": doc["lastInteractionTime"]} for doc in docs]

    # TODO get task id by journey id
    async def get_chat_users_by_username(self, username: str) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.chat_users.find({"username": username})
        return await cursor.to_list(length=1000)

    async def get_chats_by_ids(self, chat_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.chats.find({"id": {"$in": chat_ids}})
        return await cursor.to_list(length=1000)

    async def get_task_journeys_by_journey_ids(self, journey_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.task_journeys.find({"journey_id": {"$in": journey_ids}})
        return await cursor.to_list(length=1000)

    async def get_task_users_by_username(self, username: str) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.task_users.find({"username": username})
        return await cursor.to_list(length=1000)

    async def get_tasks_by_ids(self, task_ids: List[str]) -> List[Dict[str, Any]]:
        db = self.db
        cursor = db.tasks.find({"id": {"$in": task_ids}})
        return await cursor.to_list(length=1000)

    async def get_task_details_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        db = self.db
        task = await db.tasks.find_one({"id": task_id})
        if not task:
            return None

        # Resolve resources
        rt_cursor = db.resource_tasks.find({"task_id": task_id})
        rt_list = await rt_cursor.to_list(length=100)
        res_ids = [rt["resource_id"] for rt in rt_list]

        related_resources = []
        if res_ids:
            res_cursor = db.resources.find({"id": {"$in": res_ids}})
            res_list = await res_cursor.to_list(length=100)
            for r in res_list:
                related_resources.append({
                    "id": r["id"],
                    "label": r["label"],
                    "type": r.get("type", "Link"),
                    "url": r["url"]
                })

        # Resolve task chat
        task_chat = None
        tc_doc = await db.task_chats.find_one({"task_id": task_id})
        if tc_doc:
            tc_chat = await db.chats.find_one({"id": tc_doc["chat_id"]})
            if tc_chat:
                tc_id = tc_chat["id"]
                # Fetch messages for task chat
                tcm_cursor = db.chat_messages.find({"chat_id": tc_id})
                tcm_list = await tcm_cursor.to_list(length=1000)
                tc_msg_ids = [tcm["message_id"] for tcm in tcm_list]

                tc_messages = []
                if tc_msg_ids:
                    tc_msg_cursor = db.messages.find({"id": {"$in": tc_msg_ids}})
                    tc_msg_list = await tc_msg_cursor.to_list(length=1000)
                    tc_msg_list.sort(key=lambda m: m.get("timestamp", ""))
                    for m in tc_msg_list:
                        role = "user" if m.get("username") == "admin" or m.get("sender") in ["user", "admin"] else "assistant"
                        tc_messages.append({
                            "id": m["id"],
                            "role": role,
                            "timestamp": m.get("timestamp") or tc_chat.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                            "content": m["content"]
                        })

                task_chat = {
                    "chatId": tc_id,
                    "lastInteractionTime": tc_chat.get("lastInteractionTime") or "2026-07-23T12:00:00Z",
                    "messages": tc_messages
                }

        # Resolve assignedBy username
        assigned_by = "Orbis AI"
        tu_doc = await db.task_users.find_one({"task_id": task_id})
        if tu_doc and tu_doc.get("assigned_by"):
            assigned_by = tu_doc["assigned_by"]

        return {
            "id": task["id"],
            "title": task["title"],
            "shortDescription": task.get("shortDescription", ""),
            "description": task.get("description") or task.get("shortDescription") or "",
            "status": task["status"],
            "priority": task.get("priority", "Medium"),
            "category": task.get("category", "General"),
            "progress": task.get("progress", 0),
            "deadline": task.get("deadline"),
            "assignedOn": task.get("assignedOn") or "2026-07-23T12:00:00Z",
            "assignedTime": task.get("assignedOn") or "2026-07-23T12:00:00Z",
            "assignedBy": assigned_by,
            "resources": related_resources,
            "taskChat": task_chat
        }

    async def get_prefix_by_type(self, entity_type: str) -> str:
        db = self.db
        try:
            doc = await db.prefix_mapping.find_one({"type": entity_type.lower()})
            if doc and "prefix" in doc:
                return doc["prefix"]
        except Exception:
            pass

        # Static fallback
        fallbacks = {
            "journey": "j",
            "task": "t",
            "user": "u",
            "resource": "r",
            "chat": "c",
            "message": "m"
        }
        prefix = fallbacks.get(entity_type.lower())
        if not prefix:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return prefix

    async def delete_chat(self, username: str, chat_id: str) -> bool:
        db = self.db

        # 1. Check if username has access to chat in chat_users document
        user_access = await db.chat_users.find_one({"username": username, "chat_id": chat_id})
        if not user_access:
            raise ValueError(f"User '{username}' does not have access to chat '{chat_id}' or chat does not exist.")

        # 2. Delete that record from chat_users
        await db.chat_users.delete_many({"username": username, "chat_id": chat_id})

        # 3. Get all message_id from chat_messages with given chat_id
        cm_cursor = db.chat_messages.find({"chat_id": chat_id})
        cm_list = await cm_cursor.to_list(length=10000)
        message_ids = [cm["message_id"] for cm in cm_list if "message_id" in cm]

        # 4. Delete all records from messages where id in fetched message_ids
        if message_ids:
            await db.messages.delete_many({"id": {"$in": message_ids}})

        # 5. Delete all records from chat_messages with given chat_id
        await db.chat_messages.delete_many({"chat_id": chat_id})

        # Delete any chat_journeys record for chat_id
        await db.chat_journeys.delete_many({"chat_id": chat_id})

        # 6. Delete record from chats document with given chat_id
        await db.chats.delete_one({"id": chat_id})

        return True

    async def verify_user_journey_access(self, username: str, journey_id: str) -> bool:
        db = self.db
        journey_ids = [journey_id]
        if journey_id == "emp_001_space":
            journey_ids.append("emp_001_spaec")
        elif journey_id == "emp_001_spaec":
            journey_ids.append("emp_001_space")
            
        doc = await db.user_journeys.find_one({"username": username, "journey_id": {"$in": journey_ids}})
        return doc is not None

