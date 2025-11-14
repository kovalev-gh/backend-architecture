from app.domain.directions import schemas
from app.domain.directions.repositories import (
    DirectionsRepository,
    DirectionsStaffRepository,
)
from app.domain.directions.schemas import AddEmployees, DirectionsCreate


class DirectionCreateCommand:
    def __init__(
        self,
        directions_repository: DirectionsRepository,
    ) -> None:
        self.directions_repository = directions_repository

    async def __call__(self, payload: DirectionsCreate) -> None:
        create_direction = schemas.DirectionsCreate(
            name=payload.name,
            description=payload.description,
        )

        await self.directions_repository.create_direction(create_direction)


class AddEmployeesCommand:
    def __init__(
        self,
        direction_staff_repository: DirectionsStaffRepository,
    ) -> None:
        self.direction_staff_repository = direction_staff_repository

    async def __call__(self, payload: AddEmployees) -> None:
        direction_id = payload.direction_id
        staff_id = payload.staff_id

        add_staff_direction = schemas.AddEmployees(
            direction_id=direction_id,
            staff_id=staff_id,
            role=payload.role,
        )

        await self.direction_staff_repository.create_add_staff_direction(
            add_staff_direction
        )
