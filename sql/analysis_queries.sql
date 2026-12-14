-- Question 1:
-- What is the monthly revenue, and how does
-- it compare with the previous month?

WITH month_bounds AS (
    SELECT
        DATE_TRUNC('month', MIN(order_day))::DATE AS first_month,
        DATE_TRUNC('month', MAX(order_day))::DATE AS last_month
    FROM analytics.fact_orders
),

calendar_months AS (
    SELECT DISTINCT
        DATE_TRUNC('month', d.full_date)::DATE AS revenue_month
    FROM analytics.dim_date AS d
    CROSS JOIN month_bounds AS b
    WHERE d.full_date >= b.first_month
      AND d.full_date < b.last_month + INTERVAL '1 month'
),

monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_day)::DATE AS revenue_month,
        SUM(completed_sales_amount) AS revenue
    FROM analytics.fact_order_items
    GROUP BY 1
),

monthly_totals AS (
    SELECT
        c.revenue_month,
        COALESCE(m.revenue, 0) AS revenue
    FROM calendar_months AS c
    LEFT JOIN monthly_revenue AS m
        ON c.revenue_month = m.revenue_month
),

comparison AS (
    SELECT
        revenue_month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY revenue_month
        ) AS previous_month_revenue
    FROM monthly_totals
)

SELECT
    revenue_month,
    ROUND(revenue, 2) AS monthly_revenue,
    ROUND(previous_month_revenue, 2) AS previous_month_revenue,

    ROUND(
        revenue - previous_month_revenue,
        2
    ) AS revenue_difference,

    ROUND(
        100.0 * (revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0),
        2
    ) AS growth_percentage

FROM comparison
ORDER BY revenue_month;
FROM comparison
ORDER BY revenue_month;

-- Interpretation:
-- Monthly revenue increased from 285475 in January
-- to 6389135 in September 2026, with the highest
-- visible monthly growth of 697.57% in February.
-- Despite declines in March and May, the overall
-- revenue trend was upward.
-- Question 2:
-- What are the top five products by revenue
-- within each category?

WITH product_revenue AS (
    SELECT
        p.category_name,
        p.product_key,
        p.product_name,
        SUM(f.completed_sales_amount) AS revenue

    FROM analytics.fact_order_items AS f

    JOIN analytics.dim_products AS p
        ON f.product_key = p.product_key

    WHERE f.order_status = 'completed'
      AND f.is_valid_quantity = TRUE

    GROUP BY
        p.category_name,
        p.product_key,
        p.product_name
),

ranked_products AS (
    SELECT
        category_name,
        product_name,
        revenue,

        DENSE_RANK() OVER (
            PARTITION BY category_name
            ORDER BY revenue DESC
        ) AS product_rank

    FROM product_revenue
)

SELECT
    category_name,
    product_name,
    ROUND(revenue, 2) AS revenue,
    product_rank

FROM ranked_products

WHERE product_rank <= 5

ORDER BY category_name, product_rank, product_name;
ORDER BY category_name, product_rank, product_name;

-- Interpretation:
-- Perfume Spray ranked first in Beauty and Personal Care
-- with revenue of 1392000, while Paperback Novel led
-- Books and Stationery with revenue of 431000.
-- Product ranking helps identify high-performing products
-- and supports inventory and marketing decisions.
-- Question 3:
-- What is each customer's lifetime value,
-- and which tier are they in?

WITH customer_value AS (
    SELECT
        c.customer_key,
        c.customer_id,
        c.full_name,

        COUNT(
            DISTINCT CASE
                WHEN f.order_status = 'completed'
                     AND f.is_valid_quantity
                THEN f.order_id
            END
        ) AS completed_orders,

        COALESCE(
            SUM(f.completed_sales_amount),
            0
        ) AS lifetime_value

    FROM analytics.dim_customers AS c

    LEFT JOIN analytics.fact_order_items AS f
        ON c.customer_key = f.customer_key

    GROUP BY
        c.customer_key,
        c.customer_id,
        c.full_name
),

customer_ranking AS (
    SELECT
        *,

        NTILE(3) OVER (
            ORDER BY lifetime_value, customer_id
        ) AS tier_id

    FROM customer_value
)

SELECT
    c.customer_id,
    c.full_name,
    c.completed_orders,
    ROUND(c.lifetime_value, 2) AS lifetime_value,
    t.tier_name,
    t.tier_description

FROM customer_ranking AS c

JOIN analytics.customer_tiers AS t
    ON c.tier_id = t.tier_id

ORDER BY c.lifetime_value DESC, c.customer_id;
ORDER BY c.lifetime_value DESC, c.customer_id;

-- Interpretation:
-- Halima Salami recorded the highest customer lifetime
-- value of 622750 across eight completed orders.
-- Customer segmentation into Gold, Silver and Bronze
-- tiers supports targeted marketing, customer retention
-- and loyalty programmes.
-- Question 4:
-- What is the payment success rate
-- by payment method?

SELECT
    payment_method,

    COUNT(*) AS total_payment_attempts,

    SUM(
        CASE
            WHEN payment_status = 'successful'
            THEN 1
            ELSE 0
        END
    ) AS successful_payments,

    SUM(
        CASE
            WHEN payment_status = 'failed'
            THEN 1
            ELSE 0
        END
    ) AS failed_payments,

    SUM(
        CASE
            WHEN payment_status = 'pending'
            THEN 1
            ELSE 0
        END
    ) AS pending_payments,

    SUM(
        CASE
            WHEN payment_status = 'refunded'
            THEN 1
            ELSE 0
        END
    ) AS refunded_payments,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN payment_status = 'successful'
                THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_pct

FROM analytics.fact_payments

GROUP BY payment_method

ORDER BY success_rate_pct DESC;
ORDER BY success_rate_pct DESC;

-- Interpretation:
-- Pay on delivery recorded the highest payment success
-- rate at 79.55%, followed by bank transfer at 79.37%.
-- Card payments recorded the lowest success rate at
-- 75.26%, suggesting an area for further investigation.
-- The overall payment success rate was 77.19%.
-- Question 5:
-- How many customers are new versus
-- returning each month?

WITH first_purchase AS (
    SELECT
        customer_key,

        DATE_TRUNC(
            'month',
            MIN(order_day)
        )::DATE AS first_purchase_month

    FROM analytics.fact_orders

    WHERE order_status = 'completed'

    GROUP BY customer_key
),

monthly_customers AS (
    SELECT DISTINCT
        customer_key,

        DATE_TRUNC(
            'month',
            order_day
        )::DATE AS purchase_month

    FROM analytics.fact_orders

    WHERE order_status = 'completed'
)

SELECT
    m.purchase_month,

    COUNT(*) AS total_customers,

    COUNT(
        CASE
            WHEN m.purchase_month = f.first_purchase_month
            THEN 1
        END
    ) AS new_customers,

    COUNT(
        CASE
            WHEN m.purchase_month > f.first_purchase_month
            THEN 1
        END
    ) AS returning_customers

FROM monthly_customers AS m

JOIN first_purchase AS f
    ON m.customer_key = f.customer_key

GROUP BY m.purchase_month

ORDER BY m.purchase_month;
-- Interpretation:
-- Returning customers began to exceed new customers
-- in June 2026 and accounted for 75.86% of purchasing
-- customers in September, indicating increasing
-- repeat purchasing behaviour.