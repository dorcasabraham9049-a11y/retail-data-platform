
SELECT
    'products' AS source_model,
    product_id AS record_id,
    'Invalid selling price' AS validation_issue,
    unit_price AS invalid_value

FROM {{ ref('stg_products') }}

WHERE unit_price IS NULL
   OR unit_price < 0

UNION ALL

SELECT
    'products' AS source_model,
    product_id AS record_id,
    'Invalid cost price' AS validation_issue,
    cost_price AS invalid_value

FROM {{ ref('stg_products') }}

WHERE cost_price < 0

UNION ALL

SELECT
    'order_items' AS source_model,
    order_item_id AS record_id,
    'Invalid order item price' AS validation_issue,
    unit_price AS invalid_value

FROM {{ ref('stg_order_items') }}

WHERE unit_price IS NULL
   OR unit_price < 0

UNION ALL

SELECT
    'order_items' AS source_model,
    order_item_id AS record_id,
    'Invalid discount percentage' AS validation_issue,
    discount_pct AS invalid_value

FROM {{ ref('stg_order_items') }}

WHERE discount_pct IS NULL
   OR discount_pct < 0
   OR discount_pct > 100
