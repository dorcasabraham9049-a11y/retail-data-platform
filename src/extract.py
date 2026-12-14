import pandas as pd

from datetime import timedelta
from psycopg2 import sql

from config import SOURCE_SCHEMA, TABLES
from db import get_source_connection
from logger import get_logger
from watermark import get_all_watermarks


logger = get_logger()

LOOKBACK_MINUTES = 5
CHUNK_SIZE = 1000

FULL_LOAD_TABLES = {
    "categories",
    "products"
}


def get_extraction_cutoff():

    connection = get_source_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute("SELECT CURRENT_TIMESTAMP;")

            return cursor.fetchone()[0]

    finally:

        connection.close()


def extract_table_chunks(
    table_name,
    watermark=None,
    extraction_cutoff=None
):

    if table_name not in TABLES:
        raise ValueError("Invalid source table name.")

    connection = None

    try:

        connection = get_source_connection()

        if watermark is None:

            logger.info(
                f"Full extraction for table: {table_name}"
            )

            query = sql.SQL(
                "SELECT * FROM {}.{}"
            ).format(
                sql.Identifier(SOURCE_SCHEMA),
                sql.Identifier(table_name)
            )

            parameters = None

        else:

            lower_bound = watermark - timedelta(
                minutes=LOOKBACK_MINUTES
            )

            logger.info(
                f"Incremental extraction for {table_name} "
                f"from {lower_bound} to {extraction_cutoff}"
            )

            query = sql.SQL("""
                SELECT *
                FROM {}.{}
                WHERE updated_at >= %s
                  AND updated_at <= %s
            """).format(
                sql.Identifier(SOURCE_SCHEMA),
                sql.Identifier(table_name)
            )

            parameters = (
                lower_bound,
                extraction_cutoff
            )

        # Server-side cursor for the largest source table.
        if table_name == "order_items":

            cursor = connection.cursor(
                name="order_items_stream"
            )

        else:

            cursor = connection.cursor()

        total_rows = 0
        chunk_number = 0

        with cursor:

            cursor.execute(query, parameters)

            while True:

                records = cursor.fetchmany(CHUNK_SIZE)

                if not records:
                    break

                columns = [
                    column[0]
                    for column in cursor.description
                ]

                dataframe = pd.DataFrame(
                    records,
                    columns=columns,
                    dtype=object
                )

                chunk_number += 1
                total_rows += len(dataframe)

                logger.info(
                    f"{table_name}: Chunk {chunk_number} "
                    f"| Rows extracted={len(dataframe)}"
                )

                yield dataframe

        logger.info(
            f"Successfully extracted {total_rows} "
            f"rows from {table_name}."
        )

    except Exception as error:

        logger.error(
            f"Extraction failed for {table_name}: "
            f"{type(error).__name__}"
        )

        raise

    finally:

        if connection is not None:
            connection.close()


def extract_all_tables():

    logger.info("Full extraction prepared.")

    return {
        table_name: extract_table_chunks(table_name)
        for table_name in TABLES
    }


def extract_incremental_tables():

    logger.info("Incremental extraction prepared.")

    extraction_cutoff = get_extraction_cutoff()

    logger.info(
        f"Extraction cutoff: {extraction_cutoff}"
    )

    watermarks = get_all_watermarks()

    extracted_data = {}

    for table_name in TABLES:

        if table_name in FULL_LOAD_TABLES:

            logger.info(
                f"{table_name}: Full-load policy."
            )

            watermark = None

        else:

            watermark = watermarks.get(table_name)

            if watermark is None:

                logger.info(
                    f"{table_name}: No saved watermark. "
                    f"Using full extraction."
                )

        extracted_data[table_name] = (
            extract_table_chunks(
                table_name,
                watermark,
                extraction_cutoff
            )
        )

    return extracted_data, extraction_cutoff


if __name__ == "__main__":

    data, cutoff = extract_incremental_tables()

    total_rows = 0

    print("\nEXTRACTION SUMMARY")

    for table_name, chunks in data.items():

        row_count = sum(
            len(chunk) for chunk in chunks
        )

        print(f"{table_name}: {row_count} rows")

        total_rows += row_count

    print(f"Total rows extracted: {total_rows}")
    print(f"Extraction cutoff: {cutoff}")
