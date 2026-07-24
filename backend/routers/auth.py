from fastapi import APIRouter, Depends, HTTPException, status

from dependencies import get_auth_service
from services.auth_service import BaseAuthService
from schema.auth import LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login(
    payload: LoginRequest,
    auth_service: BaseAuthService = Depends(get_auth_service),
) -> LoginResponse:
    """Authenticate credentials and initialize session."""
    session = await auth_service.login(payload.username, payload.password)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Please use admin / admin.",
        )
    return LoginResponse(**session)
