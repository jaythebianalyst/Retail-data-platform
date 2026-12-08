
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
                tc.table_name,
                tc.constraint_name,
                tc.constraint_type
            FROM information_schema.table_constraints AS tc
            WHERE tc.table_schema = 'shop'
            ORDER BY tc.table_name, tc.constraint_type;
        """)

        constraints = cursor.fetchall()

        print("DATABASE CONSTRAINT INSPECTION")
        print("Total constraints found:", len(constraints))

        if constraints:
            for table, name, constraint_type in constraints:
                print(
                    f"Table: {table} | "
                    f"Constraint: {name} | "
                    f"Type: {constraint_type}"
                )
        else:
            print("No declared constraints found in the shop schema.")
