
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
                COUNT(*) AS total_order_items,
                COUNT(p.product_id) AS matched_products,
                COUNT(*) - COUNT(p.product_id) AS unmatched_products
            FROM shop.order_items oi
            LEFT JOIN shop.products p
                ON oi.product_id = p.product_id;
        """)

        result = cursor.fetchone()

        print("ORDER ITEMS → PRODUCTS")
        print("Total order items:", result[0])
        print("Matched products:", result[1])
        print("Unmatched products:", result[2])
