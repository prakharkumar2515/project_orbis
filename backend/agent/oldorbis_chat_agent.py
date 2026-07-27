"""
Orbis Chat Agent - Real-Time Dynamic Graph & Vector Retrieval Synthesizer
Path: /Users/prakhar/Desktop/project_orbis/backend/agent/orbis_chat_agent.py
"""

import os
import json
import asyncio
import logging
from typing import List, Dict, Any, AsyncGenerator, Optional
from dotenv import load_dotenv

from neo4j import GraphDatabase
from qdrant_client import QdrantClient
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

logger = logging.getLogger("OrbisChatAgent")

NEO4J_URI = os.getenv("NEO4J_URI", "neo4j+s://c9eee9dc.databases.neo4j.io")
NEO4J_USER = os.getenv("NEO4J_USER") or os.getenv("NEO4J_USERNAME", "c9eee9dc")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "VWncawJcs502BpqzkyQVqRlfiMKsYM8JV9M4BL9_BjE")

QDRANT_URL = os.getenv("QDRANT_URL", "https://0c899d36-e1db-4ef2-900f-26637a8c4ac7.us-east4-0.gcp.cloud.qdrant.io")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIiwic3ViamVjdCI6ImFwaS1rZXk6MzU2OWZiODMtNzRlZi00OTM2LWE0YWUtNTY5YTQwZTZkMzdlIn0.ShV_sAsdTsEacstc9o4zt8ZOfWjO8jv-koDpyB5I8-o")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "AQ.Ab8RN6L8AEgmSwz__heEBZNz4DLA5_BjGfa8WRwCRxy3U9bx4Q")


def fetch_qdrant_context(query: str) -> List[Dict[str, Any]]:
    """Dynamically scrolls and ranks Qdrant vector points based on query keywords."""
    try:
        q_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        collections = [c.name for c in q_client.get_collections().collections]
        if "orbis_documents" not in collections:
            return []

        points = q_client.scroll(collection_name="orbis_documents", limit=100)[0]
        query_terms = [t.lower() for t in query.split() if len(t) > 2]
        scored_results = []

        for p in points:
            payload = p.payload or {}
            title = payload.get("title", "")
            text = payload.get("text", "")
            source = payload.get("source", "")
            meta = payload.get("metadata", {})
            full_str = f"{title} {text} {source} {json.dumps(meta)}".lower()

            score = sum(1 for term in query_terms if term in full_str)
            if score > 0:
                scored_results.append((score, {
                    "id": payload.get("id"),
                    "source": source,
                    "title": title,
                    "text": text,
                    "metadata": meta
                }))

        # Sort by relevance score descending
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_results[:6]]
    except Exception as e:
        logger.error(f"Qdrant dynamic search error: {e}")
        return []


def fetch_neo4j_context(query: str) -> List[Dict[str, Any]]:
    """Dynamically queries Neo4j graph nodes and relationships matching query terms."""
    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        query_terms = [t.lower() for t in query.split() if len(t) > 2]
        if not query_terms:
            return []

        search_term = query_terms[0]
        cql = """
        MATCH (d:Document)
        WHERE toLower(d.title) CONTAINS $term
           OR toLower(d.source) CONTAINS $term
           OR toLower(d.type) CONTAINS $term
        OPTIONAL MATCH (d)-[:MENTIONS]->(e:Employee)
        RETURN d.id AS id, d.title AS title, d.source AS source, d.type AS type, e.name AS employee_name
        LIMIT 10
        """
        records_list = []
        with driver.session() as session:
            records = session.run(cql, term=search_term)
            for r in records:
                records_list.append({
                    "id": r["id"],
                    "title": r["title"],
                    "source": r["source"],
                    "type": r["type"],
                    "employee": r["employee_name"]
                })
        driver.close()
        return records_list
    except Exception as e:
        logger.error(f"Neo4j dynamic search error: {e}")
        return []


@tool
def search_qdrant_knowledge_base(query: str) -> str:
    """Search vector database for enterprise documentation and ticket payloads."""
    results = fetch_qdrant_context(query)
    if not results:
        return "No vector document payload matches found."
    
    formatted = []
    for doc in results:
        formatted.append(f"[{doc['source']}] {doc['title']}\nText: {doc['text'][:250]}\nMetadata: {json.dumps(doc['metadata'])}")
    return "\n\n---\n\n".join(formatted)


@tool
def search_neo4j_knowledge_graph(query: str) -> str:
    """Search knowledge graph for entity mentions and project relationships."""
    results = fetch_neo4j_context(query)
    if not results:
        return "No graph node matches found."
    
    formatted = []
    for r in results:
        t_str = f"Document: {r['title']} (Source: {r['source']})"
        if r['employee']:
            t_str += f" -> MENTIONS: {r['employee']}"
        formatted.append(t_str)
    return "\n".join(formatted)


class OrbisChatAgent:
    """LangChain Agent for real-time dynamic knowledge graph and vector retrieval."""

    def __init__(self):
        self.api_key = GEMINI_API_KEY
        self.tools = [search_qdrant_knowledge_base, search_neo4j_knowledge_graph]

    def _synthesize_answer_dynamically(
        self,
        query: str,
        qdrant_docs: List[Dict[str, Any]],
        neo4j_nodes: List[Dict[str, Any]]
    ) -> str:
        """Dynamically builds a clean, structured answer from matched Qdrant payloads & Neo4j graph nodes."""
        if not qdrant_docs and not neo4j_nodes:
            return (
                f"I searched the enterprise knowledge graph and vector index for **'{query}'**, "
                f"but no direct document or ticket matches were found.\n\n"
                f"Try asking about specific projects (e.g. *Project Helios*, *Project Orbis*), team members, or system incidents."
            )

        sections = []

        # 1. Summarize matched enterprise documents & tickets
        if qdrant_docs:
            sections.append("### 📄 Matched Enterprise Documents & Tickets")
            for doc in qdrant_docs[:4]:
                meta = doc.get("metadata", {})
                source = doc.get("source", "Doc")
                title = doc.get("title", "")
                text = doc.get("text", "")
                
                # Extract key fields dynamically
                owner_info = []
                if "owner" in meta:
                    owner_info.append(f"**Owner**: {meta['owner']}")
                if "assignee" in meta:
                    owner_info.append(f"**Assignee**: {meta['assignee']}")
                if "reporter" in meta:
                    owner_info.append(f"**Reporter**: {meta['reporter']}")
                if "status" in meta:
                    owner_info.append(f"**Status**: {meta['status']}")
                if "project" in meta and meta["project"]:
                    owner_info.append(f"**Project**: {meta['project']}")

                owner_str = f" ({', '.join(owner_info)})" if owner_info else ""
                snippet = text[:200] + "..." if len(text) > 200 else text

                sections.append(f"• **[{source}] {title}**{owner_str}\n  {snippet}")

        # 2. Graph relationship links
        if neo4j_nodes:
            linked_people = list(set([r["employee"] for r in neo4j_nodes if r.get("employee")]))
            if linked_people:
                sections.append(f"### 🔗 Connected Team Members\n• " + ", ".join(linked_people))

        sections.append("How else can I assist you with this task?")
        return "\n\n".join(sections)

    async def stream_agent_response(
        self,
        chat_history: List[Dict[str, Any]],
        latest_query: str,
        task_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        Streams dynamic real-time assistant response tokens asynchronously.
        """
        # 1. Dynamically retrieve matched Qdrant vector documents and Neo4j graph nodes
        qdrant_docs = fetch_qdrant_context(latest_query)
        neo4j_nodes = fetch_neo4j_context(latest_query)

        qdrant_formatted = search_qdrant_knowledge_base.invoke({"query": latest_query})
        neo4j_formatted = search_neo4j_knowledge_graph.invoke({"query": latest_query})

        system_instruction = (
            "You are Orbis AI, the intelligent connected workforce assistant for Enterprise Orbis.\n"
            "Answer the user query accurately and directly using the retrieved Qdrant & Neo4j context below.\n\n"
            f"--- VECTOR CONTEXT ---\n{qdrant_formatted}\n\n"
            f"--- GRAPH CONTEXT ---\n{neo4j_formatted}\n"
        )
        if task_id:
            system_instruction += f"\nNote: User is currently working on Task ID: {task_id}."

        # 2. Format complete conversation history into LangChain messages
        messages = [SystemMessage(content=system_instruction)]
        for msg in chat_history:
            role = msg.get("role") or ("user" if msg.get("sender") in ["user", "admin"] else "assistant")
            content = msg.get("content", "")
            if content and content != latest_query:
                if role == "user":
                    messages.append(HumanMessage(content=content))
                else:
                    messages.append(AIMessage(content=content))

        messages.append(HumanMessage(content=latest_query))

        # 3. Stream output tokens using ChatGoogleGenerativeAI if API key exists
        if self.api_key:
            try:
                llm = ChatGoogleGenerativeAI(
                    model="gemini-1.5-flash",
                    google_api_key=self.api_key,
                    streaming=True
                )
                async for chunk in llm.astream(messages):
                    token = chunk.content
                    if token:
                        yield token
                return
            except Exception as err:
                logger.warning(f"LangChain Gemini streaming error ({err}). Using dynamic synthesis.")

        # Real-time dynamic response synthesis directly from retrieved payloads
        response_text = self._synthesize_answer_dynamically(latest_query, qdrant_docs, neo4j_nodes)

        for word in response_text.split(" "):
            yield word + " "
            await asyncio.sleep(0.04)
