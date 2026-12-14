import pandas as pd
from datetime import timedelta

from src.extract import extract_table, extract_table_in_chunks
from src.load import load_table
from src.watermark import get_watermark, update_watermark
from src.logger import get_logger
from src.retry import retry_operation


logger = get_logger()


@retry_operation(max_attempts=3, delay=5)
def process_table(table):

    logger.info("Processing table: %s", table)

    # Step 1: Get the previous successful watermark
    previous_watermark = get_watermark(table)

    # Recheck the previous five minutes
    last_updated_at = previous_watermark

    if last_updated_at is not None:
        last_updated_at -= timedelta(minutes=5)

    # Step 2: Extract and load order_items in chunks
    if table == "order_items":

        total_records = 0
        latest_timestamp = None

        for chunk_number, dataframe in enumerate(
            extract_table_in_chunks(
                table,
                last_updated_at,
                chunk_size=500
            ),
            start=1
        ):

            logger.info(
                "Extracted chunk %s from %s: %s records",
                chunk_number,
                table,
                len(dataframe)
            )

            # Load each chunk
            load_table(dataframe, table)

            total_records += len(dataframe)

            chunk_timestamp = dataframe["updated_at"].max()

            if pd.notna(chunk_timestamp):
                if (
                    latest_timestamp is None
                    or chunk_timestamp > latest_timestamp
                ):
                    latest_timestamp = chunk_timestamp

        logger.info(
            "Total records extracted from %s: %s",
            table,
            total_records
        )

    # Step 3: Extract and load other tables normally
    else:

        dataframe = extract_table(table, last_updated_at)

        logger.info(
            "Records extracted from %s: %s",
            table,
            len(dataframe)
        )

        load_table(dataframe, table)

        if not dataframe.empty:
            latest_timestamp = dataframe["updated_at"].max()
        else:
            latest_timestamp = None

    # Step 4: Update watermark after successful loading
    if latest_timestamp is not None:
        if (
            previous_watermark is None
            or latest_timestamp > previous_watermark
        ):
            update_watermark(table, latest_timestamp)

    logger.info("Successfully completed table: %s", table)


def run_pipeline():

    tables = [
        "addresses",
        "categories",
        "customers",
        "order_items",
        "orders",
        "payments",
        "products"
    ]

    logger.info("Starting retail data pipeline")

    for table in tables:
        try:
            process_table(table)

        except Exception:
            logger.exception(
                "Pipeline stopped while processing table: %s",
                table
            )
            raise

    logger.info("Retail data pipeline completed successfully")


if __name__ == "__main__":
    run_pipeline()
    