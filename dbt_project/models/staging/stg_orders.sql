
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'orders') }}

),

cleaned AS (

    SELECT
        order_id,
        customer_id,
        shipping_address_id,
        order_date,

        CAST(
            order_date AT TIME ZONE 'UTC' AS DATE
        ) AS order_day,

        EXTRACT(
            YEAR FROM order_date AT TIME ZONE 'UTC'
        )::INTEGER AS order_year,

        EXTRACT(
            MONTH FROM order_date AT TIME ZONE 'UTC'
        )::INTEGER AS order_month,

        CASE
            WHEN LOWER(TRIM(status)) = 'complete'
                THEN 'completed'
            ELSE LOWER(TRIM(status))
        END AS status,

        total_amount,
        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
