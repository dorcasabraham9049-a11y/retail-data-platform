
SELECT
    order_item_id,
    quantity,
    unit_price,
    discount_pct,
    gross_sales,
    discount_amount,
    net_sales

FROM {{ ref('stg_order_items') }}

WHERE
    gross_sales IS DISTINCT FROM
        ROUND(quantity * unit_price, 2)

    OR discount_amount IS DISTINCT FROM
        ROUND(
            quantity * unit_price * (discount_pct / 100.0),
            2
        )

    OR net_sales IS DISTINCT FROM
        ROUND(gross_sales - discount_amount, 2)
