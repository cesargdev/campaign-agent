"""Shared fixtures. Database tests need Postgres running (`make up`)."""

import uuid
from collections.abc import Iterator

import pytest
from sqlalchemy import URL, Engine, create_engine, text

from campaign_agent.config import get_settings
from campaign_agent.db.engine import sqlalchemy_url


def _server_url() -> URL:
    """The dev database's server, connected through the always-present `postgres` database."""
    return sqlalchemy_url(str(get_settings().database_url)).set(database="postgres")


@pytest.fixture
def alembic_engine() -> Iterator[Engine]:
    """A brand-new, empty database for each test, dropped afterwards.

    pytest-alembic's tests migrate from nothing and back, which would wipe the dev database,
    and a fresh database per test means no test depends on what another one left behind.
    """
    name = f"campaign_test_{uuid.uuid4().hex[:12]}"
    server = create_engine(_server_url(), isolation_level="AUTOCOMMIT")
    with server.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    engine = create_engine(_server_url().set(database=name))
    try:
        yield engine
    finally:
        engine.dispose()
        with server.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        server.dispose()
