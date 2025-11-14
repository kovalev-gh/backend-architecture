import datetime
from uuid import UUID

from pydantic import BaseModel

from app.domain.common.schemas import APIModel


class TokenResponse(APIModel):
    access_token: str
    token_type: str = "Bearer"
    refresh_token: str


class VkTokenResponse(APIModel):
    access_token: str
    id_token: str
    token_type: str = "Bearer"
    refresh_token: str


class VkTokenInfo(APIModel):
    user_id: UUID
    token_id: UUID


class TokenPayload(APIModel):
    sub: UUID


class TokenInfo(APIModel):
    user_id: UUID | None = None
    staff_id: UUID | None = None
    token_id: UUID


class VKState(APIModel):
    state: str
    code_challenge: str
    created_at: datetime.datetime


class VKAuthData(BaseModel):
    code: str
    code_verifier: str
    device_id: str
    state: str
