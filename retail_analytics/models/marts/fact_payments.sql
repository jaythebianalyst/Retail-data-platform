{{ config(materialized='table') }}

WITH payments AS (
    SELECT * FROM {{ ref('stg_payments') }}
),

orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
),

payment_details AS (
    SELECT
        p.payment_id,
        p.order_id,
        o.customer_id,
        p.payment_method,
        p.payment_status,
        p.amount,
        p.transaction_ref,
        p.paid_at,
        p.created_at,
        p.updated_at
    FROM payments p
    LEFT JOIN orders o
        ON p.order_id = o.order_id
)

SELECT
    p.payment_id,
    p.order_id,
    dc.customer_key,
    dd.date_key,
    p.payment_method,
    p.payment_status,
    p.amount,
    p.transaction_ref,
    p.paid_at,
    p.created_at,
    p.updated_at
FROM payment_details p
LEFT JOIN {{ ref('dim_customers') }} dc
    ON p.customer_id = dc.customer_id
LEFT JOIN {{ ref('dim_date') }} dd
    ON p.paid_at::date = dd.full_date