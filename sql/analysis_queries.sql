/*
BUSINESS QUESTION 1:
How does monthly revenue change compared with the previous month?

Revenue definition:
Revenue is calculated from net sales of orders with
complete, completed, or shipped status.

Note:
January and December 2026 are partial months.
*/

WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', o.order_date)::date AS sales_month,
        SUM(f.net_sales)::numeric AS total_revenue
    FROM analytics.stg_orders o
    INNER JOIN analytics.fact_order_items f
        ON o.order_id = f.order_id
    WHERE LOWER(TRIM(o.status)) IN ('complete', 'completed', 'shipped')
    GROUP BY DATE_TRUNC('month', o.order_date)
),

revenue_comparison AS (
    SELECT
        sales_month,
        total_revenue,
        LAG(total_revenue) OVER (
            ORDER BY sales_month
        ) AS previous_month_revenue
    FROM monthly_revenue
)

SELECT
    TO_CHAR(sales_month, 'Mon YYYY') AS sales_month,
    ROUND(total_revenue, 2) AS total_revenue,
    ROUND(previous_month_revenue, 2) AS previous_month_revenue,
    ROUND(total_revenue - previous_month_revenue, 2) AS revenue_difference,
    CASE
        WHEN previous_month_revenue IS NULL
          OR previous_month_revenue = 0 THEN NULL
        ELSE ROUND(
            ((total_revenue - previous_month_revenue)
            / previous_month_revenue) * 100,
            2
        )
    END AS percentage_change
FROM revenue_comparison
ORDER BY sales_month;

/*
BUSINESS INTERPRETATION:

October recorded the highest monthly revenue of 8,324,355.
February experienced the highest percentage increase at 910.01%,
while December recorded the largest decline at 97.05%.

Revenue generally increased between May and October before
declining in November and December.

January and December are partial reporting months, so their
figures should be interpreted with caution.
*/



/*
BUSINESS QUESTION 2:
What are the top 5 products by revenue within each category?

Ranking method:
RANK() window function, partitioned by product category.
Revenue is calculated using net sales after discounts.
*/

WITH product_revenue AS (
    SELECT
        dp.category_name,
        dp.product_id,
        dp.product_name,
        SUM(f.quantity) AS units_sold,
        SUM(f.net_sales)::numeric AS total_revenue
    FROM analytics.fact_order_items f
    INNER JOIN analytics.dim_products dp
        ON f.product_key = dp.product_key
    GROUP BY
        dp.category_name,
        dp.product_id,
        dp.product_name
),

ranked_products AS (
    SELECT
        category_name,
        product_id,
        product_name,
        units_sold,
        total_revenue,
        RANK() OVER (
            PARTITION BY category_name
            ORDER BY total_revenue DESC
        ) AS product_rank
    FROM product_revenue
)

SELECT
    category_name,
    product_name,
    units_sold,
    ROUND(total_revenue, 2) AS total_revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;


/*
BUSINESS INTERPRETATION:

The Smart Watch generated the highest revenue among all
products, contributing 4,922,750.

The Blender led Home & Kitchen with 4,116,000,
while the Electric Shaver led Beauty & Personal Care
with 2,112,075.

These results help identify high-performing products
within each category for inventory and sales planning.
*/


-- QUESTION 3: CUSTOMER LIFETIME VALUE AND SEGMENTATION

WITH customer_spending AS (
    SELECT
        dc.customer_id,
        dc.first_name,
        dc.last_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COALESCE(SUM(f.net_sales), 0)::numeric AS lifetime_value
    FROM analytics.dim_customers dc
    LEFT JOIN analytics.stg_orders o
        ON dc.customer_id = o.customer_id
        AND LOWER(TRIM(o.status)) IN ('complete', 'completed', 'shipped')
    LEFT JOIN analytics.fact_order_items f
        ON o.order_id = f.order_id
    GROUP BY
        dc.customer_id,
        dc.first_name,
        dc.last_name
),

ranked_customers AS (
    SELECT
        *,
        NTILE(3) OVER (
            ORDER BY lifetime_value DESC, customer_id
        ) AS spending_tier
    FROM customer_spending
)

SELECT
    customer_id,
    first_name,
    last_name,
    total_orders,
    ROUND(lifetime_value, 2) AS lifetime_value,
    CASE spending_tier
        WHEN 1 THEN 'Gold'
        WHEN 2 THEN 'Silver'
        WHEN 3 THEN 'Bronze'
    END AS customer_tier
FROM ranked_customers
ORDER BY lifetime_value DESC;


-- BUSINESS INTERPRETATION:
--
-- The analysis evaluated all 310 customers based on their
-- lifetime spending from completed and shipped orders.
--
-- Customers were segmented into three groups using NTILE(3):
--
-- Gold: 104 customers, with lifetime spending from
--       ₦206,405 to ₦622,750.
--
-- Silver: 103 customers, with lifetime spending from
--         ₦106,500 to ₦205,850.
--
-- Bronze: 103 customers, with lifetime spending from
--         ₦0 to ₦105,750.
--
-- The highest-value customer recorded ₦622,750 across
-- 8 orders. Six customers had no qualifying purchases.
--
-- BUSINESS RECOMMENDATION:
-- Prioritize retention campaigns and exclusive offers for
-- Gold customers, encourage repeat purchases among Silver
-- customers, and develop targeted engagement campaigns
-- to improve purchasing activity among Bronze customers.


-- QUESTION 4: PAYMENT SUCCESS RATE BY PAYMENT METHOD
SELECT
    payment_method,
    payment_category,
    COUNT(*) AS total_attempts,

    COUNT(*) FILTER (
        WHERE LOWER(TRIM(payment_status)) = 'successful'
    ) AS successful_payments,

    COUNT(*) FILTER (
        WHERE LOWER(TRIM(payment_status)) = 'failed'
    ) AS failed_payments,

    COUNT(*) FILTER (
        WHERE LOWER(TRIM(payment_status)) = 'pending'
    ) AS pending_payments,

    COUNT(*) FILTER (
        WHERE LOWER(TRIM(payment_status)) = 'refunded'
    ) AS refunded_payments,

    ROUND(
        COUNT(*) FILTER (
            WHERE LOWER(TRIM(payment_status)) = 'successful'
        ) * 100.0 / COUNT(*),
        2
    ) AS success_rate_percentage

FROM analytics.fact_payments
GROUP BY
    payment_method,
    payment_category
ORDER BY success_rate_percentage DESC;


-- BUSINESS INTERPRETATION:
--
-- The analysis evaluated 1,583 payment attempts across
-- five payment methods.
--
-- Pay on delivery recorded the highest success rate
-- at 79.55%, followed closely by bank transfer at 79.37%.
--
-- Bank transfer recorded the highest number of successful
-- payments, with 277 successful transactions.
--
-- Card payments had the lowest success rate at 75.26%,
-- indicating an opportunity to investigate payment failures.
--
-- BUSINESS RECOMMENDATION:
-- The business should investigate the causes of unsuccessful
-- card transactions, improve payment reliability, and continue
-- monitoring the performance of all payment methods.
--
-- Note: Success rate is calculated using successful payment
-- attempts divided by total payment attempts. Refunded,
-- pending and failed transactions are not counted as successful.


-- QUESTION 5: NEW VS RETURNING CUSTOMERS EACH MONTH
-- =====================================================

-- SQL Query

WITH qualifying_orders AS (
    SELECT
        o.order_id,
        o.customer_id,
        o.order_date::date AS order_date
    FROM analytics.stg_orders o
    WHERE LOWER(TRIM(o.status)) IN ('complete', 'completed', 'shipped')
),

first_purchase AS (
    SELECT
        customer_id,
        MIN(order_date) AS first_purchase_date
    FROM qualifying_orders
    GROUP BY customer_id
),

monthly_customer_activity AS (
    SELECT DISTINCT
        DATE_TRUNC('month', qo.order_date)::date AS month_start,
        qo.customer_id,
        fp.first_purchase_date
    FROM qualifying_orders qo
    INNER JOIN first_purchase fp
        ON qo.customer_id = fp.customer_id
),

monthly_summary AS (
    SELECT
        month_start,

        COUNT(*) FILTER (
            WHERE DATE_TRUNC('month', first_purchase_date)::date = month_start
        ) AS new_customers,

        COUNT(*) FILTER (
            WHERE DATE_TRUNC('month', first_purchase_date)::date < month_start
        ) AS returning_customers,

        COUNT(*) AS total_active_customers

    FROM monthly_customer_activity
    GROUP BY month_start
)

SELECT
    TO_CHAR(month_start, 'Mon YYYY') AS sales_month,
    new_customers,
    returning_customers,
    total_active_customers
FROM monthly_summary
ORDER BY month_start;


-- BUSINESS INTERPRETATION:
--
-- The analysis tracked monthly customer acquisition and
-- retention based on customers' first qualifying purchase.
--
-- February recorded the highest number of new customers,
-- with 49 new customers.
--
-- October recorded the highest customer activity, with
-- 104 active customers, including 84 returning customers.
--
-- From May through November, returning customers
-- consistently outnumbered new customers.
--
-- December recorded only 5 active customers because
-- the available dataset ends on December 13, 2026.
--
-- BUSINESS RECOMMENDATION:
-- Strengthen customer retention through loyalty rewards,
-- personalized offers and repeat-purchase campaigns.
-- Continue acquisition campaigns to attract new buyers.