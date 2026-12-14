
import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the .env file
load_dotenv(BASE_DIR / ".env")

# Source database configuration
SOURCE_DB_CONFIG = {
    "host": os.getenv("SOURCE_DB_HOST"),
    "port": os.getenv("SOURCE_DB_PORT"),
    "database": os.getenv("SOURCE_DB_NAME"),
    "user": os.getenv("SOURCE_DB_USER"),
    "password": os.getenv("SOURCE_DB_PASSWORD"),
    "sslmode": "require"
}

# Local warehouse database configuration
WAREHOUSE_DB_CONFIG = {
    "host": os.getenv("WAREHOUSE_DB_HOST"),
    "port": os.getenv("WAREHOUSE_DB_PORT"),
    "database": os.getenv("WAREHOUSE_DB_NAME"),
    "user": os.getenv("WAREHOUSE_DB_USER"),
    "password": os.getenv("WAREHOUSE_DB_PASSWORD")
}

# Database schemas
SOURCE_SCHEMA = "shop"
WAREHOUSE_SCHEMA = "staging"

# Tables to extract and load
TABLES = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
]

# Validate database configuration
for name, config in [
    ("Source", SOURCE_DB_CONFIG),
    ("Warehouse", WAREHOUSE_DB_CONFIG)
]:
    for key, value in config.items():
        if not value:
            raise ValueError(
                f"Missing {name} database configuration: {key}"
            )

# Configuration test
if __name__ == "__main__":
    print("Source database configuration: PASS")
    print("Warehouse database configuration: PASS")
    print(f"Source schema: {SOURCE_SCHEMA}")
    print(f"Warehouse schema: {WAREHOUSE_SCHEMA}")
    print(f"Number of tables: {len(TABLES)}")
    print("Configuration loaded successfully.")
