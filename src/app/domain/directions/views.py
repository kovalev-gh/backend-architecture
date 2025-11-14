from contextlib import asynccontextmanager

from a8t_tools.db import pagination, sorting
from a8t_tools.security.tokens import override_user_token
from dependency_injector import wiring
from fastapi import APIRouter, Depends, Header

from app.api import deps
from app.containers import Container
from app.domain.directions import schemas
from app.domain.directions.commands import AddEmployeesCommand, DirectionCreateCommand
from app.domain.directions.queries import DirectionManagementListQuery
from app.domain.directions.schemas import AddEmployees, DirectionsCreate

router = APIRouter()


@asynccontextmanager
async def user_token(token: str):
    async with override_user_token(token or ""):
        yield


@router.post("/create", response_model=None)
@wiring.inject
async def create_directions(
    payload: DirectionsCreate,
    token: str = Header(...),
    command: DirectionCreateCommand = Depends(
        wiring.Provide[Container.directions.create_command]
    ),
):
    async with user_token(token):
        return await command(payload)


@router.post("/add/staff", response_model=None)
@wiring.inject
async def add_staff(
    payload: AddEmployees,
    token: str = Header(...),
    command: AddEmployeesCommand = Depends(
        wiring.Provide[Container.directions.create_add_employees_command]
    ),
):
    async with user_token(token):
        return await command(payload)


@router.get(
    "/get/list",
    response_model=pagination.CountPaginationResults[schemas.DirectionResponse],
)
@wiring.inject
async def get_directions_list(
    query: DirectionManagementListQuery = Depends(
        wiring.Provide[Container.directions.management_list_query]
    ),
    pagination: pagination.PaginationCallable[schemas.DirectionResponse] = Depends(
        deps.get_skip_limit_pagination_dep(schemas.DirectionResponse)
    ),
    sorting: sorting.SortingData[schemas.DirectionsSorts] = Depends(
        deps.get_sort_order_sorting_dep(
            schemas.DirectionsSorts,
            schemas.DirectionsSorts.created_at,
            sorting.SortOrders.desc,
        )
    ),
) -> pagination.Paginated[schemas.DirectionResponse]:
    return await query(
        schemas.DirectionListRequestSchema(pagination=pagination, sorting=sorting)
    )
