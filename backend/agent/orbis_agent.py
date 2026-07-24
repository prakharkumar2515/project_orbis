from typing import Any, Dict, List, Optional, TypedDict
from langgraph.graph import StateGraph, START, END
from registry.query_registry import BaseQueryRegistry


class AgentState(TypedDict):
    query: str
    user_id: Optional[str]
    filters: Optional[Dict[str, Any]]
    context: List[Dict[str, Any]]
    answer: str
    history: List[str]
    status: str


class OrbisLangGraphAgent:
    """LangGraph-based agent for Project Orbis connective intelligence."""

    def __init__(self, query_registry: Optional[BaseQueryRegistry] = None) -> None:
        self.query_registry = query_registry
        self.graph = self._build_graph()

    def _build_graph(self):
        builder = StateGraph(AgentState)

        # Define nodes
        builder.add_node("parse_query", self._parse_query_node)
        builder.add_node("retrieve_context", self._retrieve_context_node)
        builder.add_node("generate_response", self._generate_response_node)

        # Define flow edges
        builder.add_edge(START, "parse_query")
        builder.add_edge("parse_query", "retrieve_context")
        builder.add_edge("retrieve_context", "generate_response")
        builder.add_edge("generate_response", END)

        return builder.compile()

    async def _parse_query_node(self, state: AgentState) -> Dict[str, Any]:
        """Node 1: Parse and normalize query inputs."""
        query = state.get("query", "")
        history = state.get("history", [])
        return {
            "status": "query_parsed",
            "history": history + [f"User Query: {query}"],
        }

    async def _retrieve_context_node(self, state: AgentState) -> Dict[str, Any]:
        """Node 2: Retrieve cross-tool graph context using QueryRegistry."""
        query = state.get("query", "")
        context_data = []

        if self.query_registry:
            db_res = await self.query_registry.fetch_query_data(
                query=query,
                user_id=state.get("user_id"),
                filters=state.get("filters"),
            )
            context_data = db_res.get("records", [])

        return {
            "context": context_data,
            "status": "context_retrieved",
        }

    async def _generate_response_node(self, state: AgentState) -> Dict[str, Any]:
        """Node 3: Synthesize context and generate final response."""
        query = state.get("query", "")
        context = state.get("context", [])

        if not context:
            answer = f"I couldn't find any relevant journeys, tasks, or chats matching '{query}' in our database."
        else:
            sections = []
            
            # Group by record type
            journeys = [r for r in context if r.get("type") == "journey"]
            tasks = [r for r in context if r.get("type") == "task"]
            chats = [r for r in context if r.get("type") == "chat"]
            users = [r for r in context if r.get("type") == "user"]
            
            if journeys:
                j_names = ", ".join([f"'{j['name']}'" for j in journeys])
                sections.append(f"Journeys: {j_names}.")
            if tasks:
                t_desc = []
                for t in tasks:
                    status_str = f"status: {t['status']}"
                    if t.get('status') == 'Blocked':
                        status_str = "⚠️ BLOCKED"
                    elif t.get('status') == 'Completed':
                        status_str = "✅ Completed"
                    t_desc.append(f"'{t['title']}' ({t['id']}, {status_str})")
                sections.append(f"Tasks: {', '.join(t_desc)}.")
            if chats:
                c_desc = []
                for c in chats:
                    c_desc.append(f"'{c['title']}' ({len(c['messages'])} messages)")
                sections.append(f"Chats: {', '.join(c_desc)}.")
            if users:
                u_desc = ", ".join([f"{u['name']} ({u['role']})" for u in users])
                sections.append(f"Users: {u_desc}.")
                
            summary = "\n- ".join([""] + sections)
            answer = f"Here is what I found in the database for '{query}':{summary}"
            
        return {
            "answer": answer,
            "status": "completed",
        }

    async def run(
        self,
        query: str,
        user_id: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
        history: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Execute the compiled LangGraph agent workflow."""
        initial_state: AgentState = {
            "query": query,
            "user_id": user_id,
            "filters": filters or {},
            "context": [],
            "answer": "",
            "history": history or [],
            "status": "initialized",
        }

        final_state = await self.graph.ainvoke(initial_state)
        return final_state


def create_orbis_agent(query_registry: Optional[BaseQueryRegistry] = None) -> OrbisLangGraphAgent:
    """Factory function to initialize and return the LangGraph agent."""
    return OrbisLangGraphAgent(query_registry=query_registry)
