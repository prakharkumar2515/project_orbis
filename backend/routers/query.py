from fastapi import APIRouter, Depends, HTTPException, status

from dependencies import get_query_service
from services.query_service import BaseQueryService
from schema.query import QueryRequest, QueryResponse

router = APIRouter(prefix="/query", tags=["Query Engine"])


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
