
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

try:
    with engine.connect() as connection:
        query = text("""
            SELECT
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'shop'
            ORDER BY table_name, ordinal_position;
        """)

        results = connection.execute(query).fetchall()

        current_table = None

        for row in results:
            table, column, data_type, nullable = row

            if table != current_table:
                current_table = table
                print(f"\n--- {table.upper()} ---")

            print(f"{column}: {data_type} (Nullable: {nullable})")

except Exception as error:
    print("Error:", error)

finally:
    engine.dispose()
