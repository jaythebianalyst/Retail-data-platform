
{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='delete+insert'
) }}

WITH order_items AS (

    SELECT *
    FROM {{ ref('stg_order_items') }}

    {% if is_incremental() %}
        WHERE updated_at >= (
            SELECT COALESCE(MAX(updated_at), '1900-01-01'::timestamp)
            FROM {{ this }}
        )
    {% endif %}

),

orders AS (

    SELECT *
    FROM {{ ref('stg_orders') }}

),

sales AS (

    SELECT
        oi.order_item_id,
        oi.order_id,
        oi.product_id,
        o.customer_id,
        o.shipping_address_id,
        o.order_date::date AS order_date,
        oi.quantity,
        oi.unit_price,
        oi.discount_pct,
        oi.updated_at,

        oi.quantity * oi.unit_price AS gross_sales,

        oi.quantity * oi.unit_price
            * (oi.discount_pct / 100.0) AS discount_amount,

        oi.quantity * oi.unit_price
            * (1 - oi.discount_pct / 100.0) AS net_sales,

        oi.quantity * COALESCE(p.cost_price, 0) AS total_cost,

        oi.quantity * oi.unit_price
            * (1 - oi.discount_pct / 100.0)
            - oi.quantity * COALESCE(p.cost_price, 0) AS profit

    FROM order_items oi

    INNER JOIN orders o
        ON oi.order_id = o.order_id

    LEFT JOIN {{ ref('stg_products') }} p
        ON oi.product_id = p.product_id

)

SELECT
    s.order_item_id,
    s.order_id,
    dc.customer_key,
    dp.product_key,
    dd.date_key,
    da.address_key,

    s.quantity,
    s.unit_price,
    s.discount_pct,
    s.gross_sales,
    s.discount_amount,
    s.net_sales,
    s.total_cost,
    s.profit,
    s.order_date,
    s.updated_at

FROM sales s

LEFT JOIN {{ ref('dim_customers') }} dc
    ON s.customer_id = dc.customer_id

LEFT JOIN {{ ref('dim_products') }} dp
    ON s.product_id = dp.product_id

LEFT JOIN {{ ref('dim_date') }} dd
    ON s.order_date = dd.full_date

LEFT JOIN {{ ref('dim_addresses') }} da
    ON s.shipping_address_id = da.address_id
