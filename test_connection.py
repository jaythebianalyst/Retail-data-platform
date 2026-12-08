
import os
import psycopg
from dotenv import load_dotenv

# Load database credentials from .env
load_dotenv()

try:
    # Connect to Supabase PostgreSQL
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="require",
        connect_timeout=10
    ) as connection:

        # Test the connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            result = cursor.fetchone()

            print("Connection successful!")
            print("Database test result:", result[0])

except Exception as error:
    print("Connection failed!")
    print("Error type:", type(error).__name__)
    print("Details:", error)
