import enum
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from a8t_tools.db import pagination as pg
from a8t_tools.db import sorting as sr

from app.domain.common.schemas import APIModel
from app.domain.users.staff.schemas import Staff, StaffDetails


class DirectionsCreate(APIModel):
    name: str
    description: str


class DirectionStaffResponse(APIModel):
    staff_id: UUID
    role: str
    staff: StaffDetails

    class Config:
        orm_mode = True


class DirectionResponse(DirectionsCreate):
    id: UUID
    staff_members: list[DirectionStaffResponse] = []


class AddEmployees(APIModel):
    direction_id: UUID
    staff_id: UUID
    role: str


class DirectionsSorts(enum.StrEnum):
    id = enum.auto()
    name = enum.auto()
    created_at = enum.auto()


@dataclass
class DirectionListRequestSchema:
    pagination: pg.PaginationCallable[DirectionResponse] | None = None
    sorting: sr.SortingData[DirectionsSorts] | None = None
