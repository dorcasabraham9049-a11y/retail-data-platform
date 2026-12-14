
{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='delete+insert'
) }}

WITH transformed AS (

    SELECT
        oi.order_item_id,
        oi.order_id,

        c.customer_key,
        p.product_key,
        a.address_key AS shipping_address_key,
        d.date_key AS order_date_key,

        o.customer_id,
        oi.product_id,
        o.shipping_address_id,

        o.order_day,
        o.status AS order_status,

        oi.quantity,
        oi.unit_price,
        oi.discount_pct,

        oi.gross_sales,
        oi.discount_amount,
        oi.net_sales,

        p.cost_price AS current_unit_cost,

        CASE
            WHEN oi.is_valid_quantity
                AND p.cost_price IS NOT NULL
            THEN ROUND(oi.quantity * p.cost_price, 2)
            ELSE NULL
        END AS estimated_total_cost,

        CASE
            WHEN oi.is_valid_quantity
                AND p.cost_price IS NOT NULL
            THEN ROUND(
                oi.net_sales - (oi.quantity * p.cost_price),
                2
            )
            ELSE NULL
        END AS estimated_gross_profit,

        CASE
            WHEN oi.is_valid_quantity
                AND o.status = 'completed'
            THEN oi.net_sales
            ELSE 0
        END AS completed_sales_amount,

        oi.is_valid_quantity,
        oi.data_quality_status,

        oi.created_at,
        oi.updated_at

    FROM {{ ref('stg_order_items') }} AS oi

    LEFT JOIN {{ ref('stg_orders') }} AS o
        ON oi.order_id = o.order_id

    LEFT JOIN {{ ref('dim_customers') }} AS c
        ON o.customer_id = c.customer_id

    LEFT JOIN {{ ref('dim_products') }} AS p
        ON oi.product_id = p.product_id

    LEFT JOIN {{ ref('dim_addresses') }} AS a
        ON o.shipping_address_id = a.address_id

    LEFT JOIN {{ ref('dim_date') }} AS d
        ON o.order_day = d.full_date

)

SELECT *
FROM transformed

{% if is_incremental() %}

EXCEPT

SELECT *
FROM {{ this }}

{% endif %}
