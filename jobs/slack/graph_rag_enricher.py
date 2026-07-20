"""
GraphRAG Enricher module for Room-based Slack Graph Database.
Groups thread messages per :Room into :Chunk / :ThreadSummary nodes.
"""

import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from neo4j import GraphDatabase, Driver
from tqdm import tqdm

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

CREATE_VECTOR_INDEX = """
CREATE VECTOR INDEX `message_embeddings` IF NOT EXISTS
FOR (m:Chunk) ON (m.embedding)
OPTIONS {indexConfig: {
 `vector.similarity_function`: 'cosine',
 `vector.dimensions`: 1536
}}
"""

AGGREGATE_THREADS_TO_CHUNKS = """
// Find root thread messages in any :Room and consolidate into a Chunk node
MATCH (parent:Message)-[:POSTED_IN]->(r:Room)
WHERE parent.reply_count > 0 AND parent.thread_ts IS NOT NULL
OPTIONAL MATCH (reply:Message)-[:REPLIED_TO]->(parent)
OPTIONAL MATCH (u:User)-[:POSTED]->(reply)

WITH r, parent, 
     collect({author: coalesce(u.name, 'Unknown'), text: reply.text, ts: reply.ts}) AS replies

WITH r, parent, replies,
     parent.text + "\n" + reduce(acc = "", item IN replies | acc + item.author + ": " + item.text + "\n") AS full_conversation

MERGE (chunk:Chunk {id: "chunk_" + parent.id})
SET chunk.text = full_conversation,
    chunk.room_id = r.id,
    chunk.created_at = parent.ts

MERGE (chunk)-[:BELONGS_TO]->(r)
MERGE (parent)-[:HAS_CHUNK]->(chunk)
"""

UPSERT_EMBEDDING_AND_ENTITIES = """
UNWIND $batch AS item
MATCH (chk:Chunk {id: item.chunk_id})
SET chk.embedding = item.embedding

WITH chk, item
UNWIND item.entities AS ent
MERGE (e:Entity {name: toLower(ent.name)})
ON CREATE SET e.type = ent.type, e.description = ent.description
MERGE (chk)-[rel:EXTRACTS_ENTITY]->(e)
SET rel.weight = ent.relevance
"""

class GraphRAGEnricher:
    def __init__(self):
        self.driver: Driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    def setup_vector_index(self):
        print("Setting up Neo4j Vector Index...")
        with self.driver.session() as session:
            session.run(CREATE_VECTOR_INDEX)
        print("Vector Index 'message_embeddings' created successfully.")

    def build_chunks(self):
        print("Aggregating thread conversations per :Room into :Chunk nodes...")
        with self.driver.session() as session:
            session.run(AGGREGATE_THREADS_TO_CHUNKS)
        print("Thread Chunks created successfully.")

    def process_mock_embeddings_and_entities(self):
        print("Processing Embeddings and Entity Extraction...")
        with self.driver.session() as session:
            result = session.run("MATCH (chk:Chunk) RETURN chk.id AS id, chk.text AS text")
            chunks = [record.data() for record in result]

        batch_data = []
        for chk in tqdm(chunks, desc="Generating GraphRAG Features"):
            mock_embedding = [0.01] * 1536
            mock_entities = [
                {"name": "Slack API", "type": "Technology", "relevance": 0.95, "description": "Communication platform API"},
                {"name": "Neo4j", "type": "Database", "relevance": 0.90, "description": "Graph Database"}
            ]

            batch_data.append({
                "chunk_id": chk["id"],
                "embedding": mock_embedding,
                "entities": mock_entities
            })

        with self.driver.session() as session:
            session.run(UPSERT_EMBEDDING_AND_ENTITIES, {"batch": batch_data})
        print(f"Enriched {len(batch_data)} chunks with Vector Embeddings & Entity Nodes.")

    def close(self):
        self.driver.close()

if __name__ == "__main__":
    enricher = GraphRAGEnricher()
    try:
        enricher.setup_vector_index()
        enricher.build_chunks()
        enricher.process_mock_embeddings_and_entities()
    finally:
        enricher.close()
