
import time
import argparse

from logger import get_logger

from extract import (
    extract_all_tables,
    extract_incremental_tables,
    get_extraction_cutoff
)

from load import load_all_tables


logger = get_logger()


# Main pipeline function
def main(mode="incremental"):

    start_time = time.perf_counter()

    logger.info("=" * 50)
    logger.info("ONLINE RETAIL DATA PIPELINE STARTED")
    logger.info(f"Execution mode: {mode.upper()}")
    logger.info("=" * 50)

    try:

        # Step 1: Extract source data
        logger.info("STEP 1: DATA EXTRACTION")

        if mode == "full":

            extraction_cutoff = get_extraction_cutoff()

            extracted_data = extract_all_tables()

        elif mode == "incremental":

            extracted_data, extraction_cutoff = (
                extract_incremental_tables()
            )

        else:

            raise ValueError("Invalid extraction mode.")

        # Step 2: Load, verify and save watermarks
        logger.info(
            "STEP 2: DATA LOADING AND VERIFICATION"
        )

        loaded_counts = load_all_tables(
            extracted_data,
            extraction_cutoff
        )

        # Step 3: Calculate execution statistics
        total_records = sum(loaded_counts.values())

        duration = time.perf_counter() - start_time

        # Display table-level summary
        logger.info("=" * 50)
        logger.info("TABLE PROCESSING SUMMARY")

        for table_name, row_count in loaded_counts.items():

            logger.info(
                f"{table_name}: {row_count} rows processed"
            )

        # Display final pipeline summary
        logger.info("=" * 50)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info(f"Execution mode: {mode.upper()}")
        logger.info(f"Tables checked: {len(loaded_counts)}")
        logger.info(f"Total records processed: {total_records}")
        logger.info(f"Saved watermark: {extraction_cutoff}")
        logger.info(f"Execution time: {duration:.2f} seconds")
        logger.info("Pipeline status: SUCCESS")
        logger.info("=" * 50)

        return 0

    except Exception as error:

        logger.error(
            f"Pipeline failed: {type(error).__name__}"
        )

        logger.error("Pipeline status: FAILED")

        return 1


# Command-line configuration
if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Online Retail Data Pipeline"
    )

    parser.add_argument(
        "--mode",
        choices=["full", "incremental"],
        default="incremental",
        help="Choose the extraction mode."
    )

    args = parser.parse_args()

    raise SystemExit(main(args.mode))
