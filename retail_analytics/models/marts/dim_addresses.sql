
{{ config(materialized='table') }}

SELECT
    {{ dbt_utils.generate_surrogate_key(['address_id']) }} AS address_key,

    address_id,
    customer_id,
    address_type,
    address_line,
    city,
    state,
    country,
    postal_code,
    is_default,
    created_at,
    updated_at

FROM {{ ref('stg_addresses') }}
