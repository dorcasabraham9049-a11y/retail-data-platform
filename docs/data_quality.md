
# Online Retail Data Platform
## Data Quality Report

## 1. Introduction

This report describes the data quality issues identified
during the extraction, loading and transformation of
the online retail source database.

Data quality was assessed using SQL profiling,
Python validation and automated dbt tests.

## 2. Source Data Overview

| Source Table | Baseline Row Count |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1500 |
| order_items | 3651 |
| payments | 1583 |
| Total | 7565 |

These counts represent the verified baseline dataset.
The source database may change over time.

## 3. Identified Data Quality Issues

### 3.1 Negative Order Quantities

Five order items contained negative quantities.

| Order Item ID | Order ID | Quantity |
|---|---:|---:|
| 742 | 300 | -1 |
| 1491 | 600 | -1 |
| 2224 | 900 | -1 |
| 2961 | 1200 | -1 |
| 3689 | 1500 | -1 |

Impact:

- Negative quantities produce negative sales amounts.
- Including these records in ordinary sales metrics
  may distort revenue calculations.
- The combined negative net sales amount was -67675.

Resolution:

- Original records were preserved.
- An is_valid_quantity flag was introduced.
- A data_quality_status column identifies anomalies.
- Invalid quantities are excluded from completed
  sales revenue calculations.
- A custom dbt test reports these records as warnings.

The exact business meaning of the negative quantities
has not been confirmed. They may represent returns
or invalid source transactions.

### 3.2 Inconsistent Order Status

The source database contained both "complete"
and "completed" order status values.

Resolution:

- Status values were converted to lowercase.
- Leading and trailing spaces were removed.
- "complete" was standardised to "completed".

A total of 68 records used the "complete" status
during the original profiling exercise.

### 3.3 Text Standardisation

Text fields were standardised to improve consistency.

Transformations included:

- Trimming customer names.
- Converting email addresses to lowercase.
- Trimming product and category names.
- Standardising payment methods and statuses.
- Cleaning address fields.
- Combining first and last names into full_name.

### 3.4 Missing Values

Nullable source fields include customer contact
information, product cost prices, shipping addresses
and payment dates.

Resolution:

- Legitimate missing values were preserved.
- Mandatory identifiers were validated using
  not_null tests.
- Nullable foreign keys were permitted where
  appropriate.
- Missing cost prices were not replaced with
  invented values.
- Estimated profit remains NULL when cost
  information is unavailable.

### 3.5 Duplicate Record Prevention

Duplicate records can occur when ingestion
pipelines are executed repeatedly.

Resolution:

- Primary keys identify raw staging records.
- PostgreSQL ON CONFLICT DO UPDATE supports
  idempotent loading.
- dbt unique tests validate warehouse identifiers.
- The incremental sales fact uses order_item_id
  as its unique key.

No duplicate identifier violations were reported
during the completed dbt validation run.

### 3.6 Referential Integrity

Relationships between customers, addresses,
products, categories, orders, order items and
payments were validated.

Resolution:

- Source relationships were checked.
- Dimension surrogate keys were generated.
- Fact tables reference warehouse dimension keys.
- dbt relationship tests validate foreign keys.
- Shipping address ownership was validated.

All configured relationship tests passed in the
latest confirmed comprehensive test run.

### 3.7 Financial Calculations

Sales calculations were validated to ensure
consistent treatment of quantities, prices
and percentage discounts.

The following measures were calculated:

- Gross sales.
- Discount amount.
- Net sales.
- Estimated product profit.
- Completed sales amount.

Custom dbt tests verify the sales and profit
calculations.

Historical product costs are unavailable in the
current model. Profit measures therefore use
current product costs and are labelled estimates.

## 4. Automated Data Quality Testing

The project implements the following tests:

- Not null tests.
- Unique tests.
- Relationship tests.
- Accepted values tests.
- Custom SQL validation tests.
- Row count reconciliation.
- Financial calculation validation.
- Payment date consistency checks.
- Shipping address ownership checks.

## 5. Data Quality Test Results

| Test Category | Total |
|---|---:|
| Source tests | 27 |
| Staging tests | 40 |
| Custom tests | 7 |
| Seed tests | 6 |
| Dimension tests | 16 |
| Fact table tests | 35 |
| Total | 131 |

### Latest Confirmed Test Execution

| Result | Count |
|---|---:|
| Passed | 130 |
| Warnings | 1 |
| Errors | 0 |
| Skipped | 0 |
| Total | 131 |

Test pass rate: 99.24%.

The single warning relates to the five negative
order quantity records intentionally preserved
for traceability.

## 6. Data Quality and Pipeline Reliability

The ingestion pipeline implements:

- Connection retry attempts.
- Chunked order item extraction.
- Incremental timestamp filtering.
- Watermark management.
- Transaction rollback.
- Record verification.
- File-based logging.
- Idempotent loading.

Watermarks are committed together with successfully
loaded records to reduce the risk of losing
incremental extraction progress.

## 7. Known Limitations

- Negative quantities require business confirmation.
- Source deletions are not automatically propagated.
- Dimensions maintain current attributes rather
  than historical versions.
- Estimated profit uses current product costs.
- Incremental extraction uses a five-minute overlap.
  Changes arriving outside this overlap may be missed.
- Completed sales revenue is an analytical measure
  and not a confirmed accounting revenue definition.

## 8. Recommendations

- Investigate the five negative quantity records.
- Continue monitoring automated data quality tests.
- Confirm return and refund accounting rules.
- Introduce historical dimension tracking if needed.
- Consider additional data freshness monitoring.

## 9. Conclusion

The Online Retail Data Platform implements automated
data quality validation across ingestion, staging
and analytical layers.

The latest comprehensive validation completed with
130 passed tests, one documented warning and
zero errors.

The warehouse preserves source traceability while
providing standardised data for business analysis.
