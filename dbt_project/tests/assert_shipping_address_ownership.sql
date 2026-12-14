
SELECT
    o.order_id,
    o.customer_id AS order_customer_id,
    o.shipping_address_id,
    a.customer_id AS address_customer_id

FROM {{ ref('stg_orders') }} AS o

LEFT JOIN {{ ref('stg_addresses') }} AS a
    ON o.shipping_address_id = a.address_id

WHERE o.shipping_address_id IS NOT NULL
    AND (
        a.address_id IS NULL
        OR o.customer_id IS DISTINCT FROM a.customer_id
    )
