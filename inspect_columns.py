
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    sslmode="require"
) as connection:

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'shop'
            ORDER BY table_name, ordinal_position;
        """)

        columns = cursor.fetchall()

        current_table = None

        for table, column, data_type, nullable in columns:
            if table != current_table:
                current_table = table
                print(f"\n--- {table.upper()} ---")

            print(
                f"{column} | {data_type} | Nullable: {nullable}"
            )
