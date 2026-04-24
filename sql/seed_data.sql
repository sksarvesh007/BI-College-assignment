-- Seed Data for BI Assignment

-- Insert Regions
INSERT INTO dim_region (region_id, region_name, country) VALUES
(1, 'North America', 'USA'),
(2, 'North America', 'Canada'),
(3, 'Europe', 'UK'),
(4, 'Europe', 'Germany'),
(5, 'Europe', 'France'),
(6, 'Asia Pacific', 'Japan'),
(7, 'Asia Pacific', 'Australia'),
(8, 'Asia Pacific', 'Singapore');

-- Insert Customers
INSERT INTO dim_customer (customer_id, customer_name, segment, age_group, city, country) VALUES
(1, 'John Smith', 'Enterprise', '35-44', 'New York', 'USA'),
(2, 'Jane Doe', 'SMB', '25-34', 'Los Angeles', 'USA'),
(3, 'Bob Johnson', 'Enterprise', '45-54', 'Chicago', 'USA'),
(4, 'Alice Williams', 'Consumer', '18-24', 'Toronto', 'Canada'),
(5, 'Charlie Brown', 'SMB', '35-44', 'Vancouver', 'Canada'),
(6, 'Diana Prince', 'Enterprise', '25-34', 'London', 'UK'),
(7, 'Edward King', 'Consumer', '45-54', 'Manchester', 'UK'),
(8, 'Fiona Green', 'SMB', '35-44', 'Berlin', 'Germany'),
(9, 'George Wilson', 'Enterprise', '25-34', 'Munich', 'Germany'),
(10, 'Hannah White', 'Consumer', '18-24', 'Paris', 'France'),
(11, 'Ian Black', 'SMB', '45-54', 'Lyon', 'France'),
(12, 'Julia Roberts', 'Enterprise', '35-44', 'Tokyo', 'Japan'),
(13, 'Kevin Lee', 'Consumer', '25-34', 'Osaka', 'Japan'),
(14, 'Laura Chen', 'SMB', '18-24', 'Sydney', 'Australia'),
(15, 'Michael Tan', 'Enterprise', '45-54', 'Melbourne', 'Australia'),
(16, 'Nina Patel', 'Consumer', '35-44', 'Singapore', 'Singapore'),
(17, 'Omar Khan', 'SMB', '25-34', 'Singapore', 'Singapore'),
(18, 'Paula Garcia', 'Enterprise', '45-54', 'Madrid', 'Spain'),
(19, 'Quinn Davis', 'Consumer', '18-24', 'Barcelona', 'Spain'),
(20, 'Rachel Kim', 'SMB', '35-44', 'Seoul', 'South Korea');

-- Insert Products
INSERT INTO dim_product (product_id, product_name, category, subcategory, unit_price) VALUES
(1, 'Laptop Pro 15', 'Electronics', 'Laptops', 1299.99),
(2, 'Laptop Air 13', 'Electronics', 'Laptops', 999.99),
(3, 'Desktop Workstation', 'Electronics', 'Desktops', 1599.99),
(4, 'Wireless Mouse', 'Accessories', 'Input Devices', 49.99),
(5, 'Mechanical Keyboard', 'Accessories', 'Input Devices', 129.99),
(6, '27" Monitor 4K', 'Electronics', 'Monitors', 399.99),
(7, 'USB-C Hub', 'Accessories', 'Cables & Adapters', 79.99),
(8, 'Webcam HD', 'Accessories', 'Audio/Video', 89.99),
(9, 'Noise Cancelling Headphones', 'Audio', 'Headphones', 299.99),
(10, 'Bluetooth Speaker', 'Audio', 'Speakers', 149.99),
(11, 'Smart Watch', 'Wearables', 'Smart Watches', 349.99),
(12, 'Fitness Tracker', 'Wearables', 'Fitness Bands', 99.99),
(13, 'Wireless Earbuds', 'Audio', 'Earbuds', 199.99),
(14, 'External SSD 1TB', 'Storage', 'External Drives', 179.99),
(15, 'External HDD 2TB', 'Storage', 'External Drives', 89.99),
(16, 'Router WiFi 6', 'Networking', 'Routers', 199.99),
(17, 'Network Switch 8-Port', 'Networking', 'Switches', 79.99),
(18, 'Gaming Mouse', 'Accessories', 'Input Devices', 79.99),
(19, 'Gaming Keyboard', 'Accessories', 'Input Devices', 149.99),
(20, 'Curved Monitor 34"', 'Electronics', 'Monitors', 599.99);

-- Insert Dates (2023-01-01 to 2023-12-31)
INSERT INTO dim_date (date_id, date, year, quarter, month, month_name, day_of_week, day_name, is_weekend)
SELECT 
    (EXTRACT(YEAR FROM d)::INTEGER * 10000 + 
     EXTRACT(MONTH FROM d)::INTEGER * 100 + 
     EXTRACT(DAY FROM d)::INTEGER)::INTEGER as date_id,
    d::DATE as date,
    EXTRACT(YEAR FROM d)::INTEGER as year,
    EXTRACT(QUARTER FROM d)::INTEGER as quarter,
    EXTRACT(MONTH FROM d)::INTEGER as month,
    TO_CHAR(d, 'Month') as month_name,
    EXTRACT(DOW FROM d)::INTEGER as day_of_week,
    TO_CHAR(d, 'Day') as day_name,
    EXTRACT(DOW FROM d)::INTEGER IN (0, 6) as is_weekend
FROM (
    SELECT CURRENT_DATE - INTERVAL '365 days' + generate_series(0, 364) * INTERVAL '1 day' as d
) t;

-- Insert Sales Facts (Sample data for 2023)
INSERT INTO fact_sales (sales_id, date_id, customer_id, product_id, region_id, quantity, revenue, cost)
SELECT 
    generate_series(1, 5000) as sales_id,
    (EXTRACT(YEAR FROM date)::INTEGER * 10000 + 
     EXTRACT(MONTH FROM date)::INTEGER * 100 + 
     EXTRACT(DAY FROM date)::INTEGER)::INTEGER as date_id,
    (random() * 19 + 1)::INTEGER as customer_id,
    (random() * 19 + 1)::INTEGER as product_id,
    (random() * 7 + 1)::INTEGER as region_id,
    (random() * 4 + 1)::INTEGER as quantity,
    (random() * 19 + 1)::INTEGER * (random() * 4 + 1)::INTEGER * dim_product.unit_price * (0.9 + random() * 0.2) as revenue,
    (random() * 19 + 1)::INTEGER * (random() * 4 + 1)::INTEGER * dim_product.unit_price * 0.6 as cost
FROM (
    SELECT CURRENT_DATE - INTERVAL '365 days' + (random() * 364)::INTEGER * INTERVAL '1 day' as date
    FROM generate_series(1, 5000)
) t
CROSS JOIN (SELECT unit_price FROM dim_product LIMIT 1) dim_product;
