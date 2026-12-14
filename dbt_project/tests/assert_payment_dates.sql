
SELECT
    payment_id,
    paid_at,
    payment_day,
    payment_year,
    payment_month

FROM {{ ref('stg_payments') }}

WHERE
    payment_day IS DISTINCT FROM
        CAST(paid_at AT TIME ZONE 'UTC' AS DATE)

    OR payment_year IS DISTINCT FROM
        EXTRACT(YEAR FROM paid_at AT TIME ZONE 'UTC')::INTEGER

    OR payment_month IS DISTINCT FROM
        EXTRACT(MONTH FROM paid_at AT TIME ZONE 'UTC')::INTEGER
