from uuid import UUID

from a8t_tools.db.pagination import Paginated

from app.domain.clips.repositories import LikeClipRepository
from app.domain.clips.schemas import ClipCreate
from app.domain.news.repositories import LikeNewsRepository
from app.domain.news.schemas import NewsCreate
from app.domain.projects.repositories import LikeTheProjectRepository
from app.domain.projects.schemas import ProjectCreate
from app.domain.users.auth.queries import CurrentUserQuery
from app.domain.users.core.schemas import UserDetails
from app.domain.users.permissions.schemas import BasePermissions
from app.domain.users.permissions.services import UserPermissionService
from app.domain.users.profile import schemas
from app.domain.users.profile.schemas import (
    ClipLikesListRequestSchema,
    NewsLikesListRequestSchema,
    ProjectLikesListRequestSchema,
)


class UserProfileMeQuery:
    def __init__(
        self,
        permission_service: UserPermissionService,
        current_user_query: CurrentUserQuery,
    ) -> None:
        self.permission_service = permission_service
        self.current_user_query = current_user_query

    async def __call__(self) -> UserDetails:
        await self.permission_service.assert_permissions(BasePermissions.superuser)
        return await self.current_user_query()


class ProjectLikesListQuery:
    def __init__(self, project_like_repository: LikeTheProjectRepository):
        self.project_like_repository = project_like_repository

    async def __call__(
        self, user_id: UUID, payload: schemas.ProjectLikesListRequestSchema
    ) -> Paginated[schemas.ProfileLikeProjectsResponse]:
        return await self.project_like_repository.get_project_likes_user(
            user_id, payload.pagination, payload.sorting
        )


class ProjectLikesManagementListQuery:
    def __init__(
        self, query: ProjectLikesListQuery, current_user_query: CurrentUserQuery
    ) -> None:
        self.query = query
        self.current_user_query = current_user_query

    async def __call__(
        self, payload: ProjectLikesListRequestSchema
    ) -> Paginated[ProjectCreate]:
        user = await self.current_user_query()
        user_id = user.id
        return await self.query(user_id, payload)


# --------------------------------------Часть с новостями


class NewsLikesListQuery:
    def __init__(self, news_like_repository: LikeNewsRepository):
        self.news_like_repository = news_like_repository

    async def __call__(
        self, user_id: UUID, payload: schemas.NewsLikesListRequestSchema
    ) -> Paginated[schemas.ProfileLikeNewsResponse]:
        return await self.news_like_repository.get_news_likes_user(
            user_id, payload.pagination, payload.sorting
        )


class NewsLikesManagementListQuery:
    def __init__(
        self, query: NewsLikesListQuery, current_user_query: CurrentUserQuery
    ) -> None:
        self.query = query
        self.current_user_query = current_user_query

    async def __call__(
        self, payload: NewsLikesListRequestSchema
    ) -> Paginated[NewsCreate]:
        user = await self.current_user_query()
        user_id = user.id
        return await self.query(user_id, payload)


# --------------------------------------Часть с клипами


class ClipLikesListQuery:
    def __init__(self, clip_like_repository: LikeClipRepository):
        self.clip_like_repository = clip_like_repository

    async def __call__(
        self, user_id: UUID, payload: schemas.ClipLikesListRequestSchema
    ) -> Paginated[schemas.ProfileLikeClipResponse]:
        return await self.clip_like_repository.get_clip_likes_user(
            user_id, payload.pagination, payload.sorting
        )


class ClipLikesManagementListQuery:
    def __init__(
        self, query: ClipLikesListQuery, current_user_query: CurrentUserQuery
    ) -> None:
        self.query = query
        self.current_user_query = current_user_query

    async def __call__(
        self, payload: ClipLikesListRequestSchema
    ) -> Paginated[ClipCreate]:
        user = await self.current_user_query()
        user_id = user.id
        return await self.query(user_id, payload)
