-- Advanced SQL Analytics Queries for BI Assignment

-- Query 1: Revenue by Region and Quarter
SELECT 
    r.region_name,
    r.country,
    d.quarter,
    d.year,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    COUNT(DISTINCT f.sales_id) as total_orders,
    AVG(f.revenue) as avg_order_value
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY r.region_name, r.country, d.quarter, d.year
ORDER BY d.year, d.quarter, total_revenue DESC;

-- Query 2: Top 10 Products by Revenue
SELECT 
    p.product_name,
    p.category,
    p.subcategory,
    SUM(f.revenue) as total_revenue,
    SUM(f.quantity) as total_quantity,
    SUM(f.profit) as total_profit,
    COUNT(DISTINCT f.sales_id) as order_count,
    AVG(f.revenue) as avg_revenue_per_order
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name, p.category, p.subcategory
ORDER BY total_revenue DESC
LIMIT 10;

-- Query 3: Customer Segment Analysis
SELECT 
    c.segment,
    c.age_group,
    COUNT(DISTINCT f.customer_id) as customer_count,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    AVG(f.revenue) as avg_revenue_per_customer,
    SUM(f.quantity) as total_quantity
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.segment, c.age_group
ORDER BY total_revenue DESC;

-- Query 4: Monthly Sales Trends
SELECT 
    d.year,
    d.month,
    d.month_name,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    COUNT(DISTINCT f.sales_id) as total_orders,
    COUNT(DISTINCT f.customer_id) as unique_customers,
    AVG(f.revenue) as avg_order_value
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- Query 5: Product Category Performance
SELECT 
    p.category,
    COUNT(DISTINCT p.product_id) as product_count,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    SUM(f.quantity) as total_quantity,
    COUNT(DISTINCT f.sales_id) as order_count,
    SUM(f.profit) / SUM(f.revenue) * 100 as profit_margin_percentage
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- Query 6: Customer Lifetime Value (CLV)
SELECT 
    c.customer_id,
    c.customer_name,
    c.segment,
    COUNT(DISTINCT f.sales_id) as total_orders,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    MIN(d.date) as first_purchase_date,
    MAX(d.date) as last_purchase_date,
    AVG(f.revenue) as avg_order_value,
    SUM(f.revenue) / NULLIF(COUNT(DISTINCT f.sales_id), 0) as clv
FROM fact_sales f
JOIN dim_customer c ON f.customer_id = c.customer_id
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY c.customer_id, c.customer_name, c.segment
ORDER BY total_revenue DESC;

-- Query 7: Regional Growth Rates (Quarter over Quarter)
WITH quarterly_revenue AS (
    SELECT 
        r.region_name,
        d.year,
        d.quarter,
        SUM(f.revenue) as quarterly_revenue
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    JOIN dim_region r ON f.region_id = r.region_id
    GROUP BY r.region_name, d.year, d.quarter
),
lag_revenue AS (
    SELECT 
        region_name,
        year,
        quarter,
        quarterly_revenue,
        LAG(quarterly_revenue) OVER (PARTITION BY region_name ORDER BY year, quarter) as prev_quarter_revenue
    FROM quarterly_revenue
)
SELECT 
    region_name,
    year,
    quarter,
    quarterly_revenue,
    prev_quarter_revenue,
    CASE 
        WHEN prev_quarter_revenue > 0 
        THEN ((quarterly_revenue - prev_quarter_revenue) / prev_quarter_revenue) * 100 
        ELSE NULL 
    END as growth_rate_percentage
FROM lag_revenue
ORDER BY region_name, year, quarter;

-- Query 8: Weekend vs Weekday Sales
SELECT 
    d.is_weekend,
    CASE WHEN d.is_weekend THEN 'Weekend' ELSE 'Weekday' END as day_type,
    SUM(f.revenue) as total_revenue,
    SUM(f.profit) as total_profit,
    COUNT(DISTINCT f.sales_id) as total_orders,
    AVG(f.revenue) as avg_order_value
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.is_weekend
ORDER BY d.is_weekend;

-- Query 9: Product Performance by Region
SELECT 
    p.product_name,
    p.category,
    r.region_name,
    SUM(f.revenue) as total_revenue,
    SUM(f.quantity) as total_quantity,
    COUNT(DISTINCT f.sales_id) as order_count
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
JOIN dim_region r ON f.region_id = r.region_id
GROUP BY p.product_name, p.category, r.region_name
ORDER BY total_revenue DESC
LIMIT 20;

-- Query 10: Seasonal Sales Patterns
SELECT 
    d.month,
    d.month_name,
    SUM(f.revenue) as total_revenue,
    SUM(f.quantity) as total_quantity,
    COUNT(DISTINCT f.sales_id) as total_orders,
    AVG(f.revenue) as avg_order_value,
    ROUND(AVG(f.revenue) OVER (ORDER BY d.month), 2) as moving_avg_revenue
FROM fact_sales f
JOIN dim_date d ON f.date_id = d.date_id
GROUP BY d.month, d.month_name
ORDER BY d.month;
