
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'products') }}

),

cleaned AS (

    SELECT
        product_id,
        category_id,
        TRIM(sku) AS sku,
        TRIM(product_name) AS product_name,
        unit_price,
        cost_price,

        ROUND(
            unit_price - cost_price,
            2
        ) AS unit_profit,

        ROUND(
            ((unit_price - cost_price)
            / NULLIF(unit_price, 0)) * 100,
            2
        ) AS profit_margin_pct,

        is_active,
        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
