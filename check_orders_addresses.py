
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
                COUNT(o.shipping_address_id) AS orders_with_address,
                COUNT(*) - COUNT(o.shipping_address_id) AS orders_without_address,
                COUNT(a.address_id) AS matched_addresses,
                COUNT(o.shipping_address_id) - COUNT(a.address_id) AS unmatched_addresses
            FROM shop.orders o
            LEFT JOIN shop.addresses a
                ON o.shipping_address_id = a.address_id;
        """)

        result = cursor.fetchone()

        print("ORDERS → ADDRESSES")
        print("Total orders:", result[0])
        print("Orders with shipping address:", result[1])
        print("Orders without shipping address:", result[2])
        print("Matched addresses:", result[3])
        print("Unmatched addresses:", result[4])
