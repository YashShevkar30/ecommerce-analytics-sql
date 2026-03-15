-- ============================================
-- ADVANCED ANALYTICS QUERIES
-- Demonstrates: CTEs, Window Functions, ROLLUP,
-- Cohort Analysis, RFM Segmentation
-- ============================================

-- 1. REVENUE TREND WITH RUNNING TOTAL (Window Function)
SELECT
    DATE_TRUNC('month', o.order_date) AS month,
    COUNT(DISTINCT o.order_id) AS orders,
    SUM(o.total_amount) AS monthly_revenue,
    SUM(SUM(o.total_amount)) OVER (ORDER BY DATE_TRUNC('month', o.order_date)) AS cumulative_revenue,
    LAG(SUM(o.total_amount)) OVER (ORDER BY DATE_TRUNC('month', o.order_date)) AS prev_month_revenue,
    ROUND(
        (SUM(o.total_amount) - LAG(SUM(o.total_amount)) OVER (ORDER BY DATE_TRUNC('month', o.order_date)))
        / NULLIF(LAG(SUM(o.total_amount)) OVER (ORDER BY DATE_TRUNC('month', o.order_date)), 0) * 100, 2
    ) AS mom_growth_pct
FROM fact_orders o
GROUP BY 1
ORDER BY 1;

-- 2. RFM SEGMENTATION (CTE + Window Functions)
WITH rfm AS (
    SELECT
        c.customer_id,
        c.customer_name,
        c.segment,
        MAX(o.order_date) AS last_order_date,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(o.total_amount) AS monetary,
        CURRENT_DATE - MAX(o.order_date) AS recency_days
    FROM dim_customers c
    JOIN fact_orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.customer_name, c.segment
),
rfm_scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency) AS f_score,
        NTILE(5) OVER (ORDER BY monetary) AS m_score
    FROM rfm
)
SELECT *,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 THEN 'Lost'
        ELSE 'Potential Loyalists'
    END AS customer_segment
FROM rfm_scored
ORDER BY monetary DESC;

-- 3. COHORT RETENTION ANALYSIS
WITH first_purchase AS (
    SELECT customer_id,
           DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM fact_orders
    GROUP BY customer_id
),
monthly_activity AS (
    SELECT
        fp.cohort_month,
        DATE_TRUNC('month', o.order_date) AS activity_month,
        COUNT(DISTINCT o.customer_id) AS active_customers
    FROM fact_orders o
    JOIN first_purchase fp ON o.customer_id = fp.customer_id
    GROUP BY 1, 2
),
cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_customers
    FROM first_purchase
    GROUP BY 1
)
SELECT
    ma.cohort_month,
    EXTRACT(MONTH FROM AGE(ma.activity_month, ma.cohort_month)) AS months_since_first,
    cs.cohort_customers,
    ma.active_customers,
    ROUND(ma.active_customers::NUMERIC / cs.cohort_customers * 100, 1) AS retention_pct
FROM monthly_activity ma
JOIN cohort_size cs ON ma.cohort_month = cs.cohort_month
ORDER BY 1, 2;

-- 4. PRODUCT AFFINITY / MARKET BASKET (Self-Join)
SELECT
    p1.product_name AS product_a,
    p2.product_name AS product_b,
    COUNT(*) AS co_purchase_count,
    ROUND(COUNT(*)::NUMERIC / (SELECT COUNT(DISTINCT order_id) FROM fact_orders) * 100, 2) AS support_pct
FROM fact_order_items i1
JOIN fact_order_items i2 ON i1.order_id = i2.order_id AND i1.product_id < i2.product_id
JOIN dim_products p1 ON i1.product_id = p1.product_id
JOIN dim_products p2 ON i2.product_id = p2.product_id
GROUP BY p1.product_name, p2.product_name
HAVING COUNT(*) > 5
ORDER BY co_purchase_count DESC
LIMIT 20;

-- 5. CATEGORY PERFORMANCE WITH ROLLUP
SELECT
    COALESCE(p.category, 'ALL CATEGORIES') AS category,
    COALESCE(p.sub_category, 'ALL SUB-CATEGORIES') AS sub_category,
    COUNT(DISTINCT oi.order_id) AS orders,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.line_total), 2) AS revenue,
    ROUND(SUM(oi.profit), 2) AS profit,
    ROUND(SUM(oi.profit) / NULLIF(SUM(oi.line_total), 0) * 100, 1) AS margin_pct
FROM fact_order_items oi
JOIN dim_products p ON oi.product_id = p.product_id
GROUP BY ROLLUP(p.category, p.sub_category)
ORDER BY category NULLS LAST, revenue DESC;

-- 6. MOVING AVERAGES AND ANOMALY DETECTION
WITH daily_metrics AS (
    SELECT
        order_date,
        SUM(total_amount) AS daily_revenue,
        COUNT(*) AS daily_orders
    FROM fact_orders
    GROUP BY order_date
)
SELECT
    order_date,
    daily_revenue,
    ROUND(AVG(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS ma_7d,
    ROUND(AVG(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 2) AS ma_30d,
    ROUND(STDDEV(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 2) AS std_30d,
    CASE
        WHEN daily_revenue > AVG(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW)
            + 2 * STDDEV(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW)
        THEN 'SPIKE'
        WHEN daily_revenue < AVG(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW)
            - 2 * STDDEV(daily_revenue) OVER (ORDER BY order_date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW)
        THEN 'DIP'
        ELSE 'NORMAL'
    END AS anomaly_flag
FROM daily_metrics
ORDER BY order_date;
