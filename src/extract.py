
import pandas as pd

from src.db import get_engine


def extract_table(table_name):
    """
    Extract records from an approved table in the shop schema
    and return them as a pandas DataFrame.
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

    engine = get_engine()

    try:
        dataframe = pd.read_sql_query(query, engine)
        return dataframe

    finally:
        engine.dispose()
