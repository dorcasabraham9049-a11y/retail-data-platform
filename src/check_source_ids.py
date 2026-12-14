
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME")
)

engine = create_engine(
    database_url,
    connect_args={"sslmode": "require"}
)

id_columns = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id"
}

try:
    with engine.connect() as connection:
        for table, column in id_columns.items():
            query = text(f"""
                SELECT
                    COUNT(*) AS total_rows,
                    COUNT({column}) AS non_null_ids,
                    COUNT(DISTINCT {column}) AS unique_ids
                FROM shop.{table};
            """)

            result = connection.execute(query).fetchone()

            print(f"\n{table.upper()}")
            print("Total rows:", result[0])
            print("Non-null IDs:", result[1])
            print("Unique IDs:", result[2])

except Exception as error:
    print("Error:", error)

finally:
    engine.dispose()
