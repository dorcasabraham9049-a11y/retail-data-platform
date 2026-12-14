
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'payments') }}

),

cleaned AS (

    SELECT
        payment_id,
        order_id,
        LOWER(TRIM(payment_method)) AS payment_method,
        LOWER(TRIM(payment_status)) AS payment_status,
        amount,
        TRIM(transaction_ref) AS transaction_ref,
        paid_at,

        CAST(
            paid_at AT TIME ZONE 'UTC' AS DATE
        ) AS payment_day,

        EXTRACT(
            YEAR FROM paid_at AT TIME ZONE 'UTC'
        )::INTEGER AS payment_year,

        EXTRACT(
            MONTH FROM paid_at AT TIME ZONE 'UTC'
        )::INTEGER AS payment_month,

        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
