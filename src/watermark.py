
from config import TABLES
from db import get_warehouse_connection
from logger import get_logger


logger = get_logger()


# Retrieve the saved watermark for a table
def get_watermark(table_name):

    if table_name not in TABLES:
        raise ValueError("Invalid table name.")

    connection = get_warehouse_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT last_watermark
                FROM metadata.pipeline_watermarks
                WHERE table_name = %s;
            """, (table_name,))

            result = cursor.fetchone()

            if result is None or result[0] is None:

                logger.info(
                    f"No saved watermark for {table_name}."
                )

                return None

            return result[0]

    finally:

        connection.close()


# Save watermark after successful data processing
def save_watermark(
    connection,
    table_name,
    watermark,
    rows_processed
):

    if table_name not in TABLES:
        raise ValueError("Invalid table name.")

    with connection.cursor() as cursor:

        cursor.execute("""
            INSERT INTO metadata.pipeline_watermarks (
                table_name,
                last_watermark,
                last_run_at,
                rows_processed,
                updated_at
            )
            VALUES (
                %s,
                %s,
                CURRENT_TIMESTAMP,
                %s,
                CURRENT_TIMESTAMP
            )

            ON CONFLICT (table_name)
            DO UPDATE SET
                last_watermark = EXCLUDED.last_watermark,
                last_run_at = EXCLUDED.last_run_at,
                rows_processed = EXCLUDED.rows_processed,
                updated_at = CURRENT_TIMESTAMP;
        """, (
            table_name,
            watermark,
            rows_processed
        ))


# Retrieve watermarks for all seven tables
def get_all_watermarks():

    watermarks = {}

    for table_name in TABLES:

        watermarks[table_name] = get_watermark(
            table_name
        )

    return watermarks


# Test watermark retrieval
if __name__ == "__main__":

    print("\nPIPELINE WATERMARK SUMMARY")
    print("-" * 50)

    watermarks = get_all_watermarks()

    for table_name, watermark in watermarks.items():

        print(f"{table_name}: {watermark}")

    print("-" * 50)
    print(f"Tables checked: {len(watermarks)}")
    print("Watermark retrieval test completed.")
