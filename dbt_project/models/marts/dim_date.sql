
WITH relevant_dates AS (

    SELECT order_day AS date_value
    FROM {{ ref('stg_orders') }}

    UNION ALL

    SELECT payment_day AS date_value
    FROM {{ ref('stg_payments') }}
    WHERE payment_day IS NOT NULL

    UNION ALL

    SELECT signup_date AS date_value
    FROM {{ ref('stg_customers') }}

),

date_bounds AS (

    SELECT
        DATE_TRUNC('year', MIN(date_value))::DATE AS start_date,

        (
            DATE_TRUNC('year', MAX(date_value))
            + INTERVAL '1 year'
            - INTERVAL '1 day'
        )::DATE AS end_date

    FROM relevant_dates

),

date_spine AS (

    SELECT
        GENERATE_SERIES(
            start_date,
            end_date,
            INTERVAL '1 day'
        )::DATE AS full_date

    FROM date_bounds

)

SELECT
    TO_CHAR(full_date, 'YYYYMMDD')::INTEGER AS date_key,
    full_date,

    EXTRACT(DAY FROM full_date)::INTEGER AS day_of_month,
    EXTRACT(ISODOW FROM full_date)::INTEGER AS day_of_week,
    TRIM(TO_CHAR(full_date, 'Day')) AS day_name,

    EXTRACT(WEEK FROM full_date)::INTEGER AS week_of_year,
    EXTRACT(ISOYEAR FROM full_date)::INTEGER AS iso_week_year,

    EXTRACT(MONTH FROM full_date)::INTEGER AS month_number,
    TRIM(TO_CHAR(full_date, 'Month')) AS month_name,

    EXTRACT(QUARTER FROM full_date)::INTEGER AS quarter,
    EXTRACT(YEAR FROM full_date)::INTEGER AS year,

    CASE
        WHEN EXTRACT(ISODOW FROM full_date) IN (6, 7)
            THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_spine
