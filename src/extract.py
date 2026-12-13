
import pandas as pd
from sqlalchemy import text

from src.db import get_engine


def extract_table(table_name, last_updated_at=None):
    """
    Extract records from an approved table in the shop schema.

    If a watermark exists, retrieve only records updated
    since that timestamp.
    """

    allowed_tables = [
        "addresses",
        "categories",
        "customers",
        "order_items",
        "orders",
        "payments",
        "products"
    ]

    if table_name not in allowed_tables:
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
