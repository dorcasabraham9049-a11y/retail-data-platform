
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'order_items') }}

),

calculated AS (

    SELECT
        order_item_id,
        order_id,
        product_id,
        quantity,
        unit_price,
        discount_pct,

        ROUND(
            quantity * unit_price,
            2
        ) AS gross_sales,

        ROUND(
            quantity * unit_price * (discount_pct / 100.0),
            2
        ) AS discount_amount,

        CASE
            WHEN quantity IS NULL OR quantity <= 0
                THEN FALSE
            ELSE TRUE
        END AS is_valid_quantity,

        CASE
            WHEN quantity IS NULL
                THEN 'missing_quantity'
            WHEN quantity < 0
                THEN 'negative_quantity'
            WHEN quantity = 0
                THEN 'zero_quantity'
            ELSE 'valid'
        END AS data_quality_status,

        created_at,
        updated_at

    FROM source_data

),

cleaned AS (

    SELECT
        order_item_id,
        order_id,
        product_id,
        quantity,
        unit_price,
        discount_pct,
        gross_sales,
        discount_amount,

        ROUND(
            gross_sales - discount_amount,
            2
        ) AS net_sales,

        is_valid_quantity,
        data_quality_status,
        created_at,
        updated_at

    FROM calculated

)

SELECT *
FROM cleaned
