"""Alembic environment: how migrations connect, and what autogenerate compares against."""

from logging.config import fileConfig

import pgvector.sqlalchemy  # noqa: F401  # registers the `vector` type so Alembic can reflect it
from alembic import context
from alembic.runtime.environment import NameFilterParentNames, NameFilterType
from sqlalchemy import Connection, Engine

from campaign_agent.config import get_settings
from campaign_agent.db.engine import get_engine, sqlalchemy_url
from campaign_agent.db.schema import metadata

config = context.config

# Log through alembic.ini's settings, so `alembic upgrade` shows what it runs.
# disable_existing_loggers=False keeps the app's and pytest's loggers working.
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def include_name(
    name: str | None, type_: NameFilterType, parent_names: NameFilterParentNames
) -> bool:
    # LangGraph's PostgresSaver.setup() creates and migrates its own checkpoint* tables.
    # Without this, autogenerate would see them as unknown and propose dropping them.
    return not (type_ == "table" and name is not None and name.startswith("checkpoint"))


def run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=metadata,
        include_name=include_name,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    # Tests (pytest-alembic) pass their own engine or connection through config.attributes.
    connectable: Engine | Connection = config.attributes.get("connection") or get_engine()
    if isinstance(connectable, Connection):
        run_migrations(connectable)
        return
    with connectable.connect() as connection:
        run_migrations(connection)


def run_migrations_offline() -> None:
    """Print the SQL instead of running it (`alembic upgrade head --sql`)."""
    context.configure(
        url=sqlalchemy_url(str(get_settings().database_url)),
        target_metadata=metadata,
        include_name=include_name,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
