
import psycopg
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from src.config import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD,
    WH_DB_HOST,
    WH_DB_PORT,
    WH_DB_NAME,
    WH_DB_USER,
    WH_DB_PASSWORD
)


def get_connection():
    """Create a direct connection to the Supabase source."""

    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def get_engine():
    """Create a SQLAlchemy engine for the Supabase source."""

    connection_url = URL.create(
        drivername="postgresql+psycopg",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME
    )

    return create_engine(connection_url)


def get_warehouse_engine():
    """Create a SQLAlchemy engine for the local warehouse."""

    connection_url = URL.create(
        drivername="postgresql+psycopg",
        username=WH_DB_USER,
        password=WH_DB_PASSWORD,
        host=WH_DB_HOST,
        port=int(WH_DB_PORT),
        database=WH_DB_NAME
    )

    return create_engine(connection_url)
