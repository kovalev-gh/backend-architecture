from a8t_tools.db.transactions import AsyncDbTransaction
from dependency_injector import containers, providers

from app.domain.news.commands import (
    DeleteReminderTheNewsCommand,
    LikeTheNewsCommand,
    NewsCreateCommand,
    NewsDeleteCommand,
    NewsPartialUpdateCommand,
    ReminderTheNewsCommand,
    UnlikeTheNewsCommand,
)
from app.domain.news.queries import (
    NewsListQuery,
    NewsManagementListQuery,
    NewsRetrieveQuery,
    TaskNewsRetrieveQuery,
)
from app.domain.news.repositories import (
    LikeNewsRepository,
    NewsRepository,
    ReminderNewsRepository,
)
from app.domain.users.containers import UserContainer
from app.domain.users.profile.queries import (
    NewsLikesListQuery,
    NewsLikesManagementListQuery,
)
from app.domain.users.staff.queries import NewsLikesListQuery as StaffNewsLikesListQuery
from app.domain.users.staff.queries import (
    NewsLikesManagementListQuery as StaffNewsLikesManagementListQuery,
)


class NewsContainer(containers.DeclarativeContainer):
    transaction = providers.Dependency(instance_of=AsyncDbTransaction)

    news_repository = providers.Factory(NewsRepository, transaction=transaction)

    news_like_repository = providers.Factory(
        LikeNewsRepository, transaction=transaction
    )
    reminder_news_repository = providers.Factory(
        ReminderNewsRepository, transaction=transaction
    )

    active_tasks = {}

    user_container = providers.Container(UserContainer)

    create_command = providers.Factory(
        NewsCreateCommand,
        news_repository=news_repository,
    )

    current_news_query = providers.Factory(
        NewsRetrieveQuery, news_repository=news_repository
    )

    news_partial_update_command = providers.Factory(
        NewsPartialUpdateCommand,
        news_repository=news_repository,
    )

    news_retrieve_by_id_query = providers.Factory(
        NewsRetrieveQuery,
        news_repository=news_repository,
    )

    news_list_query = providers.Factory(
        NewsListQuery,
        news_repository=news_repository,
    )

    management_list_query = providers.Factory(
        NewsManagementListQuery,
        query=news_list_query,
    )

    task_news_query = providers.Factory(
        TaskNewsRetrieveQuery,
        reminder_news_repository=reminder_news_repository,
    )

    delete_news = providers.Factory(
        NewsDeleteCommand,
        news_repository=news_repository,
    )

    reminder_the_news_command = providers.Factory(
        ReminderTheNewsCommand,
        news_retrieve_by_id_query=news_retrieve_by_id_query,
        current_user_query=user_container.current_user_query,
        news_repository=news_repository,
        reminder_news_repository=reminder_news_repository,
        task_producer=user_container.task_producer,
    )

    delete_reminder_the_news_command = providers.Factory(
        DeleteReminderTheNewsCommand,
        news_retrieve_by_id_query=news_retrieve_by_id_query,
        task_news_query=task_news_query,
        current_user_query=user_container.current_user_query,
        news_repository=news_repository,
        reminder_news_repository=reminder_news_repository,
        task_producer=user_container.task_producer,
        active_tasks=active_tasks,
    )

    like_the_news_command = providers.Factory(
        LikeTheNewsCommand,
        news_like_repository=news_like_repository,
        news_retrieve_by_id_query=news_retrieve_by_id_query,
        current_user_query=user_container.current_user_query,
        news_repository=news_repository,
    )

    unlike_the_news_command = providers.Factory(
        UnlikeTheNewsCommand,
        news_like_repository=news_like_repository,
        news_retrieve_by_id_query=news_retrieve_by_id_query,
        current_user_query=user_container.current_user_query,
        news_repository=news_repository,
    )

    news_like_list_query = providers.Factory(
        NewsLikesListQuery,
        news_like_repository=news_like_repository,
    )

    management_like_news_list_query = providers.Factory(
        NewsLikesManagementListQuery,
        query=news_like_list_query,
        current_user_query=user_container.current_user_query,
    )

    staff_news_like_list_query = providers.Factory(
        StaffNewsLikesListQuery,
        news_like_repository=news_like_repository,
    )

    staff_management_like_news_list_query = providers.Factory(
        StaffNewsLikesManagementListQuery,
        query=staff_news_like_list_query,
    )
