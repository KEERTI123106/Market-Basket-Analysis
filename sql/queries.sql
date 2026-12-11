-- QUERY 1: Revenue & Order Count by Product Category (JOIN + GROUP BY)
-- Oracle diff: Identical syntax.
SELECT
    p.category,
    COUNT(DISTINCT f.transaction_id) AS total_baskets,
    SUM(f.quantity) AS total_units_sold,
    ROUND(SUM(f.line_total_inr), 2) AS total_revenue_inr
FROM fact_basket_items f
JOIN dim_products p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue_inr DESC;

-- QUERY 2: Regional Performance Across Cities (JOIN + GROUP BY)
-- Oracle diff: Identical syntax.
SELECT
    c.city,
    COUNT(DISTINCT c.customer_id) AS active_customers,
    COUNT(DISTINCT f.transaction_id) AS total_transactions,
    ROUND(SUM(f.line_total_inr), 2) AS city_revenue_inr
FROM fact_basket_items f
JOIN dim_customers c ON f.customer_id = c.customer_id
GROUP BY c.city
ORDER BY city_revenue_inr DESC;

-- QUERY 3: Top 10 Frequently Purchased Products (JOIN + GROUP BY)
-- Oracle diff: Replace LIMIT 10 with FETCH FIRST 10 ROWS ONLY.
SELECT
    p.product_id,
    p.product_name,
    p.category,
    COUNT(DISTINCT f.transaction_id) AS basket_appearances,
    SUM(f.quantity) AS units_sold
FROM fact_basket_items f
JOIN dim_products p ON f.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY basket_appearances DESC
LIMIT 10;

-- QUERY 4: Basket Size Segmentation Using CASE Expression (CASE + GROUP BY)
-- Oracle diff: Identical syntax.
WITH basket_summary AS (
    SELECT
        transaction_id,
        COUNT(product_id) AS distinct_items,
        SUM(line_total_inr) AS basket_value
    FROM fact_basket_items
    GROUP BY transaction_id
)
SELECT
    CASE
        WHEN distinct_items = 1 THEN 'Single-Item Basket'
        WHEN distinct_items BETWEEN 2 AND 3 THEN 'Medium Basket (2-3 Items)'
        ELSE 'Large Bundle Basket (4+ Items)'
    END AS basket_segment,
    COUNT(*) AS transaction_count,
    ROUND(AVG(basket_value), 2) AS avg_basket_value_inr
FROM basket_summary
GROUP BY basket_segment
ORDER BY transaction_count DESC;

-- QUERY 5: Monthly Revenue Trend & Month-over-Month Growth Using LAG Window Function
-- Oracle diff: Replace SUBSTR(transaction_date, 1, 7) with TO_CHAR(transaction_date, 'YYYY-MM').
WITH monthly_sales AS (
    SELECT
        SUBSTR(transaction_date, 1, 7) AS sales_month,
        ROUND(SUM(line_total_inr), 2) AS monthly_revenue
    FROM fact_basket_items
    GROUP BY SUBSTR(transaction_date, 1, 7)
)
SELECT
    sales_month,
    monthly_revenue,
    LAG(monthly_revenue) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        (monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY sales_month)) * 100.0 /
        NULLIF(LAG(monthly_revenue) OVER (ORDER BY sales_month), 0),
        2
    ) AS mom_growth_pct
FROM monthly_sales
ORDER BY sales_month;

-- QUERY 6: Customer Loyalty Tier & Payment Method Breakdown (JOIN + GROUP BY)
-- Oracle diff: Identical syntax.
SELECT
    c.loyalty_tier,
    f.payment_method,
    COUNT(DISTINCT f.transaction_id) AS transactions,
    ROUND(SUM(f.line_total_inr), 2) AS revenue_inr
FROM fact_basket_items f
JOIN dim_customers c ON f.customer_id = c.customer_id
GROUP BY c.loyalty_tier, f.payment_method
ORDER BY c.loyalty_tier, revenue_inr DESC;

-- QUERY 7: Top Co-Occurring Product Pairs (Self-JOIN for Market Basket Affinity)
-- Oracle diff: Replace LIMIT 15 with FETCH FIRST 15 ROWS ONLY.
SELECT
    p1.product_name AS product_a,
    p2.product_name AS product_b,
    COUNT(*) AS pair_count
FROM fact_basket_items a
JOIN fact_basket_items b
    ON a.transaction_id = b.transaction_id AND a.product_id < b.product_id
JOIN dim_products p1 ON a.product_id = p1.product_id
JOIN dim_products p2 ON b.product_id = p2.product_id
GROUP BY p1.product_name, p2.product_name
ORDER BY pair_count DESC
LIMIT 15;