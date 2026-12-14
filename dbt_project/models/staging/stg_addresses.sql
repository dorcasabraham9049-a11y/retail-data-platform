
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'addresses') }}

),

cleaned AS (

    SELECT
        address_id,
        customer_id,
        LOWER(TRIM(address_type)) AS address_type,
        TRIM(address_line) AS address_line,
        TRIM(city) AS city,
        TRIM(state) AS state,
        TRIM(country) AS country,
        TRIM(postal_code) AS postal_code,
        is_default,
        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
