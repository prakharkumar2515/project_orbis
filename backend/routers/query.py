from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from dependencies import get_query_service
from services.query_service import BaseQueryService

router = APIRouter(prefix="/query", tags=["Query Engine"])


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Natural language query across company tools")
    user_id: Optional[str] = Field(None, description="ID of the user making the query")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Optional search filters")


class QueryResponse(BaseModel):
    query: str
    history: List[str] = Field(default_factory=list)
    answer: str
    timestamp: str


@router.post("", response_model=QueryResponse, status_code=status.HTTP_200_OK)
async def execute_query(
    request: QueryRequest,
    query_service: BaseQueryService = Depends(get_query_service),
):
    """Execute a natural language query across company tools and knowledge graph."""
    if not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query string cannot be empty.",
        )

    result = await query_service.process_query(
        query=request.query,
        user_id=request.user_id,
        filters=request.filters,
    )
    return QueryResponse(**result)
