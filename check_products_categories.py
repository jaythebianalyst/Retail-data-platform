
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
                COUNT(*) AS total_products,
                COUNT(c.category_id) AS matched_categories,
                COUNT(*) - COUNT(c.category_id) AS unmatched_categories
            FROM shop.products p
            LEFT JOIN shop.categories c
                ON p.category_id = c.category_id;
        """)

        result = cursor.fetchone()

        print("PRODUCTS → CATEGORIES")
        print("Total products:", result[0])
        print("Matched categories:", result[1])
        print("Unmatched categories:", result[2])

