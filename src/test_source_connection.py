
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Build the source database connection
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("SOURCE_DB_USER"),
    password=os.getenv("SOURCE_DB_PASSWORD"),
    host=os.getenv("SOURCE_DB_HOST"),
    port=int(os.getenv("SOURCE_DB_PORT")),
    database=os.getenv("SOURCE_DB_NAME")
)

# Create connection with SSL enabled
engine = create_engine(
    database_url,
    connect_args={"sslmode": "require"}
)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.fetchone()

        print("Source connection successful!")
        print("Database:", database)
        print("User:", user)

except Exception as error:
    print("Source connection failed!")
    print("Error:", error)

finally:
    engine.dispose()
