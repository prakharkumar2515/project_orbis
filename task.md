# Project Orbis: Implementation Task List

- `[/]` **1. Core Architecture & Environment Setup**
  - `[x]` Configure Python dependencies in `backend/pyproject.toml` (`kuzu`, `fastapi`, `uvicorn`, `pydantic`, `httpx`)
  - `[x]` Create modular backend package layout (`orbis/mcp`, `orbis/ingestion`, `orbis/graph`, `orbis/engine`, `orbis/api`)
  - `[ ]` Set up frontend web app workspace with React + Vite + Tailwind CSS

- `[ ]` **2. Real-Time Event Ingestion Engine & MCP Layer**
  - `[ ]` Build Webhook receiver router (`/api/v1/webhooks/{source_tool}`) supporting GitHub, Linear, Slack, Notion, and Call Transcripts
  - `[ ]` Implement standardized MCP Client interface for reading `Resources`, listening to MCP resource subscriptions, and executing `Tools`
  - `[ ]` Build GitHub Webhook + MCP adapter (PRs, commits, review comments, code diffs)
  - `[ ]` Build Linear Webhook + MCP adapter (Issues, cycles, status, blockers)
  - `[ ]` Build Slack Webhook + MCP adapter (Channels, threads, decisions)
  - `[ ]` Build Notion Webhook + MCP adapter (PRDs, specs, section blocks)
  - `[ ]` Build Call Transcript Webhook + MCP adapter (Fathom/Gong speaker segments & timestamps)
  - `[ ]` Build async Delta Sync worker (1-5 min polling fallback)

- `[ ]` **3. Company Context Graph (CCG) Engine (Powered by KùzuDB)**
  - `[ ]` Initialize KùzuDB embedded graph database connection and schema initialization script
  - `[ ]` Define KùzuDB Node Tables (`User`, `NotionPRD`, `LinearTask`, `GitHubPR`, `SlackMessage`, `CallTranscript`, `Feature`)
  - `[ ]` Define KùzuDB Relational Edge Tables (`IMPLEMENTS`, `SPECIFIED_BY`, `DRIFTS_FROM`, `REQUESTED_IN`, `BLOCKS`, `CREATED_BY`)
  - `[ ]` Implement 2-stage graph ingestion pipeline (Deterministic explicit refs + LLM semantic linking)
  - `[ ]` Build Cypher graph query helper routines for N-hop relationship traversal

- `[ ]` **4. Closed-Loop Intelligence & Notification Routing Engine**
  - `[ ]` Build **Spec-to-Code Drift Detector** (using Cypher queries comparing GitHub PR diffs vs Notion PRDs & Linear tasks)
  - `[ ]` Build **Context-Aware Notification Router** (traversing KùzuDB Cypher paths to resolve PR Authors, Spec PMs, & Account Execs)
  - `[ ]` Build **MCP Action Dispatcher** (executing `github.create_inline_comment` and `slack.send_dm` MCP tools upon drift detection)
  - `[ ]` Build **Cross-Tool Natural Language Query Engine** (NL-to-Cypher graph retrieval & reasoning with source citations)
  - `[ ]` Build **Executable Spec Synthesizer** (exporting agent-ready markdown specs for Cursor/Claude Code/Antigravity)
  - `[ ]` Build **Post-Shipping Impact Tracker** (monitoring customer channels 48-72 hrs post-deploy)

- `[ ]` **5. Pre-loaded Scenario Demo Dataset ("Acme AI")**
  - `[ ]` Populate KùzuDB with realistic dataset: connected Slack threads, Gong transcripts, Notion PRDs, Linear tickets, and GitHub PR diffs showing active spec drift and resolution

- `[ ]` **6. Interactive Web Workspace UI**
  - `[ ]` Build **Interactive Context Graph Visualizer** (interactive node-edge canvas backed by KùzuDB graph API)
  - `[ ]` Build **Real-Time Event Stream & Drift Inbox** (role-filtered alerts with quick-action buttons)
  - `[ ]` Build **Cross-Tool NL Query Bar** (search interface with source citation links)
  - `[ ]` Build **Spec Synthesizer & Agent Payload Hub** (copyable/downloadable markdown specs)
  - `[ ]` Build **Closed-Loop Alignment Metrics Bar**

- `[ ]` **7. Verification & End-to-End Testing**
  - `[ ]` Test full closed loop: Event Webhook ➔ KùzuDB Context Graph ➔ Drift Analyzer ➔ MCP Action Dispatch ➔ Agent Spec Export
  - `[ ]` Document launch & usage instructions
