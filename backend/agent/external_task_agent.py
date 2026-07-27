"""
External Task Agent - LangChain / Graph & Vector hybrid retriever for assigned tasks across Jira and ServiceNow.
Path: /Users/prakhar/Desktop/project_orbis/backend/agent/external_task_agent.py
"""

import os
import logging
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase, Driver
from qdrant_client import QdrantClient
from utils.logger import get_logger

from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
for env_path in [Path(__file__).resolve().parents[2] / ".env", Path(__file__).resolve().parents[1] / ".env"]:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=True)

load_dotenv(override=True)

logger = get_logger("ExternalTaskAgent")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER") or os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

PROJECT_JOURNEY_MAP = {
    "Project Helios": {"id": "j_1", "name": "Project Helios"},
    "Project Orbis": {"id": "j_2", "name": "Project Orbis"},
}


class ExternalTaskAgent:
    """Agent class accessing Neo4j Knowledge Graph and Qdrant Vector Store to retrieve user tasks."""

    def __init__(self):
        self.neo4j_uri = NEO4J_URI
        self.neo4j_user = NEO4J_USER
        self.neo4j_password = NEO4J_PASSWORD
        self.qdrant_url = QDRANT_URL
        self.qdrant_api_key = QDRANT_API_KEY

    def _get_neo4j_driver(self) -> Optional[Driver]:
        try:
            return GraphDatabase.driver(self.neo4j_uri, auth=(self.neo4j_user, self.neo4j_password))
        except Exception as e:
            logger.warning(f"Failed to connect to Neo4j: {e}")
            return None

    def _get_qdrant_client(self) -> Optional[QdrantClient]:
        try:
            return QdrantClient(url=self.qdrant_url, api_key=self.qdrant_api_key)
        except Exception as e:
            logger.warning(f"Failed to connect to Qdrant: {e}")
            return None

    def get_tasks_for_user(self, full_name: str, username: str) -> List[Dict[str, Any]]:
        """
        Retrieves all Jira issues and ServiceNow incidents assigned to a user matching full_name or username.
        Formated to standard task schema.
        """
        tasks_map: Dict[str, Dict[str, Any]] = {}
        search_names = {full_name.lower(), username.lower()}

        # 1. Fetch from Qdrant Vector Store (Point Payloads)
        q_client = self._get_qdrant_client()
        if q_client:
            try:
                collections = [c.name for c in q_client.get_collections().collections]
                if "orbis_documents" in collections:
                    points = q_client.scroll(collection_name="orbis_documents", limit=100)[0]
                    for p in points:
                        payload = p.payload or {}
                        source = payload.get("source")
                        if source in ["Jira", "ServiceNow"]:
                            meta = payload.get("metadata", {})
                            assignee = str(meta.get("assignee") or meta.get("owner") or "").lower()
                            reporter = str(meta.get("reporter") or "").lower()
                            text = str(payload.get("text", "")).lower()

                            # Match if user is assignee/owner or mentioned in task
                            is_assigned = any(name in assignee for name in search_names)
                            is_related = is_assigned or any(name in text for name in search_names)

                            if is_related:
                                task_id = payload.get("id") or meta.get("key") or meta.get("incidentNumber")
                                title = payload.get("title") or "Enterprise Task"
                                project = meta.get("project") or "Project Helios"
                                status = meta.get("status") or "Open"
                                assigned_on = meta.get("createdAt") or meta.get("updatedAt") or "2026-07-23T12:00:00Z"

                                j_info = PROJECT_JOURNEY_MAP.get(project, {
                                    "id": project.lower().replace(" ", "_"),
                                    "name": project
                                })

                                tasks_map[task_id] = {
                                    "id": task_id,
                                    "title": f"[{source}] {title}",
                                    "name": f"[{source}] {title}",
                                    "status": status,
                                    "assignedTime": assigned_on,
                                    "assignedOn": assigned_on,
                                    "journeyId": j_info["id"],
                                    "journeyName": j_info["name"]
                                }
            except Exception as e:
                logger.error(f"Qdrant task retrieval failed: {e}")

        # 2. Fetch from Neo4j Knowledge Graph
        driver = self._get_neo4j_driver()
        if driver:
            try:
                query = """
                MATCH (d:Document)
                WHERE d.source IN ['Jira', 'ServiceNow']
                OPTIONAL MATCH (d)-[:MENTIONS]->(e:Employee)
                RETURN d.id AS id, d.title AS title, d.source AS source, d.sourceId AS sourceId, d.type AS type, e.name AS employee_name
                """
                with driver.session() as session:
                    records = session.run(query)
                    for r in records:
                        t_id = r["id"]
                        if t_id and t_id not in tasks_map:
                            emp_name = str(r["employee_name"] or "").lower()
                            if any(name in emp_name for name in search_names) or not search_names:
                                title = r["title"] or t_id
                                source = r["source"] or "External"
                                j_info = PROJECT_JOURNEY_MAP["Project Helios"]

                                tasks_map[t_id] = {
                                    "id": t_id,
                                    "title": f"[{source}] {title}",
                                    "name": f"[{source}] {title}",
                                    "status": "In Progress",
                                    "assignedTime": "2026-07-23T12:00:00Z",
                                    "assignedOn": "2026-07-23T12:00:00Z",
                                    "journeyId": j_info["id"],
                                    "journeyName": j_info["name"]
                                }
                driver.close()
            except Exception as e:
                logger.error(f"Neo4j task retrieval failed: {e}")

        return list(tasks_map.values())
