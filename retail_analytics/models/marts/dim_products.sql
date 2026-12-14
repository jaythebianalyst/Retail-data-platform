
{{ config(materialized='table') }}

WITH products AS (

    SELECT *
    FROM {{ ref('stg_products') }}

),

categories AS (

    SELECT *
    FROM {{ ref('stg_categories') }}

)

SELECT
    {{ dbt_utils.generate_surrogate_key(['p.product_id']) }} AS product_key,

    p.product_id,
    p.sku,
    p.product_name,
    p.category_id,
    c.category_name,
    c.description AS category_description,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.created_at,
    p.updated_at

FROM products p

LEFT JOIN categories c
    ON p.category_id = c.category_id
