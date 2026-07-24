from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    username: str = Field(..., description="Login username or email")
    password: str = Field(..., description="Login password")


class UserResponse(BaseModel):
    user_id: str = Field(..., description="Unique ID of the user")
    username: str = Field(..., description="Username of the user")
    role: str = Field(..., description="Role designation of the user")
    name: str = Field(..., description="Full name of the user")


class LoginResponse(BaseModel):
    access_token: str = Field(..., description="Access token for the session")
    token_type: str = Field(..., description="Token type (e.g. bearer)")
    user: UserResponse = Field(..., description="Details of the authenticated user")
