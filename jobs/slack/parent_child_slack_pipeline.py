"""
Parent-Child Slack Graph Pipeline
----------------------------------
1. Pulls all Slack Conversation Rooms (Public, Private, DMs, MPIMs) -> Creates Parent :Room nodes.
2. For each room, fetches history -> LLM analyzes topics -> Creates Child :TopicNode nodes with metadata.
3. Links Child :TopicNodes to Parent :Room nodes via [:DISCUSSED_IN].
"""

import os
import json
import time
import logging
from typing import List, Dict, Any
from dotenv import load_dotenv
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from neo4j import GraphDatabase, Driver
from tqdm import tqdm

try:
    import openai
except ImportError:
    openai = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ParentChildPipeline")

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Cypher Queries for Parent-Child Relationship
UPSERT_PARENT_ROOM = """
MERGE (r:Room {id: $room_id})
SET r.name = $name,
    r.room_type = $room_type,
    r.is_private = $is_private,
    r.topic = $topic,
    r.purpose = $purpose,
    r.updated_at = timestamp()
"""

UPSERT_CHILD_TOPIC = """
UNWIND $topics AS t
MERGE (top:TopicNode {id: t.id})
SET top.title = t.title,
    top.summary = t.summary,
    top.decisions = t.decisions,
    top.keywords = t.keywords,
    top.participants = t.participants,
    top.start_ts = t.start_ts,
    top.end_ts = t.end_ts,
    top.updated_at = timestamp()

// Create Parent-Child Relationship
WITH top, t
MATCH (r:Room {id: t.room_id})
MERGE (top)-[:DISCUSSED_IN]->(r)

// Link User Participants to Child Topic
WITH top, t
UNWIND t.participants AS p_name
MATCH (u:User) WHERE toLower(u.name) = toLower(p_name) OR toLower(u.real_name) = toLower(p_name)
MERGE (u)-[:PARTICIPATED_IN]->(top)
"""

class ParentChildSlackPipeline:
    def __init__(self):
        self.slack = WebClient(token=SLACK_BOT_TOKEN)
        self.driver: Driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        if OPENAI_API_KEY and openai:
            self.openai_client = openai.OpenAI(api_key=OPENAI_API_KEY)
        else:
            self.openai_client = None
            logger.warning("OPENAI_API_KEY not set. Using Fallback Heuristic Topic Extractor.")

    def close(self):
        self.driver.close()

    def _call_slack_retry(self, api_func, **kwargs):
        while True:
            try:
                return api_func(**kwargs)
            except SlackApiError as e:
                if e.response.status_code == 429:
                    retry_after = int(e.response.headers.get("Retry-After", 5))
                    time.sleep(retry_after)
                else:
                    raise e

    # ========================================================
    # STEP 1: PULL ALL ROOMS -> CREATE PARENT :Room NODES
    # ========================================================
    def fetch_and_create_parent_rooms(() -> List[Dict[str, Any]]:
        logger.info("Step 1: Pulling all Slack Conversation Rooms...")
        rooms = []
        cursor = None
        room_types = "public_channel,private_channel,mpim,im"

        while True:
            resp = self._call_slack_retry(
                self.slack.conversations_list,
                types=room_types,
                cursor=cursor,
                limit=200
            )
            for ch in resp["channels"]:
                ch_id = ch["id"]
                if ch.get("is_im"):
                    r_type = "DirectMessage"
                    r_name = f"DM_{ch.get('user', ch_id)}"
                elif ch.get("is_mpim"):
                    r_type = "GroupDirectMessage"
                    r_name = ch.get("name", f"GroupDM_{ch_id}")
                elif ch.get("is_private"):
                    r_type = "PrivateChannel"
                    r_name = ch.get("name", ch_id)
                else:
                    r_type = "PublicChannel"
                    r_name = ch.get("name", ch_id)

                room_data = {
                    "room_id": ch_id,
                    "name": r_name,
                    "room_type": r_type,
                    "is_private": ch.get("is_private", False),
                    "topic": ch.get("topic", {}).get("value", ""),
                    "purpose": ch.get("purpose", {}).get("value", "")
                }
                rooms.append(room_data)

                # Upsert Parent Node in Neo4j
                with self.driver.session() as session:
                    session.run(UPSERT_PARENT_ROOM, room_data)

            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break

        logger.info(f"Created {len(rooms)} Parent :Room Nodes in Neo4j.")
        return rooms

    # ========================================================
    # STEP 2: FOR EACH ROOM -> LLM ANALYZES TOPICS -> CREATE CHILD NODES
    # ========================================================
    def fetch_room_messages(self, room_id: str) -> List[Dict[str, Any]]:
        messages = []
        try:
            resp = self._call_slack_retry(
                self.slack.conversations_history, channel=room_id, limit=100
            )
            for m in resp.get("messages", []):
                messages.append({
                    "user": m.get("user") or m.get("bot_id", "Unknown"),
                    "text": m.get("text", ""),
                    "ts": float(m["ts"])
                })
        except SlackApiError:
            pass
        return sorted(messages, key=lambda x: x["ts"])

    def analyze_topics_with_llm(self, room_name: str, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """LLM analyzes message history of a room and groups them into child topics."""
        if not messages:
            return []

        formatted_convo = "\n".join([f"User {m['user']}: {m['text']}" for m in messages[:50]])

        prompt = f"""
You are an expert Knowledge Graph Analyst. Analyze the following conversation transcript from Slack room '{room_name}'.
Identify discrete topics/discussions that took place.

Output a valid JSON array of objects, where each object has:
- "title": Short descriptive title of the topic (e.g. "Redis Memory Spike", "Auth Migration")
- "summary": Clear 2-3 sentence summary of what was discussed.
- "decisions": Array of strings of decisions or action items made.
- "keywords": Array of string tags/technologies.
- "participants": Array of user IDs/names who participated in this topic.

Transcript:
{formatted_convo}
"""

        if self.openai_client:
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You output JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"}
                )
                raw_json = response.choices[0].message.content
                parsed = json.loads(raw_json)
                return parsed.get("topics", parsed if isinstance(parsed, list) else [])
            except Exception as e:
                logger.error(f"LLM extraction error for room {room_name}: {e}")

        # Fallback Heuristic Topic Extraction if LLM is unavailable
        unique_users = list(set([m["user"] for m in messages if m["user"]]))
        return [{
            "title": f"General Discussion in #{room_name}",
            "summary": f"Active discussion in #{room_name} covering project updates and status.",
            "decisions": ["Follow up on next standup"],
            "keywords": [room_name, "Slack"],
            "participants": unique_users
        }]

    def process_room_child_topics(self, rooms: List[Dict[str, Any]]):
        logger.info("Step 2: Processing history per room & creating Child :TopicNodes...")
        
        all_child_topics = []
        for room in tqdm(rooms, desc="Analyzing Rooms"):
            room_id = room["room_id"]
            room_name = room["name"]

            messages = self.fetch_room_messages(room_id)
            if not messages:
                continue

            # LLM Analysis
            topics = self.analyze_topics_with_llm(room_name, messages)

            for idx, topic in enumerate(topics):
                topic_id = f"topic_{room_id}_{idx}_{int(time.time())}"
                all_child_topics.append({
                    "id": topic_id,
                    "room_id": room_id,
                    "title": topic.get("title", f"Discussion in #{room_name}"),
                    "summary": topic.get("summary", ""),
                    "decisions": topic.get("decisions", []),
                    "keywords": topic.get("keywords", []),
                    "participants": topic.get("participants", []),
                    "start_ts": messages[0]["ts"],
                    "end_ts": messages[-1]["ts"]
                })

        # Upsert Child Topics and connect to Parent Rooms
        if all_child_topics:
            with self.driver.session() as session:
                session.run(UPSERT_CHILD_TOPIC, {"topics": all_child_topics})
            logger.info(f"Successfully created {len(all_child_topics)} Child :TopicNode entities in Neo4j.")

    def run(self):
        logger.info("==================================================")
        logger.info("STARTING PARENT-CHILD SLACK GRAPH PIPELINE")
        logger.info("==================================================")
        try:
            rooms = self.fetch_and_create_parent_rooms()
            self.process_room_child_topics(rooms)
            logger.info("==================================================")
            logger.info("PIPELINE COMPLETED SUCCESSFULLY!")
            logger.info("==================================================")
        finally:
            self.close()

if __name__ == "__main__":
    pipeline = ParentChildSlackPipeline()
    pipeline.run()
