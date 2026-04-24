# BI Ecosystem Assignment

Full BI ecosystem implementation with ETL, data warehousing, analytics, dashboards, and decision intelligence.

## Tech Stack
- **Database**: SQLite
- **ETL**: Python (Pandas, SQLAlchemy)
- **BI Tool**: Grafana
- **Analytics**: Python (scikit-learn, Prophet)

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Database (Two Options)

**Option A: Use SQL Seed Data (Recommended - Faster)**
```bash
python scripts/setup_db.py
```
This creates the SQLite database, schema, and loads sample data directly from SQL.

**Option B: Use CSV ETL Pipeline**
```bash
python scripts/run_etl.py
```
This extracts from CSV files in data/raw/, transforms, and loads to database.

### 3. Run Analytics
```bash
python scripts/run_analytics.py
```

### 4. Generate Decision Intelligence Report
```bash
python decision_intelligence/recommendations.py
```

## Dashboard Setup (Grafana)

**Install Grafana:**
```bash
# macOS
brew install grafana
brew services start grafana
```

Access Grafana at http://localhost:3000 (login: admin/admin)

**Setup Data Source:**
1. Click Configuration → Data Sources
2. Add SQLite data source
3. Database path: `/Users/sachin/projects/bi-assignment/bi_assignment.db`

**Create Dashboard:**
Use the SQL queries from `sql/analytics_queries.sql` to build panels.

## Project Structure
- `data/`: Raw and processed data
- `etl/`: ETL pipeline scripts
- `sql/`: Database schema and queries
- `analytics/`: Advanced analytics (forecasting, clustering)
- `decision_intelligence/`: Business recommendations
- `scripts/`: Orchestration scripts

## Database Schema (Star Schema)

**Fact Table: fact_sales**
- sales_id, date_id, customer_id, product_id, region_id
- quantity, revenue, cost

**Dimension Tables:**
- dim_date: date_id, date, year, quarter, month, month_name, day_of_week, is_weekend
- dim_customer: customer_id, customer_name, segment, age_group, city, country
- dim_product: product_id, product_name, category, subcategory, unit_price
- dim_region: region_id, region_name, country

## Analytics Queries

All SQL queries are in `sql/analytics_queries.sql`:
- Revenue by region and quarter
- Top 10 products by revenue
- Customer segment analysis
- Monthly sales trends
- Product category performance
- Customer lifetime value
- Regional growth rates
- Weekend vs weekday sales
- Product performance by region
- Seasonal sales patterns

## Advanced Analytics

**Revenue Forecasting:**
- Uses Facebook Prophet for time series forecasting
- Predicts next 90 days of revenue
- Output: `data/processed/forecast_results.csv`

**Customer Segmentation:**
- K-Means clustering based on RFM analysis
- Segments customers into 4 groups
- Output: `data/processed/customer_clusters.csv`

## Decision Intelligence

The `decision_intelligence/recommendations.py` script generates actionable business recommendations based on:
- Regional performance analysis
- Product category performance
- Customer segment analysis
- Strategic recommendations for growth

## Key Metrics

- Total Revenue: SUM(revenue) from fact_sales
- Total Profit: SUM(revenue - cost) from fact_sales
- Profit Margin: (SUM(revenue - cost) / SUM(revenue)) * 100
- Average Order Value: AVG(revenue) from fact_sales
- Customer Lifetime Value: SUM(revenue) per customer

## Dashboard Graph Ideas

**Geographic Analysis:**
- Revenue by country (Bar Chart)
- Regional market share (Pie Chart)
- Country-wise order distribution (Bar Chart)

**Revenue & Sales Metrics:**
- Revenue by customer segment (Bar Chart)
- Revenue by product category (Bar Chart)
- Revenue trend over time (Line Chart)
- Average order value by region (Bar Chart)

**Customer Analysis:**
- Customer distribution by segment (Pie Chart)
- Customer distribution by age group (Bar Chart)
- Top customers by revenue (Bar Chart)

**Product Performance:**
- Top products by quantity sold (Bar Chart)
- Product category market share (Pie Chart)
- Low-performing products (Bar Chart)

**Time-based Analysis:**
- Day of week sales pattern (Bar Chart)
- Weekend vs weekday comparison (Bar Chart)
- Quarterly revenue comparison (Bar Chart)
