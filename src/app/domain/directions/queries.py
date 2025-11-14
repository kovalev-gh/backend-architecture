from a8t_tools.db.pagination import Paginated

from app.domain.directions import schemas
from app.domain.directions.repositories import DirectionsRepository
from app.domain.directions.schemas import DirectionListRequestSchema


class DirectionListQuery:
    def __init__(self, directions_repository: DirectionsRepository):
        self.directions_repository = directions_repository

    async def __call__(
        self, payload: schemas.DirectionListRequestSchema
    ) -> Paginated[schemas.DirectionResponse]:
        return await self.directions_repository.get_direction(
            payload.pagination, payload.sorting
        )


class DirectionManagementListQuery:
    def __init__(self, query: DirectionListQuery) -> None:
        self.query = query

    async def __call__(
        self, payload: DirectionListRequestSchema
    ) -> Paginated[schemas.DirectionsCreate]:
        return await self.query(payload)
