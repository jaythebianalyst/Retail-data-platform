
from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.postgresql import insert

from src.db import get_warehouse_engine


def load_table(dataframe, table_name):
    """
    Insert new records or update existing records
    in the warehouse staging schema.
    """

    primary_keys = {
        "addresses": "address_id",
        "categories": "category_id",
        "customers": "customer_id",
        "order_items": "order_item_id",
        "orders": "order_id",
        "payments": "payment_id",
        "products": "product_id"
    }

    if table_name not in primary_keys:
        raise ValueError(f"Table not allowed: {table_name}")

    if dataframe.empty:
        print(f"No records to load into staging.{table_name}")
        return

    engine = get_warehouse_engine()

    try:
        with engine.begin() as connection:

            metadata = MetaData()

            target_table = Table(
                table_name,
                metadata,
                schema="staging",
                autoload_with=connection
            )

            primary_key = primary_keys[table_name]

            clean_dataframe = dataframe.astype(object).where(
                dataframe.notna(),
                None
            )

            records = clean_dataframe.to_dict(orient="records")

            insert_statement = insert(target_table)

            update_values = {
                column.name: insert_statement.excluded[column.name]
                for column in target_table.columns
                if column.name != primary_key
            }

            upsert_statement = insert_statement.on_conflict_do_update(
                index_elements=[target_table.c[primary_key]],
                set_=update_values
            )

            batch_size = 500

            for start in range(0, len(records), batch_size):
                batch = records[start:start + batch_size]
                connection.execute(upsert_statement, batch)

        print(
            f"Successfully upserted {len(dataframe)} records "
            f"into staging.{table_name}"
        )

    finally:
        engine.dispose()
