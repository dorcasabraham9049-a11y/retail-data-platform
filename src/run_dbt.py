
import os
import sys
import subprocess

from pathlib import Path
from dotenv import dotenv_values


# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate the dbt project
DBT_PROJECT_DIR = BASE_DIR / "dbt_project"

# Read configuration from the .env file
config = dotenv_values(BASE_DIR / ".env")


# Required warehouse environment variables
REQUIRED_VARIABLES = [
    "WAREHOUSE_DB_HOST",
    "WAREHOUSE_DB_PORT",
    "WAREHOUSE_DB_NAME",
    "WAREHOUSE_DB_USER",
    "WAREHOUSE_DB_PASSWORD"
]


def main():

    print("Starting dbt runner...", flush=True)

    # Copy the existing environment variables
    environment = os.environ.copy()

    # Load warehouse credentials
    for variable in REQUIRED_VARIABLES:

        value = config.get(variable)

        if not value:
            print(f"Missing environment variable: {variable}")
            return 1

        environment[variable] = value

    print("Warehouse configuration loaded successfully.")

    # Locate dbt inside the virtual environment
    dbt_executable = Path(sys.executable).parent / "dbt.exe"

    if not dbt_executable.exists():
        print("dbt executable not found.")
        return 1

    # Prepare the dbt command
    command = [
        str(dbt_executable),
        *sys.argv[1:],
        "--project-dir",
        str(DBT_PROJECT_DIR),
        "--profiles-dir",
        str(DBT_PROJECT_DIR)
    ]

    # Execute dbt
    result = subprocess.run(
        command,
        env=environment,
        cwd=DBT_PROJECT_DIR
    )

    return result.returncode


if __name__ == "__main__":

    raise SystemExit(main())
