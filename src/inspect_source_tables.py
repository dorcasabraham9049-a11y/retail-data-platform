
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
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'shop'
              AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)

        tables = connection.execute(query).fetchall()

        print("Tables available in the shop schema:")

        for table in tables:
            print("-", table[0])

        print("\nTotal tables:", len(tables))

except Exception as error:
    print("Error:", error)

finally:
    engine.dispose()
