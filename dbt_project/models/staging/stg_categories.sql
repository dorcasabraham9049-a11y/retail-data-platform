
WITH source_data AS (

    SELECT *
    FROM {{ source('retail_raw', 'categories') }}

),

cleaned AS (

    SELECT
        category_id,
        TRIM(category_name) AS category_name,
        TRIM(description) AS description,
        created_at,
        updated_at

    FROM source_data

)

SELECT *
FROM cleaned
