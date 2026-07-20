# Slack Parent-Child Graph & GraphRAG Pipeline

High-performance Python pipeline that pulls Slack workspaces, creates **Parent `:Room` nodes**, analyzes room history using an **LLM**, and attaches **Child `:TopicNode` entities** with rich metadata (summary, decisions, participants, keywords).

---

## 🏗️ Graph Topology (Parent -> Child)

```mermaid
graph TD
    Workspace[":Workspace"]
    Room[":Room (#dev-talk)"]

    Topic1[":TopicNode<br>Title: 'Redis Outage Investigation'<br>Summary + Participants + Decisions"]
    Topic2[":TopicNode<br>Title: 'Feature Launch Checklist'<br>Summary + Participants + Decisions"]

    Room -->|BELONGS_TO| Workspace
    
    %% Parent-Child Links
    Topic1 -->|DISCUSSED_IN| Room
    Topic2 -->|DISCUSSED_IN| Room

    User1[":User (Alice)"] -->|PARTICIPATED_IN| Topic1
    User2[":User (Bob)"] -->|PARTICIPATED_IN| Topic1
```

---

## 🏃 Execution Steps

### 1. Installation
```bash
cd /Users/prakhar/.gemini/antigravity/scratch/slack_etl
pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
Make sure your `.env` contains:
```env
SLACK_BOT_TOKEN=xoxb-your-token
OPENAI_API_KEY=sk-your-openai-key
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

### 3. Run the Parent-Child Pipeline
```bash
python parent_child_slack_pipeline.py
```

---

## 🛠️ What the Pipeline Does

1. **Step 1 (Parent Nodes)**: Pulls all conversation rooms (Public Channels, Private Channels, DMs, Group DMs) and creates **`:Room`** parent nodes in Neo4j.
2. **Step 2 (LLM Topic Analysis)**: Reads room history transcripts and passes them to OpenAI (`gpt-4o-mini`).
3. **Step 3 (Child Nodes)**: Generates **`:TopicNode`** child nodes storing:
   - `title`: Extracted discussion topic.
   - `summary`: Abstractive 2-3 sentence overview.
   - `decisions`: Action items / decisions agreed upon.
   - `keywords`: Domain entity tags.
   - `participants`: List of users involved.
4. **Step 4 (Relationships)**: Connects `(:TopicNode)-[:DISCUSSED_IN]->(:Room)` and `(:User)-[:PARTICIPATED_IN]->(:TopicNode)`.
