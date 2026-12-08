
import os
from dotenv import load_dotenv

load_dotenv()

# Supabase source database
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Local warehouse database
WH_DB_HOST = os.getenv("WH_DB_HOST")
WH_DB_PORT = os.getenv("WH_DB_PORT", "5432")
WH_DB_NAME = os.getenv("WH_DB_NAME")
WH_DB_USER = os.getenv("WH_DB_USER")
WH_DB_PASSWORD = os.getenv("WH_DB_PASSWORD")
