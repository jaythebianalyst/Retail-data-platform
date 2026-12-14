
{{ config(materialized='table') }}

WITH date_range AS (

    SELECT
        MIN(order_date)::date AS start_date,
        MAX(order_date)::date AS end_date
    FROM {{ ref('stg_orders') }}

),

calendar AS (

    SELECT
        generate_series(
            start_date,
            end_date,
            INTERVAL '1 day'
        )::date AS full_date
    FROM date_range

)

SELECT
    TO_CHAR(full_date, 'YYYYMMDD')::integer AS date_key,
    full_date,
    EXTRACT(DAY FROM full_date)::integer AS day,
    EXTRACT(MONTH FROM full_date)::integer AS month,
    TO_CHAR(full_date, 'Month') AS month_name,
    EXTRACT(QUARTER FROM full_date)::integer AS quarter,
    EXTRACT(YEAR FROM full_date)::integer AS year,
    TO_CHAR(full_date, 'Day') AS day_name,
    EXTRACT(ISODOW FROM full_date)::integer AS day_of_week,
    CASE
        WHEN EXTRACT(ISODOW FROM full_date) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM calendar
