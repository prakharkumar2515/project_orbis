from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Natural language query across company tools")
    user_id: Optional[str] = Field(None, description="ID of the user making the query")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Optional search filters")


class QueryResponse(BaseModel):
    query: str
    history: List[str] = Field(default_factory=list)
    answer: str
    timestamp: str
