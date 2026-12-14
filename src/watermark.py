
from sqlalchemy import text

from src.db import get_warehouse_engine


def get_watermark(table_name):
    """Get the last successful load timestamp for a table."""

    engine = get_warehouse_engine()

    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT last_updated_at
                    FROM etl.load_watermarks
                    WHERE table_name = :table_name
                """),
                {"table_name": table_name}
            )

            return result.scalar()

    finally:
        engine.dispose()


def update_watermark(table_name, last_updated_at):
    """Save the latest successfully loaded timestamp."""

    if last_updated_at is None:
        return

    engine = get_warehouse_engine()

    try:
        with engine.begin() as connection:
            connection.execute(
                text("""
                    INSERT INTO etl.load_watermarks
                        (table_name, last_updated_at)
                    VALUES
                        (:table_name, :last_updated_at)
                    ON CONFLICT (table_name)
                    DO UPDATE SET
                        last_updated_at = GREATEST(
                            etl.load_watermarks.last_updated_at,
                            EXCLUDED.last_updated_at
                        ),
                        updated_at = CURRENT_TIMESTAMP
                """),
                {
                    "table_name": table_name,
                    "last_updated_at": last_updated_at
                }
            )

    finally:
        engine.dispose()
