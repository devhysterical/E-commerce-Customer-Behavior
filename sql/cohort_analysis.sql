-- Cohort Analysis Query
-- Phân tích nhóm khách hàng theo tháng đầu tiên mua hàng

WITH customer_cohorts AS (
    SELECT 
        customer_id,
        DATE_TRUNC('month', MIN(invoice_date)) AS cohort_month
    FROM transactions
    GROUP BY customer_id
),

customer_activities AS (
    SELECT 
        t.customer_id,
        c.cohort_month,
        DATE_TRUNC('month', t.invoice_date) AS activity_month,
        -- Tính số tháng từ cohort_month đến activity_month
        EXTRACT(YEAR FROM AGE(DATE_TRUNC('month', t.invoice_date), c.cohort_month)) * 12 +
        EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', t.invoice_date), c.cohort_month)) AS period_number
    FROM transactions t
    JOIN customer_cohorts c ON t.customer_id = c.customer_id
    GROUP BY t.customer_id, c.cohort_month, DATE_TRUNC('month', t.invoice_date)
),

cohort_table AS (
    SELECT 
        cohort_month,
        period_number,
        COUNT(DISTINCT customer_id) AS customers
    FROM customer_activities
    GROUP BY cohort_month, period_number
    ORDER BY cohort_month, period_number
),

cohort_sizes AS (
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM customer_cohorts
    GROUP BY cohort_month
)

-- Cohort retention rates
SELECT 
    ct.cohort_month,
    cs.cohort_size,
    ct.period_number,
    ct.customers,
    ROUND(100.0 * ct.customers / cs.cohort_size, 2) AS retention_rate
FROM cohort_table ct
JOIN cohort_sizes cs ON ct.cohort_month = cs.cohort_month
ORDER BY ct.cohort_month, ct.period_number;

-- Cohort summary with monthly breakdown
SELECT 
    cohort_month,
    cohort_size,
    SUM(CASE WHEN period_number = 0 THEN customers END) AS month_0,
    SUM(CASE WHEN period_number = 1 THEN customers END) AS month_1,
    SUM(CASE WHEN period_number = 2 THEN customers END) AS month_2,
    SUM(CASE WHEN period_number = 3 THEN customers END) AS month_3,
    SUM(CASE WHEN period_number = 4 THEN customers END) AS month_4,
    SUM(CASE WHEN period_number = 5 THEN customers END) AS month_5,
    SUM(CASE WHEN period_number = 6 THEN customers END) AS month_6,
    SUM(CASE WHEN period_number = 7 THEN customers END) AS month_7,
    SUM(CASE WHEN period_number = 8 THEN customers END) AS month_8,
    SUM(CASE WHEN period_number = 9 THEN customers END) AS month_9,
    SUM(CASE WHEN period_number = 10 THEN customers END) AS month_10,
    SUM(CASE WHEN period_number = 11 THEN customers END) AS month_11,
    SUM(CASE WHEN period_number = 12 THEN customers END) AS month_12
FROM (
    SELECT 
        ct.cohort_month,
        cs.cohort_size,
        ct.period_number,
        ct.customers
    FROM cohort_table ct
    JOIN cohort_sizes cs ON ct.cohort_month = cs.cohort_month
) cohort_data
GROUP BY cohort_month, cohort_size
ORDER BY cohort_month;
