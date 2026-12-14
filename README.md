
# Online Retail Data Platform

**Group 36 — Data Engineering Capstone Project**

## 1. Project Overview

The Online Retail Data Platform is an end-to-end
Data Engineering project designed to extract,
load, transform and analyse online retail data.

The platform converts a transactional PostgreSQL
database into an analytical data warehouse that
supports business intelligence and decision-making.

The project implements an ELT architecture using
Python, PostgreSQL, SQL and dbt.

## 2. Project Objectives

- Extract data from a transactional source database.
- Implement full and incremental data ingestion.
- Build a PostgreSQL data warehouse.
- Transform raw data using dbt.
- Implement dimensional modelling and surrogate keys.
- Ensure data quality through automated testing.
- Answer five business questions using SQL.
- Implement pipeline reliability and error handling.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| Pandas | Data processing |
| Psycopg2 | PostgreSQL connectivity |
| PostgreSQL | Data warehouse |
| Supabase | Source database |
| dbt | Data transformation and testing |
| SQL | Business analytics |
| pgAdmin 4 | Database administration |
| VS Code | Development environment |
| Git and GitHub | Version control |
| Mermaid | Warehouse ERD |

## 4. System Architecture

![System Architecture](docs/architecture.png)

The platform consists of the following layers:

1. Supabase PostgreSQL source database.
2. Python full and incremental extraction.
3. PostgreSQL raw staging tables.
4. dbt staging transformations.
5. Analytical dimension and fact tables.
6. SQL-based business analysis.

## 5. Source Data

The source database contains seven tables
within the shop schema.

| Source Table | Baseline Records |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1500 |
| order_items | 3651 |
| payments | 1583 |
| **Total** | **7565** |

The source database is accessed in read-only mode.

Record counts may change as new source data arrives.

## 6. Data Ingestion

Python was selected for ingestion because it
provides flexibility and control over extraction,
loading, validation and error handling.

### Full Extraction

Full extraction retrieves all available records
from the seven source tables.

### Incremental Extraction

Incremental extraction uses updated_at timestamps
and previously saved watermarks to identify
new or modified records.

Categories and products follow a full-load policy.

A five-minute overlap is used to reduce the risk
of missing recently updated records.

### Pipeline Reliability

The pipeline implements:

- Chunked extraction of 1000 records.
- Three database connection attempts.
- Five-second retry delays.
- Transaction rollback on loading failure.
- Idempotent loading using PostgreSQL upserts.
- Record verification.
- Watermark management.
- File-based execution logging.

### Final Pipeline Execution Results

| Execution Mode | Records Processed | Duration | Status |
|---|---:|---:|---|
| Full | 7565 | 15.52 seconds | Success |
| Incremental | 56 | 14.24 seconds | Success |

The incremental run processed eight categories
and 48 products. No new or modified records were
detected in the other five tables within the
extraction window.

The incremental run processed 99.26% fewer
records than the full ingestion run.

### Chunked Extraction Results

| Order Items Chunk | Records |
|---|---:|
| Chunk 1 | 1000 |
| Chunk 2 | 1000 |
| Chunk 3 | 1000 |
| Chunk 4 | 651 |
| Total | 3651 |

All four chunks were successfully loaded
and verified.

### Failure and Recovery Demonstration

A controlled warehouse connection failure was
introduced during testing.

The pipeline exhausted its configured connection
attempts and recorded a failed execution.

After restoring the correct connection settings,
the pipeline was executed successfully.

This demonstrates connection retry handling,
failure logging and successful recovery by rerunning
the pipeline.

## 7. Data Warehouse Design

The PostgreSQL warehouse database is retail_dw.

The warehouse contains:

- staging: Raw source records.
- analytics: Transformed models and business tables.
- metadata: Pipeline watermark information.

### Warehouse Entity Relationship Diagram

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_ORDER_ITEMS : customer_key
    DIM_PRODUCTS ||--o{ FACT_ORDER_ITEMS : product_key
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : order_date_key
    DIM_ADDRESSES |o--o{ FACT_ORDER_ITEMS : shipping_address_key

    DIM_CUSTOMERS ||--o{ FACT_ORDERS : customer_key
    DIM_DATE ||--o{ FACT_ORDERS : order_date_key
    DIM_ADDRESSES |o--o{ FACT_ORDERS : shipping_address_key

    DIM_CUSTOMERS ||--o{ FACT_PAYMENTS : customer_key
    DIM_DATE |o--o{ FACT_PAYMENTS : payment_date_key

    FACT_ORDERS ||--o{ FACT_ORDER_ITEMS : order_id
    FACT_ORDERS ||--o{ FACT_PAYMENTS : order_id
```

[View Detailed Warehouse ERD](docs/warehouse_erd.md)

### Dimension Tables

| Dimension | Purpose |
|---|---|
| dim_customers | Customer analysis |
| dim_products | Product and category analysis |
| dim_addresses | Geographical analysis |
| dim_date | Calendar and time-based analysis |

### Fact Tables and Grain

| Fact Table | Grain |
|---|---|
| fact_orders | One row per order |
| fact_order_items | One row per order item |
| fact_payments | One row per payment attempt |

The primary sales fact is fact_order_items.

Separate fact tables support analysis at different
levels of detail and help prevent double-counting
when queries respect the grain of each fact.

### Design Decisions

Deterministic MD5 surrogate keys are generated for
customer, product and address dimensions.

The date dimension uses a YYYYMMDD integer key.

Product and category attributes are combined into
dim_products to simplify analytical queries.

Original source identifiers are retained for
traceability.

Dimensions follow a Type 1 approach and represent
the latest available source attributes.

The ERD represents logical relationships validated
through dbt tests.

## 8. dbt Transformation Layer

The dbt project contains:

- Seven source tables.
- Seven staging models.
- Four dimension models.
- Three fact models.
- One seed table.
- One incremental fact model.
- 131 automated data quality tests.

### Materialisation Strategy

| Model | Materialisation |
|---|---|
| Staging models | Views |
| Dimension models | Tables |
| fact_orders | Table |
| fact_payments | Table |
| fact_order_items | Incremental |
| customer_tiers | Seed |

### Incremental dbt Model

The fact_order_items model uses order_item_id
as its unique key.

The delete-and-insert strategy replaces changed
records and inserts new records.

New and changed transformed records are identified
by comparing them with existing fact records.

The final incremental dbt execution successfully
completed without inserting duplicate records.

### dbt Seed

The customer_tiers seed provides reference
classifications for customer lifetime value:

- Bronze
- Silver
- Gold

### dbt Lineage Graph

![dbt Lineage Graph](docs/dbt_lineage.png)

The lineage graph illustrates dependencies
between source tables, staging models,
dimension tables, fact tables and tests.

## 9. Data Quality

The platform implements automated validation using:

- Not null tests.
- Unique tests.
- Relationship tests.
- Accepted values tests.
- Custom SQL validation.
- Row count reconciliation.
- Financial calculation validation.

### Automated Test Results

| Result | Count |
|---|---:|
| Passed | 130 |
| Warnings | 1 |
| Errors | 0 |
| Total | 131 |

### Final dbt Build Results

| Result | Count |
|---|---:|
| Passed | 145 |
| Warnings | 1 |
| Errors | 0 |
| Skipped | 0 |
| Total | 146 |

Final dbt build duration: 16.06 seconds.

### Identified Data Quality Issues

Five order item records contained negative
quantities.

These records were preserved and flagged
for investigation rather than deleted.

They are excluded from completed sales revenue.

Inconsistent order statuses such as "complete"
were standardised to "completed".

Text fields were cleaned and legitimate missing
values were preserved.

[View Full Data Quality Report](docs/data_quality.md)

## 10. Business Analysis

Five business questions were answered using SQL.

### Question 1: Monthly Revenue Growth

Monthly revenue increased from 285475 in January
to 6389135 in September 2026.

A common table expression and the LAG window
function were used to calculate month-over-month
revenue changes.

### Question 2: Top Five Products by Category

Products were ranked within their respective
categories using a window ranking function.

Perfume Spray ranked first in the Beauty and
Personal Care category with revenue of 1392000.

### Question 3: Customer Lifetime Value

Customers were classified into Gold, Silver
and Bronze tiers using NTILE.

The highest observed customer lifetime value
was 622750.

### Question 4: Payment Success Rate

Pay on delivery recorded a success rate of 79.55%.

Card payments recorded a success rate of 75.26%.

The overall payment success rate was 77.20%.

### Question 5: New versus Returning Customers

Returning customers began to outnumber new
customers in June 2026.

Returning customers represented 75.86% of
purchasing customers in September 2026.

[View All Business Analysis Queries](sql/analysis_queries.sql)

The findings reflect the dataset at the time
of analysis and may change after subsequent runs.

## 11. Business Definitions

Revenue is calculated from completed orders
with valid positive quantities after discounts.

Customer lifetime value represents observed
historical completed sales rather than predicted
future customer value.

Customer tiers are based on relative rankings.

New customers are identified using their first
observed completed purchase.

Payment success rate is calculated using all
recorded payment attempts.

Estimated profit uses current product costs
because historical costs are unavailable.

## 12. Project Structure

```text
retail-data-platform/
    README.md
    .env.example
    .gitignore
    requirements.txt

    docs/
        architecture.png
        dbt_lineage.png
        data_quality.md
        warehouse_erd.md

    sql/
        warehouse_ddl.sql
        metadata_ddl.sql
        warehouse_integrity_checks.sql
        analysis_queries.sql

    src/
        config.py
        db.py
        logger.py
        extract.py
        load.py
        watermark.py
        main.py
        run_dbt.py

    dbt_project/
        dbt_project.yml
        profiles.yml
        models/
            staging/
            marts/
        seeds/
        tests/
```

Additional source profiling and database
connection verification scripts are located
in the src directory.

## 13. Installation and Setup

### Prerequisites

- Python
- PostgreSQL
- Git
- Authorised access to the instructor-provided
  PostgreSQL source database.

The project was developed on Windows using
Python 3.14 and PostgreSQL 18.

### Clone the Repository

```powershell
git clone https://github.com/dorcasabraham9049-a11y/retail-data-platform.git
cd retail-data-platform
```

### Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Populate the .env file with authorised
source and warehouse database credentials.

Required environment variables:

```text
SOURCE_DB_HOST
SOURCE_DB_PORT
SOURCE_DB_NAME
SOURCE_DB_USER
SOURCE_DB_PASSWORD

WAREHOUSE_DB_HOST
WAREHOUSE_DB_PORT
WAREHOUSE_DB_NAME
WAREHOUSE_DB_USER
WAREHOUSE_DB_PASSWORD
```

Never commit actual database credentials
to GitHub.

### Configure the Warehouse

Create a PostgreSQL database named retail_dw.

Using pgAdmin, connect to the local warehouse
database and execute:

- sql/warehouse_ddl.sql
- sql/metadata_ddl.sql

Analytics tables are created by dbt.

### Test Database Connections

```powershell
python src/db.py
```

## 14. Running the Pipeline

### Full Ingestion

```powershell
python src/main.py --mode full
```

### Incremental Ingestion

```powershell
python src/main.py --mode incremental
```

### Verify dbt Connectivity

```powershell
python src/run_dbt.py debug
```

### Build dbt Models and Execute Tests

```powershell
python src/run_dbt.py build
```

Alternatively, execute the individual commands:

```powershell
python src/run_dbt.py seed
python src/run_dbt.py run
python src/run_dbt.py test
```

### Run the Incremental dbt Model

```powershell
python src/run_dbt.py run --select fact_order_items
```

### Generate dbt Documentation

```powershell
python src/run_dbt.py docs generate
```

### View dbt Documentation

```powershell
python src/run_dbt.py docs serve --port 8080
```

Open http://localhost:8080 in a browser.

### Execute Business Analysis

Open the retail_dw database in pgAdmin
and execute the SQL statements located in:

sql/analysis_queries.sql

### View Pipeline Logs

```powershell
Get-Content .\logs\pipeline.log -Tail 30
```

Logs are generated locally during execution
and are excluded from Git.

## 15. Security and Reliability

- Credentials are stored in environment variables.
- The source database is read-only.
- Database connections are closed after use.
- Connection failures trigger retry attempts.
- Failed loading transactions are rolled back.
- Watermarks track successful ingestion progress.
- Logs provide pipeline execution information.
- Sensitive environment files are excluded from Git.
- Generated files and virtual environments
  are excluded from version control.

## 16. Known Limitations

- Source deletions are not automatically propagated.
- Historical dimension versions are not maintained.
- Historical product costs are unavailable.
- Negative quantities require business clarification.
- The incremental extraction overlap cannot
  capture every possible delayed source change.
- Incremental dbt comparisons may require
  optimisation for much larger datasets.
- The ingestion process does not provide a single
  consistent snapshot across all source tables.
- The confirmed final incremental ingestion
  demonstrated a run without detected changes
  in the five incrementally loaded tables.

## 17. Future Improvements

- Automated pipeline scheduling.
- Historical dimension tracking.
- Data freshness monitoring.
- Business intelligence dashboards.
- Improved pipeline observability.
- Automated notifications for pipeline failures.
- Additional incremental change validation.

## 18. Conclusion

The Online Retail Data Platform demonstrates
an end-to-end Data Engineering workflow covering
data extraction, loading, warehouse design,
incremental processing, data transformation,
automated testing and business analytics.

The final full ingestion processed 7565 records
successfully.

The final incremental ingestion processed 56 records.

The final dbt build completed with 145 successful
executions, one documented data quality warning
and zero errors.

The implementation provides a foundation for
reliable retail data analysis.

## 19. Project Team

### Group Name

Group 36

### Team Members

- Dorcas Abraham (Group Leader)
- Peter Oluwaseun Ugbalor (Group Member)

### Individual Contributions

#### Dorcas Abraham — Group Leader

Led the coordination, design, development and
implementation of the Online Retail Data Platform.

Key contributions include:

- Project planning and team coordination.
- Source database exploration and data profiling.
- Python full and incremental ingestion.
- PostgreSQL data warehouse implementation.
- Watermark management and idempotent loading.
- Chunked extraction and error handling.
- Pipeline execution logging.
- Dimensional modelling and surrogate keys.
- dbt staging, dimension and fact models.
- Incremental dbt model implementation.
- Automated data quality testing.
- SQL business analysis and interpretation.
- Architecture and warehouse ERD documentation.
- Pipeline testing and failure recovery.
- Project documentation and GitHub submission.

#### Peter Oluwaseun Ugbalor — Group Member

Contributed to the design and development of the
Online Retail Data Platform, focusing on data
extraction, loading and warehouse preparation.

Key contributions include:

- Data extraction from the instructor-provided
  PostgreSQL source database.
- Loading data into a separate data warehouse.
- Staging data organisation and preparation.
- Contribution to data warehouse design.
- Preparation of data for analytical transformations.
- Contribution to dimensional modelling and
  analytical star schema development.
- Application of Python, SQL, PostgreSQL and dbt.

### Collective Team Achievement

Group 36 developed an end-to-end Data Engineering
platform supporting full and incremental ingestion,
dimensional modelling, automated data quality
testing and SQL-based business analytics.

**Group 36 — Data Engineering Capstone Project**
