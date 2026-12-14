
{{ config(materialized='table') }}

SELECT
    o.order_id,

    c.customer_key,
    a.address_key AS shipping_address_key,
    d.date_key AS order_date_key,

    o.customer_id,
    o.shipping_address_id,

    o.order_date,
    o.order_day,
    o.status AS order_status,
    o.total_amount AS order_amount,

    1 AS order_count,

    CASE
        WHEN o.status = 'completed' THEN 1
        ELSE 0
    END AS completed_order_count,

    CASE
        WHEN o.status = 'cancelled' THEN 1
        ELSE 0
    END AS cancelled_order_count,

    o.created_at,
    o.updated_at

FROM {{ ref('stg_orders') }} AS o

LEFT JOIN {{ ref('dim_customers') }} AS c
    ON o.customer_id = c.customer_id

LEFT JOIN {{ ref('dim_addresses') }} AS a
    ON o.shipping_address_id = a.address_id

LEFT JOIN {{ ref('dim_date') }} AS d
    ON o.order_day = d.full_date
