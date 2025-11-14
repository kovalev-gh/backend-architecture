from uuid import UUID

from a8t_tools.db.pagination import Paginated

from app.domain.clips.repositories import LikeClipRepository
from app.domain.clips.schemas import ClipCreate
from app.domain.news.repositories import LikeNewsRepository
from app.domain.news.schemas import NewsCreate
from app.domain.projects.repositories import LikeTheProjectRepository
from app.domain.projects.schemas import ProjectCreate
from app.domain.users.core.repositories import StaffRepository
from app.domain.users.profile.schemas import (
    ClipLikesListRequestSchema,
    NewsLikesListRequestSchema,
    ProfileLikeClipResponse,
    ProfileLikeNewsResponse,
    ProfileLikeProjectsResponse,
    ProjectLikesListRequestSchema,
)
from app.domain.users.staff import schemas


class StaffRetrieveQuery:
    def __init__(self, staff_repository: StaffRepository):
        self.staff_repository = staff_repository

    async def __call__(self, staff_id: UUID) -> schemas.StaffDetails:
        staff_result = await self.staff_repository.get_staff_by_filter_or_none(
            schemas.StaffWhere(id=staff_id)
        )
        return schemas.StaffInternal.model_validate(staff_result)


class ProjectLikesListQuery:
    def __init__(self, project_like_repository: LikeTheProjectRepository):
        self.project_like_repository = project_like_repository

    async def __call__(
        self, staff_id: UUID, payload: ProjectLikesListRequestSchema
    ) -> Paginated[ProfileLikeProjectsResponse]:
        return await self.project_like_repository.get_project_likes_staff(
            staff_id, payload.pagination, payload.sorting
        )


class ProjectLikesManagementListQuery:
    def __init__(
        self,
        query: ProjectLikesListQuery,
    ) -> None:
        self.query = query

    async def __call__(
        self, payload: ProjectLikesListRequestSchema, staff_id: UUID
    ) -> Paginated[ProjectCreate]:
        return await self.query(staff_id, payload)


# --------------------------------------Часть с новостями


class NewsLikesListQuery:
    def __init__(self, news_like_repository: LikeNewsRepository):
        self.news_like_repository = news_like_repository

    async def __call__(
        self, staff_id: UUID, payload: NewsLikesListRequestSchema
    ) -> Paginated[ProfileLikeNewsResponse]:
        print("Это staff_id: ", staff_id)
        return await self.news_like_repository.get_news_likes_staff(
            staff_id, payload.pagination, payload.sorting
        )


class NewsLikesManagementListQuery:
    def __init__(
        self,
        query: NewsLikesListQuery,
    ) -> None:
        self.query = query

    async def __call__(
        self,
        payload: NewsLikesListRequestSchema,
        staff_id: UUID,
    ) -> Paginated[NewsCreate]:
        return await self.query(staff_id, payload)  # Порядок: staff_id, payload


# --------------------------------------Часть с клипами


class ClipLikesListQuery:
    def __init__(self, clip_like_repository: LikeClipRepository):
        self.clip_like_repository = clip_like_repository

    async def __call__(
        self, staff_id: UUID, payload: ClipLikesListRequestSchema
    ) -> Paginated[ProfileLikeClipResponse]:
        return await self.clip_like_repository.get_clip_likes_staff(
            staff_id, payload.pagination, payload.sorting
        )


class ClipLikesManagementListQuery:
    def __init__(
        self,
        query: ClipLikesListQuery,
    ) -> None:
        self.query = query

    async def __call__(
        self, payload: ClipLikesListRequestSchema, staff_id: UUID
    ) -> Paginated[ClipCreate]:
        return await self.query(staff_id, payload)
