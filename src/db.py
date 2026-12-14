import time
import psycopg2

from config import SOURCE_DB_CONFIG, WAREHOUSE_DB_CONFIG
from logger import get_logger


logger = get_logger()

MAX_RETRIES = 3
RETRY_DELAY = 5


def connect_with_retry(config, database_name, readonly=False):

    for attempt in range(1, MAX_RETRIES + 1):

        connection = None

        try:

            logger.info(
                f"Connecting to {database_name}: "
                f"Attempt {attempt}/{MAX_RETRIES}"
            )

            settings = dict(config)
            settings.setdefault("connect_timeout", 10)

            connection = psycopg2.connect(**settings)

            if readonly:
                connection.set_session(readonly=True)

            logger.info(
                f"{database_name} connection successful."
            )

            return connection

        except psycopg2.OperationalError:

            if connection is not None:
                connection.close()

            logger.warning(
                f"{database_name} connection failed. "
                f"Attempt {attempt}/{MAX_RETRIES}"
            )

            if attempt == MAX_RETRIES:

                logger.error(
                    f"Maximum connection attempts reached "
                    f"for {database_name}."
                )

                raise

            time.sleep(RETRY_DELAY)

        except Exception:

            if connection is not None:
                connection.close()

            raise


def get_source_connection():

    return connect_with_retry(
        SOURCE_DB_CONFIG,
        "Source database",
        readonly=True
    )


def get_warehouse_connection():

    return connect_with_retry(
        WAREHOUSE_DB_CONFIG,
        "Warehouse database"
    )


if __name__ == "__main__":

    source_conn = None
    warehouse_conn = None

    try:

        source_conn = get_source_connection()

        with source_conn.cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()

        print("Source database connection: PASS")

        warehouse_conn = get_warehouse_connection()

        with warehouse_conn.cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()

        print("Warehouse database connection: PASS")
        print("All database connections are working.")

    except Exception as error:

        logger.error(
            f"Connection test failed: {type(error).__name__}"
        )

        raise SystemExit(1)

    finally:

        if source_conn is not None:
            source_conn.close()

        if warehouse_conn is not None:
            warehouse_conn.close()

        print("Database connections closed.")
