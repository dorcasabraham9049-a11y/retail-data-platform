
import pandas as pd

from psycopg2 import sql
from psycopg2.extras import execute_values

from config import WAREHOUSE_SCHEMA, TABLES
from db import get_warehouse_connection
from logger import get_logger
from watermark import save_watermark


logger = get_logger()


# Primary key for each staging table
PRIMARY_KEYS = {
    "categories": "category_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id"
}


# Prepare values for PostgreSQL
def prepare_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    return value


# Load a single table
def load_table(connection, table_name, dataframe):

    if table_name not in TABLES:
        raise ValueError("Invalid warehouse table name.")

    if dataframe.empty:

        logger.info(
            f"No records to load for {table_name}."
        )

        return 0

    logger.info(f"Loading table: {table_name}")

    primary_key = PRIMARY_KEYS[table_name]

    columns = list(dataframe.columns)

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    update_clause = sql.SQL(", ").join(
        sql.SQL("{} = EXCLUDED.{}").format(
            sql.Identifier(column),
            sql.Identifier(column)
        )
        for column in update_columns
    )

    query = sql.SQL("""
        INSERT INTO {}.{} ({})
        VALUES %s
        ON CONFLICT ({})
        DO UPDATE SET {}
    """).format(
        sql.Identifier(WAREHOUSE_SCHEMA),
        sql.Identifier(table_name),
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in columns
        ),
        sql.Identifier(primary_key),
        update_clause
    )

    records = [
        tuple(prepare_value(value) for value in row)
        for row in dataframe.itertuples(
            index=False,
            name=None
        )
    ]

    with connection.cursor() as cursor:

        execute_values(
            cursor,
            query.as_string(connection),
            records,
            page_size=1000
        )

    logger.info(
        f"Processed {len(records)} rows for {table_name}."
    )

    return len(records)


# Verify that extracted primary keys exist in staging
def verify_loaded_records(
    connection,
    table_name,
    dataframe
):

    if dataframe.empty:

        logger.info(
            f"{table_name}: No extracted records to verify."
        )

        return

    primary_key = PRIMARY_KEYS[table_name]

    ids = [
        prepare_value(value)
        for value in dataframe[primary_key].tolist()
    ]

    query = sql.SQL("""
        SELECT COUNT(*)
        FROM {}.{}
        WHERE {} = ANY(%s)
    """).format(
        sql.Identifier(WAREHOUSE_SCHEMA),
        sql.Identifier(table_name),
        sql.Identifier(primary_key)
    )

    with connection.cursor() as cursor:

        cursor.execute(query, (ids,))

        matched_count = cursor.fetchone()[0]

    if matched_count != len(ids):

        raise ValueError(
            f"Loaded record verification failed "
            f"for {table_name}."
        )

    logger.info(
        f"{table_name}: Verification PASS | "
        f"Matched records={matched_count}"
    )


# Load all seven tables and save extraction progress
def load_all_tables(
    extracted_data,
    extraction_cutoff=None
):

    connection = None
    loaded_counts = {}

    try:

        logger.info("Warehouse loading started.")

        connection = get_warehouse_connection()

        for table_name in TABLES:

            total_rows = 0
            chunk_number = 0

            chunks = extracted_data[table_name]

            # Support existing DataFrame callers.
            if isinstance(chunks, pd.DataFrame):
                chunks = iter([chunks])

            try:

                for dataframe in chunks:

                    chunk_number += 1

                    row_count = load_table(
                        connection,
                        table_name,
                        dataframe
                    )

                    verify_loaded_records(
                        connection,
                        table_name,
                        dataframe
                    )

                    total_rows += row_count

                    logger.info(
                        f"{table_name}: Loaded chunk "
                        f"{chunk_number} | "
                        f"Rows={row_count}"
                    )

            finally:

                if hasattr(chunks, "close"):
                    chunks.close()

            loaded_counts[table_name] = total_rows

            logger.info(
                f"{table_name}: Total rows processed="
                f"{total_rows}"
            )

            if extraction_cutoff is not None:

                save_watermark(
                    connection,
                    table_name,
                    extraction_cutoff,
                    total_rows
                )

                logger.info(
                    f"Watermark prepared for {table_name}."
                )

        # Commit data and watermarks together.
        connection.commit()

        logger.info(
            "Warehouse loading completed successfully."
        )

        if extraction_cutoff is not None:

            logger.info(
                "All watermarks saved successfully."
            )

        return loaded_counts

    except Exception:

        if connection is not None:

            connection.rollback()

        logger.error(
            "Warehouse loading failed. "
            "Changes rolled back."
        )

        raise

    finally:

        if connection is not None:

            connection.close()


if __name__ == "__main__":

    from extract import extract_incremental_tables

    extracted_data, extraction_cutoff = (
        extract_incremental_tables()
    )

    loaded_counts = load_all_tables(
        extracted_data,
        extraction_cutoff
    )

    print("\nWAREHOUSE LOADING SUMMARY")
    print("-" * 50)

    for table_name, row_count in loaded_counts.items():

        print(
            f"{table_name}: "
            f"{row_count} rows processed"
        )

    print(
        f"Total rows processed: "
        f"{sum(loaded_counts.values())}"
    )

    print(f"Saved watermark: {extraction_cutoff}")
