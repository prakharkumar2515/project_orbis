# Project Orbis: Connective Intelligence Layer for AI-Native Companies

## Product Positioning & Scope

**Project Orbis** is an enterprise **Connective Integration & Intelligence Layer**. 
It does **NOT** write or generate code. Instead, it unifies fragmented context across company tools—Slack, Linear, GitHub, Notion, and Call Recordings—via a standardized **MCP (Model Context Protocol)** client layer and real-time webhook ingestion pipeline, making the entire company queryable and turning open-loop execution into a self-monitoring closed loop.

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           FRAGMENTED COMPANY TOOLS                              │
│                                                                                 │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐   │
│  │  Slack   │    │  Linear  │    │  GitHub  │    │  Notion  │    │  Calls   │   │
│  └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘    └────┬─────┘   │
└───────┼───────────────┼───────────────┼───────────────┼───────────────┼─────────┘
        │               │               │               │               │
        │      [ Real-Time Webhook Stream & MCP Resource Subscriptions ]         │
        └───────────────┴───────┬───────┴───────────────┴───────────────┘
                                │ (Live Events + MCP Tool Actions)
                                ▼
         ┌─────────────────────────────────────────────┐
         │       PROJECT ORBIS CONNECTIVE LAYER        │
         ├─────────────────────────────────────────────┤
         │ 1. Event Ingestion & Processing Pipeline    │
         │ 2. Unified Company Context Graph (KùzuDB)   │
         │ 3. Continuous Alignment & Drift Analyzer    │
         │ 4. Context-Aware Notification Routing Engine│
         │ 5. Natural Language Cross-Tool Query Engine │
         │ 6. Executable Spec Synthesizer for Agents   │
         │ 7. Post-Shipping Impact & Loop Verification │
         └──────────────────────┬──────────────────────┘
                                │
                                ▼
        ┌──────────────────────────────────────────────┐
        │   ACTIONABLE OUTPUTS (Dispatched via MCP)    │
        │  • Targeted Slack DMs & GitHub Inline Diffs  │
        │  • Real-time Drift & Misalignment Alerts     │
        │  • Cross-tool Query Answers & Audit Trails   │
        │  • High-Precision Specs for External Agents  │
        │  • Loop Closure Metrics & Churn Signals      │
        └──────────────────────────────────────────────┘
```

---

## Technical Architecture & Core Modules

### 1. Real-Time Event Ingestion & Processing Pipeline

Orbis reads and processes continuous events using a 3-tier ingestion architecture:

```
[ TOOL EVENT EXAMPLES ]
• GitHub: PR Opened / Diff Updated
• Linear: Ticket Status Changed
• Slack: Discussion Decision Thread
• Notion: PRD Section Updated
• Gong: Call Completed (Transcript)
           │
           ▼
┌───────────────────────────────────────────────────────────────────────┐
│ 1. INGESTION LAYER (Webhooks + MCP Subscriptions + Delta Sync)        │
│    - Endpoint: /api/v1/webhooks/{source_tool}                         │
│    - Validates security signatures & normalizes raw JSON payloads     │
└───────────────────────────────────┬───────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│ 2. GRAPH UPDATE (KùzuDB Ingestion & Linking)                          │
│    - Inserts new Node (Vertex) & updates timestamps                   │
│    - Deterministic link (#142, PRD link) + Semantic LLM link          │
└───────────────────────────────────┬───────────────────────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│ 3. DRIFT & ALIGNMENT ANALYZER (Async Event Worker)                   │
│    - Triggers Cypher graph check: "Does new PR diff in Node X diverge  │
│      from approved Notion Spec in Node Y?"                            │
└───────────────────────────────────┬───────────────────────────────────┘
                                    │ (If Drift or Misalignment Detected)
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│ 4. ACTION DISPATCHER (MCP Client Execution)                           │
│    - Traverses KùzuDB graph to resolve recipient users (PM, Dev, Lead) │
│    - Executes MCP Tool: `github.create_inline_comment()`               │
│    - Executes MCP Tool: `slack.send_dm()`                              │
└───────────────────────────────────────────────────────────────────────┘
```

#### Event Ingestion Mechanisms:
1. **Webhooks (Real-Time Push)**: Webhook endpoints for GitHub (`pull_request.opened`, `push`), Linear (`Issue.update`), Slack (`message.channels`), Notion (`page.updated`), and Fathom/Gong (`call.completed`).
2. **MCP Resource Subscriptions**: MCP client subscriptions (`mcp.subscribe("github://repo/pulls")`) for live resource updates.
3. **Delta Sync Polling (Fallback)**: Async background worker performing delta syncs every 1-5 minutes for tools without webhooks.

---

### 2. Model Context Protocol (MCP) Integration Layer
- **Standardized MCP Client**: Project Orbis operates as an MCP Client connecting to MCP Servers for GitHub, Linear, Slack, Notion, and Call Transcripts.
- **Unified Reading (`Resources`)**: Subscribes to resource streams with zero custom API glue code.
- **Standardized Action Dispatching (`Tools`)**: Executes tool actions (e.g. `linear.create_issue`, `github.create_issue_comment`, `slack.post_message`) natively via MCP tool interfaces.

---

### 3. Company Context Graph (CCG) Engine (Powered by KùzuDB)
- **Graph Storage Engine**: **KùzuDB (`kuzu`)** - High-performance embedded Graph Database designed for Graph-RAG with Cypher query support and zero server infrastructure overhead.
- **Formal Model**: Heterogeneous, Temporal, Multi-Modal Knowledge Graph $G = (V, E, T, S)$.
- **Node Tables ($V$)**: `User`, `NotionPRD`, `LinearTask`, `GitHubPR`, `SlackMessage`, `CallTranscript`, `Feature`.
- **Relational Edges ($E$)**: `IMPLEMENTS`, `SPECIFIED_BY`, `DRIFTS_FROM`, `REQUESTED_IN`, `BLOCKS`, `CREATED_BY`.
- **Dual-Stage Linking Pipeline**:
  1. *Deterministic Linking*: Resolves explicit references (`#142`, Markdown links, commit SHAs) with `confidence = 1.0`.
  2. *Semantic LLM Linking*: Vector similarity + LLM verification for implicit links with `confidence = 0.80 - 0.95`.

---

### 4. Context-Aware Notification & Action Dispatcher
- **Cypher-Based Recipient Resolution**:
  - *Spec-to-Code Drift Alerts*: Queries KùzuDB `(PR)-[:CREATED_BY]->(Dev)` and `(PR)-[:DRIFTS_FROM]->(Spec)-[:CREATED_BY]->(PM)`.
  - *Orphaned Customer Call Signals*: Queries `(Call)-[:MENTIONS]->(Feature)-[:OWNED_BY]->(PM)`.
- **Multi-Channel Dispatching via MCP**:
  - **GitHub Inline Comments**: Posted via `github.create_inline_comment` MCP tool.
  - **Slack DMs**: Delivered via `slack.send_dm` MCP tool.

---

### 5. Natural Language Company Query Engine
- **Cross-Domain Reasoning**: Translates user questions into KùzuDB Cypher graph queries + LLM synthesis to answer operational questions with direct source citations.

---

### 6. Executable Spec Synthesizer (For External AI Agents)
- **Agent Payload Export**: Compiles unstructured call transcripts, Slack threads, and Notion notes from KùzuDB sub-graphs into structured Markdown specs formatted for external AI coding agents (Cursor, Claude Code, Antigravity) or human devs.

---

### 7. Post-Shipping Closed-Loop Verification
- **Impact Tracker**: Monitors customer calls, support tickets, and Slack channels 48-72 hours after PR merge to confirm if shipped changes resolved original user issues.

---

## Proposed MVP Scope

1. **Event Ingestion Core**: Webhook handlers + MCP Resource subscribers for **Slack**, **Linear**, **GitHub**, **Notion**, and **Call Transcripts**.
2. **Context Graph Store & Query Engine**: **KùzuDB (`kuzu`)** embedded graph database with Cypher query execution & vector search.
3. **Drift & Action Dispatch Engine**: Cypher graph recipient resolution & MCP action execution.
4. **Interactive Web Workspace UI**:
   - **Interactive Context Graph Visualizer** (node-edge canvas).
   - **Real-time Event Feed & Drift Inbox** (role-filtered alerts with quick actions).
   - **Cross-Tool Query Bar** (Natural language answers with citations).
   - **Spec Synthesizer Hub** (Export ready-to-execute agent specs).
