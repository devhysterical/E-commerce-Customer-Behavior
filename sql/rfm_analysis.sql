-- RFM Analysis Query
-- R: Recency (days since last purchase)
-- F: Frequency (number of transactions)
-- M: Monetary (total amount spent)

WITH customer_rfm AS (
    SELECT 
        customer_id,
        -- Recency: Days since last purchase
        (CURRENT_DATE - MAX(invoice_date::date)) AS recency_days,
        
        -- Frequency: Number of unique invoices
        COUNT(DISTINCT invoice_no) AS frequency,
        
        -- Monetary: Total amount spent
        SUM(total_amount) AS monetary
    FROM transactions
    WHERE invoice_date >= CURRENT_DATE - INTERVAL '365 days'  -- Last 1 year
    GROUP BY customer_id
),

rfm_scores AS (
    SELECT 
        customer_id,
        recency_days,
        frequency,
        monetary,
        
        -- RFM Scores (1-5 scale, 5 is best)
        NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS monetary_score
    FROM customer_rfm
),

rfm_segments AS (
    SELECT 
        *,
        (recency_score || frequency_score || monetary_score) AS rfm_score,
        
        -- Customer Segmentation
        CASE 
            WHEN recency_score >= 4 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Champions'
            WHEN recency_score >= 3 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Loyal Customers'
            WHEN recency_score >= 4 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'Potential Loyalists'
            WHEN recency_score >= 4 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'New Customers'
            WHEN recency_score >= 3 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'Promising'
            WHEN recency_score <= 2 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'Need Attention'
            WHEN recency_score <= 2 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'About to Sleep'
            WHEN recency_score <= 2 AND frequency_score <= 2 AND monetary_score >= 3 THEN 'At Risk'
            WHEN recency_score <= 1 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Cannot Lose Them'
            WHEN recency_score <= 1 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'Hibernating'
            ELSE 'Others'
        END AS customer_segment
    FROM rfm_scores
)

SELECT 
    customer_id,
    recency_days,
    frequency,
    monetary,
    recency_score,
    frequency_score,
    monetary_score,
    rfm_score,
    customer_segment
FROM rfm_segments
ORDER BY monetary DESC;

-- RFM Segment Summary
SELECT 
    customer_segment,
    COUNT(*) as customer_count,
    ROUND(AVG(recency_days), 2) as avg_recency,
    ROUND(AVG(frequency), 2) as avg_frequency,
    ROUND(AVG(monetary), 2) as avg_monetary,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) as percentage
FROM (
    WITH customer_rfm AS (
        SELECT 
            customer_id,
            (CURRENT_DATE - MAX(invoice_date::date)) AS recency_days,
            COUNT(DISTINCT invoice_no) AS frequency,
            SUM(total_amount) AS monetary
        FROM transactions
        WHERE invoice_date >= CURRENT_DATE - INTERVAL '365 days'
        GROUP BY customer_id
    ),
    rfm_scores AS (
        SELECT 
            customer_id,
            recency_days,
            frequency,
            monetary,
            NTILE(5) OVER (ORDER BY recency_days DESC) AS recency_score,
            NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
            NTILE(5) OVER (ORDER BY monetary ASC) AS monetary_score
        FROM customer_rfm
    )
    SELECT 
        customer_id,
        recency_days,
        frequency,
        monetary,
        CASE 
            WHEN recency_score >= 4 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Champions'
            WHEN recency_score >= 3 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Loyal Customers'
            WHEN recency_score >= 4 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'Potential Loyalists'
            WHEN recency_score >= 4 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'New Customers'
            WHEN recency_score >= 3 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'Promising'
            WHEN recency_score <= 2 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'Need Attention'
            WHEN recency_score <= 2 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'About to Sleep'
            WHEN recency_score <= 2 AND frequency_score <= 2 AND monetary_score >= 3 THEN 'At Risk'
            WHEN recency_score <= 1 AND frequency_score >= 4 AND monetary_score >= 4 THEN 'Cannot Lose Them'
            WHEN recency_score <= 1 AND frequency_score <= 2 AND monetary_score <= 2 THEN 'Hibernating'
            ELSE 'Others'
        END AS customer_segment
    FROM rfm_scores
) rfm_data
GROUP BY customer_segment
ORDER BY customer_count DESC;
