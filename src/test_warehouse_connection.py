
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load environment variables from .env
load_dotenv()

# Get database connection details
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("WAREHOUSE_DB_USER"),
    password=os.getenv("WAREHOUSE_DB_PASSWORD"),
    host=os.getenv("WAREHOUSE_DB_HOST"),
    port=int(os.getenv("WAREHOUSE_DB_PORT")),
    database=os.getenv("WAREHOUSE_DB_NAME")
)

# Create database connection
engine = create_engine(database_url)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.fetchone()

        print("Connection successful!")
        print("Database:", database)
        print("User:", user)

except Exception as error:
    print("Connection failed!")
    print("Error:", error)

finally:
    engine.dispose()
