from a8t_tools.db.transactions import AsyncDbTransaction
from dependency_injector import containers, providers

from app.domain.directions.commands import AddEmployeesCommand, DirectionCreateCommand
from app.domain.directions.queries import (
    DirectionListQuery,
    DirectionManagementListQuery,
)
from app.domain.directions.repositories import (
    DirectionsRepository,
    DirectionsStaffRepository,
)
from app.domain.users.containers import UserContainer


class DirectionsContainer(containers.DeclarativeContainer):
    transaction = providers.Dependency(instance_of=AsyncDbTransaction)

    directions_repository = providers.Factory(
        DirectionsRepository, transaction=transaction
    )

    direction_staff_repository = providers.Factory(
        DirectionsStaffRepository, transaction=transaction
    )

    user_container = providers.Container(UserContainer)

    create_command = providers.Factory(
        DirectionCreateCommand,
        directions_repository=directions_repository,
    )

    create_add_employees_command = providers.Factory(
        AddEmployeesCommand,
        direction_staff_repository=direction_staff_repository,
    )

    direction_list_query = providers.Factory(
        DirectionListQuery,
        directions_repository=directions_repository,
    )

    management_list_query = providers.Factory(
        DirectionManagementListQuery,
        query=direction_list_query,
    )
