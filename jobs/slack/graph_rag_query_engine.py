"""
GraphRAG Query Engine for Parent-Child Slack Knowledge Graph
------------------------------------------------------------
Performs Hybrid Retrieval:
1. Vector / Text Match on Child :TopicNode summaries.
2. Traverses Graph to pull Parent :Room, :User participants, and decisions.
3. Synthesizes answer using LLM.
"""

import os
import json
from dotenv import load_dotenv
from neo4j import GraphDatabase, Driver
try:
    import openai
except ImportError:
    openai = None

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

GRAPH_RAG_SEARCH_QUERY = """
// Match TopicNodes by text similarity or keyword
MATCH (top:TopicNode)-[:DISCUSSED_IN]->(r:Room)
WHERE toLower(top.title) CONTAINS toLower($query) 
   OR toLower(top.summary) CONTAINS toLower($query)
   OR any(kw IN top.keywords WHERE toLower(kw) CONTAINS toLower($query))

OPTIONAL MATCH (u:User)-[:PARTICIPATED_IN]->(top)

RETURN 
  top.title AS topic_title,
  top.summary AS topic_summary,
  top.decisions AS decisions,
  r.name AS room_name,
  r.room_type AS room_type,
  collect(DISTINCT coalesce(u.real_name, u.name)) AS participants
LIMIT 5
"""

class GraphRAGQueryEngine:
    def __init__(self):
        self.driver: Driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.openai_client = openai.OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY and openai else None

    def close(self):
        self.driver.close()

    def query(self, question: str) -> str:
        print(f"\n🔍 Processing GraphRAG Query: '{question}'")
        
        # 1. Retrieve Subgraph Context from Neo4j
        with self.driver.session() as session:
            result = session.run(GRAPH_RAG_SEARCH_QUERY, {"query": question})
            records = [record.data() for record in result]

        if not records:
            return "No matching topic discussions found in the Slack Graph."

        # Format retrieved subgraph context
        context_str = ""
        for i, rec in enumerate(records, 1):
            context_str += f"""
--- Subgraph Context {i} ---
Room: #{rec['room_name']} ({rec['room_type']})
Topic: {rec['topic_title']}
Participants: {', '.join(rec['participants'])}
Summary: {rec['topic_summary']}
Decisions: {', '.join(rec['decisions'])}
"""

        print("\n📊 Retrieved Subgraph Context:")
        print(context_str)

        # 2. LLM Synthesis
        if self.openai_client:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant. Answer the user's question using only the provided GraphRAG context."},
                    {"role": "user", "content": f"Context:\n{context_str}\n\nQuestion: {question}"}
                ]
            )
            answer = response.choices[0].message.content
        else:
            answer = f"GraphRAG Context Retrieved:\n{context_str}"

        return answer

if __name__ == "__main__":
    engine = GraphRAGQueryEngine()
    try:
        user_question = "Redis"
        answer = engine.query(user_question)
        print("\n🤖 Final GraphRAG Answer:")
        print(answer)
    finally:
        engine.close()
