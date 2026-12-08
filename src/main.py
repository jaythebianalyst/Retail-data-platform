from src.extract import extract_table
from src.load import load_table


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

    for table in tables:
        print(f"\nProcessing table: {table}")

        dataframe = extract_table(table)

        load_table(dataframe, table)


if __name__ == "__main__":
    run_pipeline()