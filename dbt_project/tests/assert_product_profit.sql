
SELECT
    product_id,
    product_name,
    unit_price,
    cost_price,
    unit_profit,
    profit_margin_pct

FROM {{ ref('stg_products') }}

WHERE
    unit_profit IS DISTINCT FROM
        ROUND(unit_price - cost_price, 2)

    OR profit_margin_pct IS DISTINCT FROM
        ROUND(
            ((unit_price - cost_price)
            / NULLIF(unit_price, 0)) * 100,
            2
        )
