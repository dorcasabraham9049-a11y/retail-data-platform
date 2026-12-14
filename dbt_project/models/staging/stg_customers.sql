
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'customers') }}

),

cleaned AS (

    SELECT
        customer_id,
        TRIM(first_name) AS first_name,
        TRIM(last_name) AS last_name,

        CONCAT_WS(
            ' ',
            TRIM(first_name),
            TRIM(last_name)
        ) AS full_name,

        LOWER(TRIM(email)) AS email,
        TRIM(phone) AS phone,
        signup_date,
        is_active,
        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
