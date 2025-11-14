import enum
from dataclasses import dataclass
from uuid import UUID

from a8t_tools.db import pagination as pg
from a8t_tools.db import sorting as sr

from app.domain.clips.schemas import ClipDetailsFull
from app.domain.common.schemas import APIModel
from app.domain.news.schemas import NewsDetailsFull
from app.domain.projects.schemas import Project, ProjectDetailsFull


class UserProfilePartialUpdate(APIModel):
    firstname: str | None = None
    lastname: str | None = None
    description: str | None = None
    avatar_attachment_id: UUID | None = None


class ProfileProjectsResponse(APIModel):
    project_id: UUID
    project: ProjectDetailsFull

    class Config:
        orm_mode = True


class ProfileLikeProjectsResponse(APIModel):
    id: UUID
    project: ProjectDetailsFull


class ProjectLikesSorts(enum.StrEnum):
    id = enum.auto()
    name = enum.auto()
    created_at = enum.auto()


@dataclass
class ProjectLikesListRequestSchema:
    pagination: pg.PaginationCallable[ProfileLikeProjectsResponse] | None = None
    sorting: sr.SortingData[ProjectLikesSorts] | None = None


# --------------------------------------Часть с новостями


class ProfileNewsResponse(APIModel):
    news_id: UUID
    news: NewsDetailsFull

    class Config:
        orm_mode = True


class ProfileLikeNewsResponse(APIModel):
    id: UUID
    news: NewsDetailsFull


class NewsLikesSorts(enum.StrEnum):
    id = enum.auto()
    name = enum.auto()
    created_at = enum.auto()


@dataclass
class NewsLikesListRequestSchema:
    pagination: pg.PaginationCallable[ProfileLikeNewsResponse] | None = None
    sorting: sr.SortingData[NewsLikesSorts] | None = None


# --------------------------------------Часть с клипами


class ProfileClipResponse(APIModel):
    clip_id: int
    clip: ClipDetailsFull

    class Config:
        orm_mode = True


class ProfileLikeClipResponse(APIModel):
    id: int
    clip: ClipDetailsFull


class ClipLikesSorts(enum.StrEnum):
    id = enum.auto()
    name = enum.auto()
    created_at = enum.auto()


@dataclass
class ClipLikesListRequestSchema:
    pagination: pg.PaginationCallable[ProfileLikeClipResponse] | None = None
    sorting: sr.SortingData[ClipLikesSorts] | None = None
