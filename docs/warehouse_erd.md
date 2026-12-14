
# Online Retail Data Platform — Warehouse ERD

## Overview

The data warehouse uses dimensional modelling to
support retail sales, customer, product, order,
payment and geographical analysis.

The analytics schema contains four dimension tables
and three fact tables.

## Warehouse Entity Relationship Diagram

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

    DIM_CUSTOMERS {
        text customer_key PK
        bigint customer_id UK
        text first_name
        text last_name
        text full_name
        text email
        text phone
        date signup_date
        boolean is_active
    }

    DIM_PRODUCTS {
        text product_key PK
        bigint product_id UK
        integer category_id
        text sku
        text product_name
        text category_name
        text category_description
        numeric unit_price
        numeric cost_price
        numeric unit_profit
        numeric profit_margin_pct
        boolean is_active
    }

    DIM_ADDRESSES {
        text address_key PK
        bigint address_id UK
        bigint customer_id
        text address_type
        text address_line
        text city
        text state
        text country
        text postal_code
        boolean is_default
    }

    DIM_DATE {
        integer date_key PK
        date full_date UK
        integer day_of_month
        integer day_of_week
        text day_name
        integer week_of_year
        integer iso_week_year
        integer month_number
        text month_name
        integer quarter
        integer year
        boolean is_weekend
    }

    FACT_ORDERS {
        bigint order_id PK
        text customer_key FK
        text shipping_address_key FK
        integer order_date_key FK
        bigint customer_id
        bigint shipping_address_id
        timestamptz order_date
        date order_day
        text order_status
        numeric order_amount
        integer order_count
        integer completed_order_count
        integer cancelled_order_count
        timestamptz created_at
        timestamptz updated_at
    }

    FACT_ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id FK
        text customer_key FK
        text product_key FK
        text shipping_address_key FK
        integer order_date_key FK
        bigint customer_id
        bigint product_id
        bigint shipping_address_id
        date order_day
        text order_status
        integer quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_sales
        numeric discount_amount
        numeric net_sales
        numeric current_unit_cost
        numeric estimated_total_cost
        numeric estimated_gross_profit
        numeric completed_sales_amount
        boolean is_valid_quantity
        text data_quality_status
        timestamptz created_at
        timestamptz updated_at
    }

    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id FK
        text customer_key FK
        integer payment_date_key FK
        bigint customer_id
        date payment_day
        text payment_method
        text payment_status
        text transaction_ref
        numeric payment_amount
        numeric successful_payment_amount
        numeric reported_refund_amount
        integer payment_count
        integer successful_payment_count
        timestamptz paid_at
        timestamptz created_at
        timestamptz updated_at
    }

```

## Fact Table Grain

| Fact table | Grain |
|---|---|
| fact_orders | One row per customer order |
| fact_order_items | One row per individual order item |
| fact_payments | One row per payment attempt |

The primary sales fact is fact_order_items.

Separate order and payment fact tables prevent
double-counting when analysing transactions at
different levels of detail.

## Dimension Tables

| Dimension | Purpose |
|---|---|
| dim_customers | Customer analysis |
| dim_products | Product and category analysis |
| dim_addresses | Geographical analysis |
| dim_date | Time-based analysis |

## Design Decisions

### 1. Surrogate Keys

Customer, product and address dimensions use
deterministic MD5-generated surrogate keys.

The date dimension uses an integer calendar key
in YYYYMMDD format.

Original source identifiers are retained for
traceability.

### 2. Denormalisation

Product and category information are combined
into dim_products to simplify analytical queries.

### 3. Incremental Fact Model

fact_order_items uses dbt incremental
materialisation with order_item_id as its unique key.

The delete-and-insert strategy replaces changed
records and inserts new records.

### 4. Historical Data

Dimensions follow a Type 1 approach, reflecting
the latest available source attributes.

Historical dimension versions are not maintained.
Profit calculations use current product costs and
are therefore labelled as estimates.

### 5. Data Quality

Negative order quantities are preserved and flagged
for investigation.

Only completed orders with valid positive quantities
contribute to completed sales revenue.

### 6. Referential Integrity

Primary and foreign key labels in the ERD represent
logical warehouse relationships.

Uniqueness, mandatory keys and referential integrity
are validated using automated dbt tests.

Shipping address keys and payment date keys may be
null when the corresponding source values are absent.

## Materialisation Strategy

| Layer or model | Materialisation |
|---|---|
| Raw staging | PostgreSQL tables |
| dbt staging models | Views |
| Dimensions | Tables |
| fact_orders | Table |
| fact_order_items | Incremental |
| fact_payments | Table |
| customer_tiers | Seed table |

## Reference Data

The customer_tiers seed contains Gold, Silver
and Bronze classifications used in customer
lifetime value analysis.
