import logging

from celery import Celery
from dependency_injector import containers, providers

from a8t_tools.logging.utils import setup_logging
from a8t_tools.db.transactions import AsyncDbTransaction
from a8t_tools.db.utils import UnitOfWork
from a8t_tools.storage.local_storage import LocalStorageBackend
from a8t_tools.storage.s3_storage import S3StorageBackend
from a8t_tools.storage.facade import FileStorage

from app.core.config import Settings


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()
    config.from_dict(
        Settings(_env_file=".env", _env_file_encoding="utf-8").model_dump()
    )

    logging = providers.Resource(
        setup_logging,
        logger_level=logging.INFO,
        sentry_dsn=config.sentry.dsn,
        sentry_environment=config.sentry.env_name,
        sentry_traces_sample_rate=config.sentry.traces_sample_rate,
        json_logs=False,
    )

    transaction = providers.Singleton(AsyncDbTransaction, dsn=config.db.dsn)
    unit_of_work = providers.Factory(UnitOfWork, transaction=transaction)

    celery_app = providers.Singleton(
        Celery, "worker", broker=config.mq.broker_uri
    )

    local_storage_backend = providers.Factory(
        LocalStorageBackend,
        base_path=config.storage.local_storage.base_path,
        base_uri=config.storage.local_storage.base_uri,
    )

    s3_storage_backend = providers.Factory(
        S3StorageBackend,
        s3_uri=config.storage.s3_storage.endpoint_uri,
        access_key_id=config.storage.s3_storage.access_key_id,
        secret_access_key=config.storage.s3_storage.secret_access_key,
        public_storage_uri=config.storage.s3_storage.public_storage_uri,
    )

    file_storage = providers.Factory(
        FileStorage,
        backend=providers.Callable(
            lambda use_s3, local, s3: s3 if use_s3 else local,
            config.storage.use_s3,
            local_storage_backend,
            s3_storage_backend,
        ),
    )
