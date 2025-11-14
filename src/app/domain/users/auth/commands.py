import datetime
import json
import os
import uuid
from typing import Any

import httpx
from a8t_tools.bus.producer import TaskProducer
from a8t_tools.db.transactions import logger
from a8t_tools.security import tokens
from a8t_tools.security.hashing import PasswordHashService
from dotenv import load_dotenv
from fastapi import HTTPException

from app.domain.common import enums
from app.domain.common.exceptions import AuthError
from app.domain.common.schemas import IdContainer
from app.domain.storage.attachments.repositories import AttachmentRepository
from app.domain.storage.attachments.schemas import AttachmentCreateFull
from app.domain.users.auth.queries import TokenPayloadQuery
from app.domain.users.auth.repositories import TokenRepository
from app.domain.users.auth.schemas import (
    TokenInfo,
    TokenPayload,
    TokenResponse,
    VKAuthData,
    VKState,
    VkTokenResponse,
)
from app.domain.users.core import schemas
from app.domain.users.core.queries import UserRetrieveByEmailQuery, UserRetrieveQuery
from app.domain.users.core.repositories import UserRepository
from app.domain.users.core.schemas import UserCredentials, UserInternal
from app.redis import get_redis

load_dotenv()

VK_CLIENT_ID = os.getenv("VK_CLIENT_ID")
VK_CLIENT_SECRET = os.getenv("VK_CLIENT_SECRET")
VK_REDIRECT_URI = os.getenv("VK_REDIRECT_URI")


class TokenCreateCommand:
    def __init__(
        self,
        repository: TokenRepository,
        jwt_service: tokens.JwtServiceBase,
    ) -> None:
        self.repository = repository
        self.jwt_service = jwt_service

    async def __call__(self, user: UserInternal) -> TokenResponse:
        token_id = uuid.uuid4()
        await self.repository.create_token_info(
            TokenInfo(user_id=user.id, token_id=token_id)
        )

        return await self._get_token_data(user, token_id)

    async def _get_token_data(
        self, user: UserInternal, token_id: uuid.UUID
    ) -> TokenResponse:
        access_token = await self.jwt_service.encode(
            await self._format_access_token_payload(user), "access"
        )
        refresh_token = await self.jwt_service.encode(
            await self._format_refresh_token_payload(token_id), "refresh"
        )

        return TokenResponse(access_token=access_token, refresh_token=refresh_token)

    async def _format_access_token_payload(self, user: UserInternal) -> Any:
        return json.loads(TokenPayload(sub=user.id).model_dump_json())

    async def _format_refresh_token_payload(self, token_id: uuid.UUID) -> Any:
        return json.loads(TokenPayload(sub=token_id).model_dump_json())


class TokenRefreshCommand:
    def __init__(
        self,
        repository: TokenRepository,
        query: TokenPayloadQuery,
        command: TokenCreateCommand,
        user_query: UserRetrieveQuery,
    ) -> None:
        self.repository = repository
        self.query = query
        self.command = command
        self.user_query = user_query

    async def __call__(self, refresh_token: str, device_id: str) -> TokenResponse:
        try:
            token_payload: TokenPayload = await self.query(refresh_token)
        except AuthError as e:
            token_payload: TokenPayload = await self.query(
                refresh_token, validate=False
            )
            await self.repository.delete_tokens(token_payload.sub)
            raise e

        user_tokens = await self.repository.get_token_info(token_payload.sub)

        if not user_tokens or token_payload.sub != user_tokens.token_id:
            raise AuthError(code=enums.AuthErrorCodes.invalid_token)

        # Проверка device_id
        if user_tokens.device_id != device_id:
            raise AuthError(code=enums.AuthErrorCodes.invalid_device)

        await self.repository.delete_tokens(token_payload.sub)

        return await self.command(await self.user_query(user_tokens.user_id))


class VkTokenCreateCommand:
    def __init__(
        self,
        repository: TokenRepository,
        jwt_service: tokens.JwtServiceBase,
    ) -> None:
        self.repository = repository
        self.jwt_service = jwt_service

    async def __call__(self, vk_token_data: dict, user: UserInternal) -> TokenResponse:
        token_id = uuid.uuid4()

        await self.repository.create_token_info(
            TokenInfo(user_id=user.id, token_id=token_id)
        )

        access_token = await self.jwt_service.encode(
            json.loads(TokenPayload(sub=user.id).model_dump_json()), "access"
        )
        refresh_token = await self.jwt_service.encode(
            json.loads(TokenPayload(sub=token_id).model_dump_json()), "refresh"
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )


class UserAuthenticateCommand:
    def __init__(
        self,
        get_user_by_email: UserRetrieveByEmailQuery,
        password_hash_service: PasswordHashService,
        command: TokenCreateCommand,
    ) -> None:
        self.get_user_by_email = get_user_by_email
        self.password_hash_service = password_hash_service
        self.command = command

    async def __call__(self, payload: UserCredentials) -> TokenResponse:
        user = await self.get_user_by_email(payload.email)

        if not user or not await self.password_hash_service.verify(
            payload.password,
            user.password_hash,
        ):
            raise AuthError(code=enums.AuthErrorCodes.invalid_credentials)
        return await self.command(user)


class VKAuthenticateCommand:
    def __init__(
        self,
        user_repository: UserRepository,
        token_command: VkTokenCreateCommand,
        attachment_repository: AttachmentRepository,
        task_producer: TaskProducer,
        command: TokenCreateCommand,
    ) -> None:
        self.user_repository = user_repository
        self.token_command = token_command
        self.attachment_repository = attachment_repository
        self.task_producer = task_producer
        self.command = command

    async def __call__(self, payload: VKAuthData) -> TokenResponse:
        logger.info(f"Received VK auth data: {payload}")

        async with httpx.AsyncClient() as client:
            # Обмен кода на токен
            token_data = {
                "grant_type": "authorization_code",
                "code": payload.code,
                "client_id": VK_CLIENT_ID,
                "client_secret": VK_CLIENT_SECRET,
                "redirect_uri": VK_REDIRECT_URI,
                "code_verifier": payload.code_verifier,
                "device_id": payload.device_id,
            }
            logger.debug(f"Sending token request to VK: {token_data}")

            token_response = await client.post(
                "https://id.vk.com/oauth2/auth",
                data=token_data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            token_response.raise_for_status()
            token_data = token_response.json()

            print("token_data: ", token_data)

            # Получение данных пользователя
            user_response = await client.post(
                "https://id.vk.com/oauth2/user_info",
                data={
                    "access_token": token_data["access_token"],
                    "client_id": VK_CLIENT_ID,
                },
            )
            user_response.raise_for_status()
            user_info = user_response.json()["user"]

            print("user_info: ", user_info)

            id_container = await self.attachment_repository.create_attachment(
                AttachmentCreateFull(
                    path=user_info.get("avatar"),
                )
            )

            attachment = await self.attachment_repository.get_attachment_or_none(
                id_container.id
            )
            attachment_id = attachment.id

            user = await self.user_repository.get_user_by_filter_by_email_or_none(
                schemas.UserWhere(email=user_info.get("email"))
            )

            if not user:
                user_id_container = await self.user_repository.create_user(
                    payload=schemas.UserCreate(
                        vk_id=user_info["user_id"],
                        email=user_info.get("email"),
                        firstname=user_info["first_name"],
                        lastname=user_info["last_name"],
                        avatar_attachment_id=attachment_id,
                        password_hash="",
                    ),
                )

                print("Дошло до создания токена: ", user_id_container)
                await self._enqueue_user_activation(user_id_container)
                # Генерация твоих токенов вместо VK-шных
                return await self.token_command(token_data, user_id_container)

            else:
                return await self.command(user)

    async def _enqueue_user_activation(self, user_id_container: IdContainer) -> None:
        await self.task_producer.fire_task(
            enums.TaskNames.activate_user,
            queue=enums.TaskQueues.main_queue,
            user_id_container_dict=user_id_container.json_dict(),
        )

    async def _validate_state(self, received_state: str):
        # Пример реализации с Redis (нужно установить redis-py)
        redis = await get_redis()
        stored_state = await redis.get(f"state:{received_state}")

        if not stored_state:
            raise HTTPException(status_code=400, detail="Invalid state")

        # Удаляем использованный state
        await redis.delete(f"state:{received_state}")

        # Проверка времени жизни state (например, 5 минут)
        state_data = VKState.model_validate_json(stored_state)
        if datetime.now() - state_data.created_at > datetime.timedelta(minutes=5):
            raise HTTPException(status_code=400, detail="Expired state")
