from contextlib import asynccontextmanager

from a8t_tools.db import pagination, sorting
from a8t_tools.security.tokens import override_user_token
from dependency_injector import wiring
from dependency_injector.wiring import Provide
from fastapi import APIRouter, Depends, Header, UploadFile, status

from app.api import deps
from app.core.containers import Container
from app.domain.storage.attachments import schemas as attachments
from app.domain.users.core.schemas import StaffDetails, UserDetails
from app.domain.users.profile import schemas
from app.domain.users.profile.commands import (
    UserAvatarCreateCommand,
    UserProfilePartialUpdateCommand,
)
from app.domain.users.profile.queries import (
    ClipLikesManagementListQuery,
    NewsLikesManagementListQuery,
    ProjectLikesManagementListQuery,
    UserProfileMeQuery,
)

router = APIRouter()


@asynccontextmanager
async def user_token(token: str):
    async with override_user_token(token or ""):
        yield


@router.get(
    "/me",
    response_model=UserDetails,
)
@wiring.inject
async def get_me(
    token: str = Header(...),
    query: UserProfileMeQuery = Depends(Provide[Container.user.profile_me_query]),
) -> StaffDetails:
    async with user_token(token):
        return await query()


@router.get(
    "/get/likes/projects",
    response_model=pagination.CountPaginationResults[
        schemas.ProfileLikeProjectsResponse
    ],
)
@wiring.inject
async def get_likes_projects(
    token: str = Header(...),
    query: ProjectLikesManagementListQuery = Depends(
        wiring.Provide[Container.project.management_like_project_list_query]
    ),
    pagination: pagination.PaginationCallable[
        schemas.ProfileLikeProjectsResponse
    ] = Depends(
        deps.get_skip_limit_pagination_dep(schemas.ProfileLikeProjectsResponse)
    ),
    sorting: sorting.SortingData[schemas.ProjectLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            schemas.ProjectLikesSorts,
            schemas.ProjectLikesSorts.created_at,
            sorting.SortOrders.desc,
        )
    ),
) -> pagination.Paginated[schemas.ProfileLikeProjectsResponse]:
    async with user_token(token):
        return await query(
            schemas.ProjectLikesListRequestSchema(
                pagination=pagination, sorting=sorting
            )
        )


@router.get(
    "/get/likes/news",
    response_model=pagination.CountPaginationResults[schemas.ProfileLikeNewsResponse],
)
@wiring.inject
async def get_likes_news(
    token: str = Header(...),
    query: NewsLikesManagementListQuery = Depends(
        wiring.Provide[Container.news.management_like_news_list_query]
    ),
    pagination: pagination.PaginationCallable[
        schemas.ProfileLikeNewsResponse
    ] = Depends(deps.get_skip_limit_pagination_dep(schemas.ProfileLikeNewsResponse)),
    sorting: sorting.SortingData[schemas.NewsLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            schemas.NewsLikesSorts,
            schemas.NewsLikesSorts.created_at,
            sorting.SortOrders.desc,
        )
    ),
) -> pagination.Paginated[schemas.ProfileLikeNewsResponse]:
    async with user_token(token):
        return await query(
            schemas.NewsLikesListRequestSchema(pagination=pagination, sorting=sorting)
        )


@router.get(
    "/get/likes/clips",
    response_model=pagination.CountPaginationResults[schemas.ProfileLikeClipResponse],
)
@wiring.inject
async def get_likes_clips(
    token: str = Header(...),
    query: ClipLikesManagementListQuery = Depends(
        wiring.Provide[Container.clip.management_like_clip_list_query]
    ),
    pagination: pagination.PaginationCallable[
        schemas.ProfileLikeClipResponse
    ] = Depends(deps.get_skip_limit_pagination_dep(schemas.ProfileLikeClipResponse)),
    sorting: sorting.SortingData[schemas.ClipLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            schemas.ClipLikesSorts,
            schemas.ClipLikesSorts.created_at,
            sorting.SortOrders.desc,
        )
    ),
) -> pagination.Paginated[schemas.ProfileLikeClipResponse]:
    async with user_token(token):
        return await query(
            schemas.ClipLikesListRequestSchema(pagination=pagination, sorting=sorting)
        )


@router.post("/avatar/create", response_model=attachments.Attachment)
@wiring.inject
async def create_avatar_profile(
    attachment: UploadFile,
    token: str = Header(...),
    command: UserAvatarCreateCommand = Depends(
        wiring.Provide[Container.attachment.profile_avatar_create_command]
    ),
) -> attachments.Attachment:
    async with user_token(token):
        return await command(
            attachments.AttachmentCreate(
                file=attachment.file,
                name=attachment.filename,
            ),
        )


@router.patch(
    "/partial/update",
    status_code=status.HTTP_204_NO_CONTENT,
)
@wiring.inject
async def update_profile(
    payload: schemas.UserProfilePartialUpdate,
    token: str = Header(...),
    command: UserProfilePartialUpdateCommand = Depends(
        wiring.Provide[Container.user.profile_partial_update_command]
    ),
) -> None:
    async with user_token(token):
        return await command(payload)
