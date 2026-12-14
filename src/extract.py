import pandas as pd
from sqlalchemy import text

from src.db import get_engine


ALLOWED_TABLES = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products"
]


def extract_table(table_name, last_updated_at=None):
    """
    Extract records from an approved table in the shop schema.

    Supports incremental extraction using updated_at.
    """

    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Table not allowed: {table_name}")

    query = f'SELECT * FROM shop."{table_name}"'
    params = {}

    if last_updated_at is not None:
        query += " WHERE updated_at >= :last_updated_at"
        params["last_updated_at"] = last_updated_at

    engine = get_engine()

    try:
        dataframe = pd.read_sql_query(
            text(query),
            engine,
            params=params
        )

        return dataframe

    finally:
        engine.dispose()


def extract_table_in_chunks(
    table_name,
    last_updated_at=None,
    chunk_size=500
):
    """
    Extract records in smaller batches.

    Designed for large tables such as order_items.
    """

    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Table not allowed: {table_name}")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    query = f'SELECT * FROM shop."{table_name}"'
    params = {}

    if last_updated_at is not None:
        query += " WHERE updated_at >= :last_updated_at"
        params["last_updated_at"] = last_updated_at

    engine = get_engine()

    try:
        with engine.connect() as connection:

            chunks = pd.read_sql_query(
                text(query),
                connection,
                params=params,
                chunksize=chunk_size
            )

            for chunk in chunks:
                yield chunk

    finally:
        engine.dispose()
        