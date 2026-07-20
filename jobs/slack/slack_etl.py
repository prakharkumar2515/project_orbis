import os
import re
import time
import logging
from typing import List, Dict, Any
from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from neo4j import GraphDatabase, Driver
from tqdm import tqdm

import neo4j_queries as queries

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("SlackETL")

# Load environment variables
load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

BATCH_SIZE = 500

class SlackGraphETL:
    def __init__(self, slack_token: str, neo4j_uri: str, neo4j_user: str, neo4j_pass: str):
        self.slack_client = WebClient(token=slack_token)
        self.neo4j_driver: Driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_pass))
        self.team_id = None

    def close(self):
        self.neo4j_driver.close()

    def _call_slack_with_retry(self, api_func, **kwargs):
        """Helper to invoke Slack API with automatic rate limit backoff handling."""
        while True:
            try:
                return api_func(**kwargs)
            except SlackApiError as e:
                if e.response.status_code == 429:
                    retry_after = int(e.response.headers.get("Retry-After", 5))
                    logger.warning(f"Rate limited by Slack API. Retrying after {retry_after} seconds...")
                    time.sleep(retry_after)
                else:
                    logger.error(f"Slack API error: {e.response['error']}")
                    raise e

    def _run_cypher_batch(self, query: str, param_name: str, items: List[Dict[str, Any]]):
        """Helper to run Cypher queries in batches of BATCH_SIZE."""
        if not items:
            return
        
        for i in range(0, len(items), BATCH_SIZE):
            chunk = items[i : i + BATCH_SIZE]
            with self.neo4j_driver.session() as session:
                session.run(query, {param_name: chunk})

    # ==========================================
    # STEP 1: WORKSPACE & TEAM INFO
    # ==========================================
    def sync_workspace(self):
        logger.info("Syncing Workspace metadata...")
        resp = self._call_slack_with_retry(self.slack_client.team_info)
        team = resp["team"]
        self.team_id = team["id"]
        
        ws_data = [{
            "id": team["id"],
            "name": team.get("name"),
            "domain": team.get("domain"),
            "email_domain": team.get("email_domain", "")
        }]
        
        self._run_cypher_batch(queries.UPSERT_WORKSPACE, "workspaces", ws_data)
        logger.info(f"Workspace '{team.get('name')}' synced (ID: {self.team_id}).")

    # ==========================================
    # STEP 2: USERS & USERGROUPS
    # ==========================================
    def sync_users_and_groups(self):
        logger.info("Syncing Users and UserGroups...")
        
        users = []
        cursor = None
        while True:
            resp = self._call_slack_with_retry(
                self.slack_client.users_list, cursor=cursor, limit=200
            )
            for member in resp["members"]:
                profile = member.get("profile", {})
                users.append({
                    "id": member["id"],
                    "name": member.get("name"),
                    "real_name": profile.get("real_name", member.get("real_name")),
                    "email": profile.get("email", ""),
                    "title": profile.get("title", ""),
                    "is_bot": member.get("is_bot", False),
                    "is_admin": member.get("is_admin", False),
                    "tz": member.get("tz", ""),
                    "team_id": self.team_id
                })
            
            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break

        self._run_cypher_batch(queries.UPSERT_USERS, "users", users)
        logger.info(f"Synced {len(users)} users.")

        try:
            resp = self._call_slack_with_retry(self.slack_client.usergroups_list)
            groups = []
            for ug in resp.get("usergroups", []):
                groups.append({
                    "id": ug["id"],
                    "name": ug.get("name"),
                    "handle": ug.get("handle"),
                    "description": ug.get("description", ""),
                    "team_id": self.team_id
                })
            self._run_cypher_batch(queries.UPSERT_USERGROUPS, "usergroups", groups)
            logger.info(f"Synced {len(groups)} usergroups.")
        except SlackApiError as e:
            logger.warning(f"Could not fetch usergroups (check token scopes): {e}")

    # ==========================================
    # STEP 3: ROOMS & MEMBERSHIPS (Channels, DMs, MPIMs)
    # ==========================================
    def sync_rooms(self) -> List[Dict[str, Any]]:
        logger.info("Syncing Rooms (Public Channels, Private Channels, Direct Messages, MPIMs)...")
        rooms = []
        memberships = []
        cursor = None

        # Types of Slack Rooms
        room_types = "public_channel,private_channel,mpim,im"

        while True:
            resp = self._call_slack_with_retry(
                self.slack_client.conversations_list,
                types=room_types,
                cursor=cursor,
                limit=200
            )
            for rm in resp["channels"]:
                rm_id = rm["id"]
                
                # Determine room classification
                if rm.get("is_im"):
                    room_kind = "DirectMessage"
                    room_name = f"DM_{rm.get('user', rm_id)}"
                elif rm.get("is_mpim"):
                    room_kind = "GroupDirectMessage"
                    room_name = rm.get("name", f"GroupDM_{rm_id}")
                elif rm.get("is_private"):
                    room_kind = "PrivateChannel"
                    room_name = rm.get("name", rm_id)
                else:
                    room_kind = "PublicChannel"
                    room_name = rm.get("name", rm_id)

                rooms.append({
                    "id": rm_id,
                    "name": room_name,
                    "room_type": room_kind,
                    "is_private": rm.get("is_private", False),
                    "is_archived": rm.get("is_archived", False),
                    "topic": rm.get("topic", {}).get("value", ""),
                    "purpose": rm.get("purpose", {}).get("value", ""),
                    "created": rm.get("created", 0),
                    "num_members": rm.get("num_members", 0),
                    "team_id": self.team_id
                })

                # Fetch Room Members if active
                if not rm.get("is_archived"):
                    mem_cursor = None
                    while True:
                        try:
                            m_resp = self._call_slack_with_retry(
                                self.slack_client.conversations_members,
                                channel=rm_id,
                                cursor=mem_cursor,
                                limit=500
                            )
                            for uid in m_resp.get("members", []):
                                memberships.append({"room_id": rm_id, "user_id": uid})
                            
                            mem_cursor = m_resp.get("response_metadata", {}).get("next_cursor")
                            if not mem_cursor:
                                break
                        except SlackApiError:
                            break

            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break

        # Upsert Rooms into Graph DB as :Room nodes
        self._run_cypher_batch(queries.UPSERT_ROOMS_SIMPLE, "rooms", rooms)
        self._run_cypher_batch(queries.UPSERT_ROOM_MEMBERSHIPS, "memberships", memberships)
        logger.info(f"Synced {len(rooms)} :Room nodes and {len(memberships)} room memberships.")
        return rooms

    # ==========================================
    # STEP 4: MESSAGES & THREADS PER ROOM
    # ==========================================
    def sync_room_history(self, room_id: str, room_name: str):
        logger.info(f"Syncing history for Room #{room_name} ({room_id})...")
        cursor = None
        messages = []
        threads_to_fetch = []
        reactions = []
        mentions = []

        mention_pattern = re.compile(r"<@(U[A-Z0-9]+)>")

        while True:
            try:
                resp = self._call_slack_with_retry(
                    self.slack_client.conversations_history,
                    channel=room_id,
                    cursor=cursor,
                    limit=200
                )
            except SlackApiError as e:
                if e.response["error"] == "not_in_channel":
                    logger.warning(f"Bot is not in Room #{room_name}. Skipping...")
                    return
                raise e

            raw_messages = resp.get("messages", [])
            for m in raw_messages:
                msg_id = f"{room_id}_{m['ts']}"
                user_id = m.get("user") or m.get("bot_id")
                
                msg_obj = {
                    "id": msg_id,
                    "ts": float(m["ts"]),
                    "text": m.get("text", ""),
                    "room_id": room_id,
                    "user_id": user_id,
                    "thread_ts": float(m.get("thread_ts")) if m.get("thread_ts") else None,
                    "reply_count": m.get("reply_count", 0),
                    "type": m.get("type", "message")
                }
                messages.append(msg_obj)

                if m.get("reply_count", 0) > 0 and m.get("thread_ts") == m.get("ts"):
                    threads_to_fetch.append(m["ts"])

                for rx in m.get("reactions", []):
                    emoji = rx.get("name")
                    for u in rx.get("users", []):
                        reactions.append({"message_id": msg_id, "user_id": u, "emoji": emoji})

                found_mentions = mention_pattern.findall(m.get("text", ""))
                for mentioned_uid in found_mentions:
                    mentions.append({"message_id": msg_id, "mentioned_user_id": mentioned_uid})

            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break

        self._run_cypher_batch(queries.UPSERT_MESSAGES, "messages", messages)
        self._run_cypher_batch(queries.UPSERT_REACTIONS, "reactions", reactions)
        self._run_cypher_batch(queries.UPSERT_MENTIONS, "mentions", mentions)

        if threads_to_fetch:
            self._sync_threads(room_id, threads_to_fetch)

    def _sync_threads(self, room_id: str, thread_timestamps: List[str]):
        thread_messages = []
        thread_relationships = []
        reactions = []
        mentions = []
        mention_pattern = re.compile(r"<@(U[A-Z0-9]+)>")

        for thread_ts in thread_timestamps:
            cursor = None
            parent_id = f"{room_id}_{thread_ts}"

            while True:
                resp = self._call_slack_with_retry(
                    self.slack_client.conversations_replies,
                    channel=room_id,
                    ts=thread_ts,
                    cursor=cursor,
                    limit=200
                )

                for reply in resp.get("messages", []):
                    if reply["ts"] == thread_ts:
                        continue

                    reply_id = f"{room_id}_{reply['ts']}"
                    user_id = reply.get("user") or reply.get("bot_id")

                    thread_messages.append({
                        "id": reply_id,
                        "ts": float(reply["ts"]),
                        "text": reply.get("text", ""),
                        "room_id": room_id,
                        "user_id": user_id,
                        "thread_ts": float(thread_ts),
                        "reply_count": 0,
                        "type": reply.get("type", "message")
                    })

                    thread_relationships.append({
                        "reply_id": reply_id,
                        "parent_id": parent_id
                    })

                    for rx in reply.get("reactions", []):
                        emoji = rx.get("name")
                        for u in rx.get("users", []):
                            reactions.append({"message_id": reply_id, "user_id": u, "emoji": emoji})

                    found_mentions = mention_pattern.findall(reply.get("text", ""))
                    for mentioned_uid in found_mentions:
                        mentions.append({"message_id": reply_id, "mentioned_user_id": mentioned_uid})

                cursor = resp.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break

        self._run_cypher_batch(queries.UPSERT_MESSAGES, "messages", thread_messages)
        self._run_cypher_batch(queries.UPSERT_THREAD_RELATIONSHIPS, "threads", thread_relationships)
        self._run_cypher_batch(queries.UPSERT_REACTIONS, "reactions", reactions)
        self._run_cypher_batch(queries.UPSERT_MENTIONS, "mentions", mentions)

    def run_full_etl(self):
        logger.info("==========================================")
        logger.info("STARTING SLACK ROOM-BASED GRAPH ETL")
        logger.info("==========================================")
        start_time = time.time()

        try:
            self.sync_workspace()
            self.sync_users_and_groups()
            rooms = self.sync_rooms()

            for rm in tqdm(rooms, desc="Syncing Room Histories"):
                self.sync_room_history(rm["id"], rm["name"])

            elapsed = round(time.time() - start_time, 2)
            logger.info("==========================================")
            logger.info(f"ETL COMPLETE in {elapsed} seconds!")
            logger.info("==========================================")
        finally:
            self.close()

if __name__ == "__main__":
    if not SLACK_BOT_TOKEN:
        logger.error("SLACK_BOT_TOKEN environment variable not set! Please check .env file.")
        exit(1)

    etl = SlackGraphETL(
        slack_token=SLACK_BOT_TOKEN,
        neo4j_uri=NEO4J_URI,
        neo4j_user=NEO4J_USER,
        neo4j_pass=NEO4J_PASSWORD
    )
    etl.run_full_etl()
