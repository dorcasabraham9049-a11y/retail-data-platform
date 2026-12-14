
-- WAREHOUSE DATA INTEGRITY CHECKS
-- Database: retail_dw
-- Schema: staging

-- 1. Addresses to Customers
SELECT
    'Addresses to Customers' AS relationship,
    COUNT(*) AS unmatched_records
FROM staging.addresses a
LEFT JOIN staging.customers c
    ON a.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL

-- 2. Products to Categories
SELECT
    'Products to Categories',
    COUNT(*)
FROM staging.products p
LEFT JOIN staging.categories c
    ON p.category_id = c.category_id
WHERE c.category_id IS NULL

UNION ALL

-- 3. Orders to Customers
SELECT
    'Orders to Customers',
    COUNT(*)
FROM staging.orders o
LEFT JOIN staging.customers c
    ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL

UNION ALL

-- 4. Orders to Shipping Addresses
SELECT
    'Orders to Shipping Addresses',
    COUNT(*)
FROM staging.orders o
LEFT JOIN staging.addresses a
    ON o.shipping_address_id = a.address_id
WHERE o.shipping_address_id IS NOT NULL
    AND a.address_id IS NULL

UNION ALL

-- 5. Order Items to Orders
SELECT
    'Order Items to Orders',
    COUNT(*)
FROM staging.order_items oi
LEFT JOIN staging.orders o
    ON oi.order_id = o.order_id
WHERE o.order_id IS NULL

UNION ALL

-- 6. Order Items to Products
SELECT
    'Order Items to Products',
    COUNT(*)
FROM staging.order_items oi
LEFT JOIN staging.products p
    ON oi.product_id = p.product_id
WHERE p.product_id IS NULL

UNION ALL

-- 7. Payments to Orders
SELECT
    'Payments to Orders',
    COUNT(*)
FROM staging.payments p
LEFT JOIN staging.orders o
    ON p.order_id = o.order_id
WHERE o.order_id IS NULL;
