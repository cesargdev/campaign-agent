"""Database engine: one connection pool per process."""

from functools import lru_cache

from sqlalchemy import URL, Engine, create_engine, make_url

from campaign_agent.config import get_settings


def sqlalchemy_url(database_url: str) -> URL:
    """Point a plain `postgresql://` URL at the psycopg 3 driver.

    DATABASE_URL stays a plain libpq URL so psql and LangGraph's checkpointer can use it as is.
    """
    return make_url(database_url).set(drivername="postgresql+psycopg")


@lru_cache
def get_engine() -> Engine:
    return create_engine(sqlalchemy_url(str(get_settings().database_url)), pool_pre_ping=True)
