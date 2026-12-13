
from datetime import timedelta

from src.extract import extract_table
from src.load import load_table
from src.watermark import get_watermark, update_watermark
from src.logger import get_logger
from src.retry import retry_operation


logger = get_logger()


@retry_operation(max_attempts=3, delay=5)
def process_table(table):

    logger.info("Processing table: %s", table)

    # Step 1: Get the previous successful watermark
    last_updated_at = get_watermark(table)

    # Recheck the previous five minutes
    if last_updated_at is not None:
        last_updated_at -= timedelta(minutes=5)

    # Step 2: Extract records
    dataframe = extract_table(table, last_updated_at)

    logger.info(
        "Records extracted from %s: %s",
        table,
        len(dataframe)
    )

    # Step 3: Load records
    load_table(dataframe, table)

    # Step 4: Update watermark after successful loading
    if not dataframe.empty:
        latest_timestamp = dataframe["updated_at"].max()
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
