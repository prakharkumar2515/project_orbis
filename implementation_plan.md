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

## Frontend Implementation Plan (React + Vite)

The frontend will be built using a minimal, ultra-clean design language matching the `Google Antigravity` aesthetic (massive typography, tight tracking, pill-shaped buttons, white/light-gray backgrounds, and high-contrast charcoal text). 
Fonts: `Google Sans Flex` (General UI) and `Google Sans Code` (Data/Terminal snippets).

### [NEW] `frontend/src/components/LandingPage.jsx`
The public-facing marketing page.
- **Top Navbar:** Minimalist header with Logo and standard navigation links.
- **Hero Section:** Massive bold headline (`text-[72px] tracking-[-3px]`), concise subtitle, and a pill-shaped solid dark primary CTA button alongside a "Watch Demo" button.
- **Demo Video:** A large `1000x600` wrapper container with extra-large rounded corners (`rounded-[24px]`) featuring a subtle gradient background and a floating central Play button.
- **Integrations Banner:** A clean horizontal strip showcasing single-color tool logos (Slack, GitHub, Notion, Linear, Jira, Hubspot, Salesforce).
- **Use Cases Section:** Three alternating large-scale blocks demonstrating the core value props:
  1. **New Employee Onboarding:** Features a mock query "What is the status of Project Helios?" displaying a synthesized answer compiling data from Jira, Notion, and Slack with floating citation tags. Pitch Angle: "From 3 weeks to 3 days."
  2. **Sales Enablement:** Features a mock "Draft Email" generated instantly by querying Hubspot, Salesforce, and Drive for SOC2 compliance. Pitch Angle: "Close deals 30% faster."
  3. **Incident Response:** Features a dark-themed mock terminal window resolving a database timeout error by synthesizing past GitHub PRs and Notion post-mortems. Pitch Angle: "Minimize system downtime."

### [NEW] `frontend/src/components/Login.jsx`
The application entry point.
- **Layout:** A minimal, centered single-column credential form inside a `600px` container.
- **Title:** "Initialize your connective intelligence" using `text-[52px]` bold tight text.
- **Fields:** Pill-shaped email and password inputs with hover/focus ring transitions.
- **Submit:** Solid dark primary CTA button.
- **SSO:** Minimal gray pill triggers for Slack and GitHub authentication.

### [NEW] `frontend/src/components/Console.jsx`
The core Orbis intelligence workspace.
- **Left Sidebar:** A clean ChatGPT-style sidebar pinned to the extreme left. Features the Orbis Core logo at the top, a new **Active Journey Dropdown**, a **Chat History / Journey Tasks toggle**, a full-width **+ New Chat** button, a clean text-only list of historical queries grouped by date, and the logged-in user profile at the bottom.
- **Main Area:** Features minimalist, whitespace-heavy tabs (currently just "Drift Detector") separated by simple typography and subtle indicators.
- **Query Feed:** A central chat-like interface displaying Orbis AI responses, cited sources (e.g., GitHub PRs, Slack messages), and context graph outputs.
- **Input Bar:** A fixed bottom input bar for natural language querying.

### [NEW] `frontend/src/components/Journey.jsx`
The personalized employee onboarding and objective workspace.
- **Layout:** 2-column architecture sharing the exact same foundation as the Console Page.
- **Left Sidebar:** Displays the active journey's checklist of tasks with clear status indicators (Green Check for Completed, Active, Pending) instead of historical chats. The "+ New Chat" button is removed from this view to maintain focus.
- **Main Area (Full-Bleed Chat):** A hyper-focused, full-bleed chat window perfectly mirroring the Orbis Console structure. The top header matches the Console ("WORKSPACE CONSOLE"), and the chat input bar and feed are identical in size, alignment, and styling. The active Task Title, along with the primary "Mark Complete" CTA and a secondary warning-styled "Blocked" button, are integrated deeply into the chat feed header. The Task Description and Linked Resources are beautifully embedded directly within the chat stream, completely removing the need for a separate right panel.
- **Aesthetic:** Exact parity with the Orbis Console Page, inheriting the same transparent dot-grid and colorful blurred-bubble background, Vercel/Linear inspired minimalism, heavy use of white space, and precise accent colors (like `#10b981` for completed states).

## User Review Required
> [!IMPORTANT]
> - All UI mockups (Login, Landing, Console, and Journey) have been finalized in Wonder.
> - Do you approve this detailed frontend implementation plan for building the React components?
> - Are we clear to execute `npx create-vite` to initialize the `frontend/` directory and begin coding?
