from contextlib import asynccontextmanager
from uuid import UUID

from a8t_tools.db import pagination, sorting
from a8t_tools.db.sorting import SortOrders
from a8t_tools.security.tokens import override_user_token
from dependency_injector import wiring
from fastapi import APIRouter, Depends, Form, Header, UploadFile

from app.api import deps
from app.core.containers import Container
from app.domain.storage.attachments import schemas as AttachmentSchema
from app.domain.users.core import schemas
from app.domain.users.management.queries import UserManagementListQuery
from app.domain.users.profile.schemas import (
    ClipLikesListRequestSchema,
    ClipLikesSorts,
    NewsLikesListRequestSchema,
    NewsLikesSorts,
    ProfileLikeClipResponse,
    ProfileLikeNewsResponse,
    ProfileLikeProjectsResponse,
    ProjectLikesListRequestSchema,
    ProjectLikesSorts,
)
from app.domain.users.staff.command import (
    StaffAvatarCreateCommand,
    StaffCreateCommand,
    StaffDeleteCommand,
)
from app.domain.users.staff.queries import (
    ClipLikesManagementListQuery,
    NewsLikesManagementListQuery,
    ProjectLikesManagementListQuery,
    StaffRetrieveQuery,
)
from app.domain.users.staff.schemas import StaffCreate, StaffDelete

router = APIRouter()


@asynccontextmanager
async def user_token(token: str):
    async with override_user_token(token or ""):
        yield


@router.post("/create", response_model=schemas.Staff)
@wiring.inject
async def create_staff(
    payload: StaffCreate,
    token: str = Header(...),
    command: StaffCreateCommand = Depends(wiring.Provide[Container.user.staff_create]),
) -> schemas.StaffDetails:
    async with user_token(token):
        return await command(payload)


@router.get("/get/{staff_id}", response_model=schemas.StaffDetails)
@wiring.inject
async def get_staff_by_id(
    staff_id: UUID,
    query: StaffRetrieveQuery = Depends(
        wiring.Provide[Container.user.staff_retrieve_by_id_query]
    ),
):
    return await query(staff_id)


@router.get(
    "/get/likes/projects/{staff_id}",
    response_model=pagination.CountPaginationResults[ProfileLikeProjectsResponse],
)
@wiring.inject
async def get_likes_projects(
    staff_id: UUID,
    query: ProjectLikesManagementListQuery = Depends(
        wiring.Provide[Container.project.staff_management_like_project_list_query]
    ),
    pagination: pagination.PaginationCallable[ProfileLikeProjectsResponse] = Depends(
        deps.get_skip_limit_pagination_dep(ProfileLikeProjectsResponse)
    ),
    sorting: sorting.SortingData[ProjectLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            ProjectLikesSorts,
            ProjectLikesSorts.created_at,
            SortOrders.desc,
        )
    ),
) -> pagination.Paginated[ProfileLikeProjectsResponse]:
    return await query(
        ProjectLikesListRequestSchema(pagination=pagination, sorting=sorting), staff_id
    )


@router.get(
    "/get/likes/news/{staff_id}",
    response_model=pagination.CountPaginationResults[ProfileLikeNewsResponse],
)
@wiring.inject
async def get_likes_news(
    staff_id: UUID,
    query: NewsLikesManagementListQuery = Depends(
        wiring.Provide[Container.news.staff_management_like_news_list_query]
    ),
    pagination: pagination.PaginationCallable[ProfileLikeNewsResponse] = Depends(
        deps.get_skip_limit_pagination_dep(ProfileLikeNewsResponse)
    ),
    sorting: sorting.SortingData[NewsLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            NewsLikesSorts,
            NewsLikesSorts.created_at,
            SortOrders.desc,
        )
    ),
) -> pagination.Paginated[ProfileLikeNewsResponse]:
    return await query(
        NewsLikesListRequestSchema(pagination=pagination, sorting=sorting), staff_id
    )


@router.get(
    "/get/likes/clips/{staff_id}",
    response_model=pagination.CountPaginationResults[ProfileLikeClipResponse],
)
@wiring.inject
async def get_likes_clips(
    staff_id: UUID,
    query: ClipLikesManagementListQuery = Depends(
        wiring.Provide[Container.clip.staff_management_like_clip_list_query]
    ),
    pagination: pagination.PaginationCallable[ProfileLikeClipResponse] = Depends(
        deps.get_skip_limit_pagination_dep(ProfileLikeClipResponse)
    ),
    sorting: sorting.SortingData[ClipLikesSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            ClipLikesSorts,
            ClipLikesSorts.created_at,
            SortOrders.desc,
        )
    ),
) -> pagination.Paginated[ProfileLikeClipResponse]:
    return await query(
        ClipLikesListRequestSchema(pagination=pagination, sorting=sorting), staff_id
    )


@router.get(
    "/get/list",
    response_model=pagination.CountPaginationResults[schemas.StaffDetails],
)
@wiring.inject
async def get_staff_list(
    token: str = Header(...),
    query: UserManagementListQuery = Depends(
        wiring.Provide[Container.user.management_list_query]
    ),
    pagination: pagination.PaginationCallable[schemas.StaffDetails] = Depends(
        deps.get_skip_limit_pagination_dep(schemas.StaffDetails)
    ),
    sorting: sorting.SortingData[schemas.StaffSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            schemas.StaffSorts,
            schemas.StaffSorts.created_at,
            sorting.SortOrders.desc,
        )
    ),
) -> pagination.Paginated[schemas.StaffDetails]:
    async with user_token(token):
        return await query(
            schemas.StaffListRequestSchema(pagination=pagination, sorting=sorting)
        )


@router.post("/create/avatar", response_model=AttachmentSchema.Attachment)
@wiring.inject
async def create_staff_avatar(
    attachment: UploadFile,
    staff_id: UUID = Form(...),
    token: str = Header(...),
    command: StaffAvatarCreateCommand = Depends(
        wiring.Provide[Container.attachment.staff_create_command]
    ),
) -> AttachmentSchema.Attachment:
    async with user_token(token):
        return await command(
            staff_id,
            AttachmentSchema.AttachmentCreate(
                file=attachment.file,
                name=attachment.filename,
            ),
        )


@router.delete("/delete", response_model=None)
@wiring.inject
async def delete_staff(
    payload: StaffDelete,
    token: str = Header(...),
    command: StaffDeleteCommand = Depends(wiring.Provide[Container.user.staff_delete]),
) -> None:
    async with user_token(token):
        return await command(payload)
