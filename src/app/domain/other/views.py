from contextlib import asynccontextmanager

from a8t_tools.security.tokens import override_user_token
from dependency_injector import wiring
from fastapi import APIRouter, Depends

from app.containers import Container
from app.domain.projects.repositories import ProjectRepository
from app.domain.users.core.repositories import StaffRepository

router = APIRouter()


@asynccontextmanager
async def user_token(token: str):
    async with override_user_token(token or ""):
        yield


@router.get("/number/projects", response_model=None)
@wiring.inject
async def create_project(
    command: ProjectRepository = Depends(
        wiring.Provide[Container.project.project_repository]
    ),
):
    return await command.get_project_count()


@router.get("/number/stuff", response_model=None)
@wiring.inject
async def create_project(
    command: StaffRepository = Depends(wiring.Provide[Container.user.staff_repository]),
):
    return await command.get_staff_count()
