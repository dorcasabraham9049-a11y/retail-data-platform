
import logging
from pathlib import Path


# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate the logs directory
LOG_DIR = BASE_DIR / "logs"

# Ensure the logs directory exists
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Define the log file location
LOG_FILE = LOG_DIR / "pipeline.log"


# Create a reusable logging function
def get_logger():

    logger = logging.getLogger("retail_pipeline")

    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Prevent duplicate log handlers
    if not logger.handlers:

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # Save log messages to a file
        file_handler = logging.FileHandler(
            LOG_FILE,
            mode="a",
            encoding="utf-8"
        )

        file_handler.setFormatter(formatter)

        # Display log messages in the terminal
        console_handler = logging.StreamHandler()

        console_handler.setFormatter(formatter)

        # Add both handlers to the logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


# Test the logging configuration
if __name__ == "__main__":

    logger = get_logger()

    logger.info("Pipeline logging test started.")
    logger.info("Logging configuration successful.")
    logger.info("Pipeline logging test completed.")
