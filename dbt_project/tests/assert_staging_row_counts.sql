
WITH reconciliation AS (

    SELECT
        'categories' AS table_name,
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'categories') }}) AS raw_count,
        (SELECT COUNT(*) FROM {{ ref('stg_categories') }}) AS transformed_count

    UNION ALL

    SELECT
        'customers',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'customers') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_customers') }})

    UNION ALL

    SELECT
        'addresses',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'addresses') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_addresses') }})

    UNION ALL

    SELECT
        'products',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'products') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_products') }})

    UNION ALL

    SELECT
        'orders',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'orders') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_orders') }})

    UNION ALL

    SELECT
        'order_items',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'order_items') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_order_items') }})

    UNION ALL

    SELECT
        'payments',
        (SELECT COUNT(*) FROM {{ source('retail_raw', 'payments') }}),
        (SELECT COUNT(*) FROM {{ ref('stg_payments') }})

)

SELECT
    table_name,
    raw_count,
    transformed_count,
    raw_count - transformed_count AS row_difference

FROM reconciliation

WHERE raw_count <> transformed_count
