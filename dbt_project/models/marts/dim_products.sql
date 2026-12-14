
SELECT
    MD5('product:' || p.product_id::TEXT) AS product_key,
    p.product_id,
    p.category_id,
    p.sku,
    p.product_name,
    c.category_name,
    c.description AS category_description,
    p.unit_price,
    p.cost_price,
    p.unit_profit,
    p.profit_margin_pct,
    p.is_active

FROM {{ ref('stg_products') }} AS p

LEFT JOIN {{ ref('stg_categories') }} AS c
    ON p.category_id = c.category_id
