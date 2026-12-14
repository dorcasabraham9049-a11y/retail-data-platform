{{ config(materialized='table') }}

SELECT
    p.payment_id,
    p.order_id,

    c.customer_key,
    d.date_key AS payment_date_key,

    o.customer_id,

    p.payment_day,
    p.payment_method,
    p.payment_status,
    p.transaction_ref,

    p.amount AS payment_amount,

    CASE
        WHEN p.payment_status = 'successful'
        THEN p.amount
        ELSE 0
    END AS successful_payment_amount,

    CASE
        WHEN p.payment_status = 'refunded'
        THEN p.amount
        ELSE 0
    END AS reported_refund_amount,

    1 AS payment_count,

    CASE
        WHEN p.payment_status = 'successful'
        THEN 1
        ELSE 0
    END AS successful_payment_count,

    p.paid_at,
    p.created_at,
    p.updated_at

FROM {{ ref('stg_payments') }} AS p

LEFT JOIN {{ ref('stg_orders') }} AS o
    ON p.order_id = o.order_id

LEFT JOIN {{ ref('dim_customers') }} AS c
    ON o.customer_id = c.customer_id

LEFT JOIN {{ ref('dim_date') }} AS d
    ON p.payment_day = d.full_date
