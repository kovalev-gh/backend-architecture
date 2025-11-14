import httpx
from dependency_injector import wiring
from fastapi import APIRouter, Body, Depends, Header, HTTPException, Query, Request
from starlette import status
from starlette.responses import JSONResponse

from app.core.containers import Container
from app.domain.users.auth.commands import (
    TokenRefreshCommand,
    UserAuthenticateCommand,
    VKAuthenticateCommand,
)
from app.domain.users.auth.schemas import TokenResponse, VKAuthData, VkTokenResponse
from app.domain.users.core import schemas
from app.domain.users.core.commands import (
    UpdatePasswordConfirmCommand,
    UpdatePasswordRequestCommand,
)
from app.domain.users.core.schemas import EmailForCode, UserCredentials

router = APIRouter()

RECAPTCHA_SECRET_KEY = ""


async def verify_recaptcha(recaptcha_token: str) -> bool:
    payload = {"secret": RECAPTCHA_SECRET_KEY, "response": recaptcha_token}

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://www.google.com/recaptcha/api/siteverify", data=payload
        )
        result = response.json()

    return result.get("success", False)


@router.post(
    "/vk",
    response_model=TokenResponse,
)
@wiring.inject
async def vk_authenticate(
    payload: VKAuthData,
    command: VKAuthenticateCommand = Depends(
        wiring.Provide[Container.user.vk_authenticate_command]
    ),
) -> TokenResponse:
    answer = await command(payload)
    print(answer)
    return answer


@router.post(
    "/authentication",
    response_model=TokenResponse,
)
@wiring.inject
async def authenticate(
    payload: UserCredentials,
    recaptcha_token: str = Body(..., embed=True),
    command: UserAuthenticateCommand = Depends(
        wiring.Provide[Container.user.authenticate_command]
    ),
) -> TokenResponse:
    is_valid_captcha = await verify_recaptcha(recaptcha_token)
    if not is_valid_captcha:
        raise HTTPException(status_code=400, detail="Invalid reCAPTCHA")

    return await command(payload)


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
@wiring.inject
async def update_refresh_token(
    refresh_token: str = Body(embed=True),
    command: TokenRefreshCommand = Depends(
        wiring.Provide[Container.user.refresh_token_command]
    ),
) -> TokenResponse:
    return await command(refresh_token)


@router.post(
    "/password/reset/request",
    response_model=None,
)
@wiring.inject
async def password_reset_request(
    payload: EmailForCode,
    command: UpdatePasswordRequestCommand = Depends(
        wiring.Provide[Container.user.update_password_request_command]
    ),
):
    return await command(payload)


@router.post(
    "/password/reset/confirm",
    status_code=status.HTTP_204_NO_CONTENT,
)
@wiring.inject
async def password_reset_confirm(
    payload: schemas.UpdatePasswordConfirm,
    command: UpdatePasswordConfirmCommand = Depends(
        wiring.Provide[Container.user.update_password_confirm_command]
    ),
) -> None:
    await command(payload)


# @router.get(
#     "/get_by_username",
#     response_model=UUID,
# )
# @wiring.inject
# async def get_user_by_username(
#         username: str,
#         user_service: UserRetrieveByUsernameQuery = Depends(wiring.Provide[Container.user.get_user_by_username]),
# ) -> Union[UUID, None]:
#     user = await user_service(username)
#     if user:
#         return user.id
#     else:
#         raise HTTPException(status_code=404, detail="User not found")
#
#
# @router.get(
#     "/get_by_email",
#     response_model=UUID,
# )
# @wiring.inject
# async def get_user_by_email(
#         user_email: str = Header(...),
#         query: UserRetrieveByEmailQuery = Depends(wiring.Provide[Container.user.get_user_by_email]),
# ) -> Union[UUID, None]:
#     user_details = await query(user_email)
#     return user_details.id
#
#
# @router.get(
#     "/get_by_code",
#     response_model=UUID,
# )
# @wiring.inject
# async def get_user_by_code(
#         code: str = Header(...),
#         query: UserRetrieveByCodeQuery = Depends(wiring.Provide[Container.user.get_userID_by_code]),
# ) -> Union[UUID, None]:
#     password_reset_code = await query(code)
#     return password_reset_code.user_id
