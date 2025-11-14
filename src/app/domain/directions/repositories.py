from a8t_tools.db.pagination import Paginated, PaginationCallable
from a8t_tools.db.sorting import SortingData
from a8t_tools.db.transactions import AsyncDbTransaction
from a8t_tools.db.utils import CrudRepositoryMixin
from sqlalchemy.orm import selectinload
from sqlalchemy.sql.base import ExecutableOption

from app.domain.common import models
from app.domain.common.schemas import IdContainer
from app.domain.directions import schemas


class DirectionsRepository(CrudRepositoryMixin[models.Direction]):
    load_options = [
        selectinload(models.Direction.staff_members)
        .selectinload(models.DirectionStaff.staff)
        .joinedload(models.Staff.avatar_attachment),
    ]

    def __init__(self, transaction: AsyncDbTransaction):
        self.model = models.Direction
        self.transaction = transaction

    async def create_direction(self, payload: schemas.DirectionsCreate) -> IdContainer:
        return IdContainer(id=await self._create(payload))

    async def get_direction(
        self,
        pagination: PaginationCallable[schemas.DirectionResponse] | None = None,
        sorting: SortingData[schemas.DirectionsSorts] | None = None,
    ) -> Paginated[schemas.DirectionResponse]:
        return await self._get_list(
            schemas.DirectionResponse,
            pagination=pagination,
            sorting=sorting,
            options=self.load_options,
        )


class DirectionsStaffRepository(CrudRepositoryMixin[models.DirectionStaff]):
    load_options: list[ExecutableOption] = [
        selectinload(models.ProjectStaff.staff).joinedload(
            models.Staff.avatar_attachment
        ),
    ]

    def __init__(self, transaction: AsyncDbTransaction):
        self.model = models.DirectionStaff
        self.transaction = transaction

    async def create_add_staff_direction(
        self, payload: schemas.AddEmployees
    ) -> IdContainer:
        return IdContainer(id=await self._create(payload))
