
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
                COUNT(oi.order_id) AS orders_with_items,
                COUNT(*) - COUNT(oi.order_id) AS orders_without_items
            FROM shop.orders o
            LEFT JOIN (
                SELECT DISTINCT order_id
                FROM shop.order_items
            ) oi
                ON o.order_id = oi.order_id;
        """)

        total, matched, unmatched = cursor.fetchone()

        print("ORDERS → ORDER ITEMS")
        print("Total orders:", total)
        print("Orders with items:", matched)
        print("Orders without items:", unmatched)



        cursor.execute("""
            SELECT
                o.order_id,
                o.customer_id,
                o.order_date,
                o.status,
                o.total_amount
            FROM shop.orders o
            LEFT JOIN shop.order_items oi
                ON o.order_id = oi.order_id
            WHERE oi.order_id IS NULL
            ORDER BY o.order_id;
        """)

        missing_orders = cursor.fetchall()

        print("\nORDERS WITHOUT ITEMS")

        for order in missing_orders:
            print(order)



        cursor.execute("""
            SELECT
                o.order_id,
                o.status,
                o.total_amount,
                COUNT(p.payment_id) AS payment_count,
                COALESCE(SUM(p.amount), 0) AS total_paid
            FROM shop.orders o
            LEFT JOIN shop.order_items oi
                ON o.order_id = oi.order_id
            LEFT JOIN shop.payments p
                ON o.order_id = p.order_id
            WHERE oi.order_id IS NULL
            GROUP BY
                o.order_id,
                o.status,
                o.total_amount
            ORDER BY o.order_id;
        """)

        payment_results = cursor.fetchall()

        print("\nPAYMENT INVESTIGATION")

        for row in payment_results:
            print(row)
