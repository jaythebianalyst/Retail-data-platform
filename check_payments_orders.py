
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
                COUNT(*) AS total_payments,
                COUNT(o.order_id) AS matched_orders,
                COUNT(*) - COUNT(o.order_id) AS unmatched_orders
            FROM shop.payments p
            LEFT JOIN shop.orders o
                ON p.order_id = o.order_id;
        """)

        result = cursor.fetchone()

        print("PAYMENTS → ORDERS")
        print("Total payments:", result[0])
        print("Matched orders:", result[1])
        print("Unmatched orders:", result[2])
