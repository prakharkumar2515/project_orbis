"""
Orbis Chat Agent - LangChain Chat Agent using OpenAI gpt-4o-mini and text-embedding-3-small
Path: /Users/prakhar/Desktop/project_orbis/backend/agent/chat_agent.py
"""

import os
import json
import asyncio
import logging
from typing import List, Dict, Any, AsyncGenerator, Optional
from dotenv import load_dotenv

from neo4j import GraphDatabase
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from pathlib import Path

# Load environment variables from .env file
for env_path in [Path(__file__).resolve().parents[2] / ".env", Path(__file__).resolve().parents[1] / ".env"]:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=True)

load_dotenv(override=True)

logger = logging.getLogger("OrbisChatAgent")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER") or os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class EmbeddingModel:
    """Generates embeddings using OpenAI text-embedding-3-small model."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.vector_dim = 1536
        if self.api_key and self.api_key != "your_openai_api_key_here":
            try:
                self.embeddings = OpenAIEmbeddings(
                    model="text-embedding-3-small",
                    openai_api_key=self.api_key
                )
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAIEmbeddings: {e}")
                self.embeddings = None
        else:
            self.embeddings = None

    def embed(self, text: str) -> List[float]:
        """Generate text embedding vector."""
        if self.embeddings:
            try:
                return self.embeddings.embed_query(text)
            except Exception as e:
                logger.warning(f"OpenAI Embedding API call failed ({e}). Generating fallback vector.")




def fetch_qdrant_context(query: str, project: str) -> List[Dict[str, Any]]:
    """Dynamically scrolls and ranks Qdrant vector points based on query keywords."""
    q_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    embedding_model = EmbeddingModel()
    query_embedding = embedding_model.embed(query)

    results = q_client.query_points(
        collection_name="orbis_documents",
        query=query_embedding,
        limit=5,
        query_filter=Filter(
            must=[
                FieldCondition(
                    key="metadata.project",
                    match=MatchValue(value=project),
                )
            ]
        ),
        with_payload=True
    )

    for point in results.points:
        print(f"Score: {point.score:.4f}")
        print(point.payload)
        print("-" * 80)
    return [str(res.payload) for res in results.points]


@tool
def search_qdrant_knowledge_base(query: str, project: str) -> str:
    """Search vector database for enterprise documentation and ticket payloads."""
    results = fetch_qdrant_context(query, project)
    if not results:
        return "No vector document payload matches found."
    return "\n\n---\n\n".join(results)


class OrbisChatAgent:
    """LangChain Agent using OpenAI gpt-4o-mini for real-time dynamic retrieval & response generation."""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.tools = [search_qdrant_knowledge_base]

    async def stream_agent_response(
        self,
        chat_history: List[Dict[str, Any]],
        latest_query: str,
        project: str,
        task: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        
        system_message = f"Project is '{project}" 
        if task:
            system_message += f" have a look at task, user is asking qurey regardiing this task. Task : {task}" 

        messages = [SystemMessage(content=system_message)]
        for msg in chat_history:
            role = msg.get("role") or ("user" if msg.get("sender") in ["user", "admin"] else "assistant")
            content = msg.get("content", "")
            if content and content != latest_query:
                if role == "user":
                    messages.append(HumanMessage(content=content))
                else:
                    messages.append(AIMessage(content=content))

        messages.append(HumanMessage(content=latest_query))
        inputs = {"messages": messages}

        if self.api_key and self.api_key != "your_openai_api_key_here":
            try:
                model = ChatOpenAI(
                    model="gpt-4o-mini",
                    openai_api_key=self.api_key,
                    streaming=True
                )
                graph = create_agent(
                    model=model,
                    tools=self.tools,
                )
                async for chunk in graph.astream(inputs, stream_mode="messages"):
                    if not isinstance(chunk, tuple) or len(chunk) < 2:
                        continue
                    token, metadata = chunk[0], chunk[1]
                    if metadata.get("langgraph_node") == "model":
                        text_val = getattr(token, "content", "") or getattr(token, "text", "")
                        if text_val:
                            yield text_val
                return
            except Exception as err:
                logger.warning(f"OpenAI streaming error ({err}). Using fallback retriever.")

        # Real-time fallback vector search & synthesis
        qdrant_docs = fetch_qdrant_context(latest_query, project)
        if not qdrant_docs:
            text = f"No vector document payload matches found in project '{project}' for '{latest_query}'."
        else:
            text = f"### 📄 Matched Enterprise Documents in {project}\n\n" + "\n\n".join(qdrant_docs)

        for word in text.split(" "):
            yield word + " "
            await asyncio.sleep(0.04)