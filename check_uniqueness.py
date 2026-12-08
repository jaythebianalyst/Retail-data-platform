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
                COUNT(*) AS total_orders,
                COUNT(c.customer_id) AS matched_customers,
                COUNT(*) - COUNT(c.customer_id) AS unmatched_customers
            FROM shop.orders o
            LEFT JOIN shop.customers c
                ON o.customer_id = c.customer_id;
        """)

        total, matched, unmatched = cursor.fetchone()

        print("ORDERS → CUSTOMERS")
        print("Total orders:", total)
        print("Matched customers:", matched)
        print("Unmatched customers:", unmatched)