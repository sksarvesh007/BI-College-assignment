"""
BI Dashboard using Streamlit
Interactive dashboard for the BI ecosystem
"""

import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f5f5f5;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Database connection
@st.cache_resource
def get_data():
    """Load data from SQLite database"""
    conn = sqlite3.connect('bi_assignment.db')
    
    # Load all tables
    fact_sales = pd.read_sql("SELECT * FROM fact_sales", conn)
    dim_date = pd.read_sql("SELECT * FROM dim_date", conn)
    dim_customer = pd.read_sql("SELECT * FROM dim_customer", conn)
    dim_product = pd.read_sql("SELECT * FROM dim_product", conn)
    dim_region = pd.read_sql("SELECT * FROM dim_region", conn)
    
    conn.close()
    
    return fact_sales, dim_date, dim_customer, dim_product, dim_region

# Load data
fact_sales, dim_date, dim_customer, dim_product, dim_region = get_data()

# Merge data for analysis
sales_data = fact_sales.merge(dim_date, on='date_id') \
                      .merge(dim_customer, on='customer_id') \
                      .merge(dim_product, on='product_id') \
                      .merge(dim_region, on='region_id')

# Sidebar
st.sidebar.title("📊 BI Dashboard")
st.sidebar.markdown("---")

# Dashboard selection
dashboard = st.sidebar.selectbox(
    "Select Dashboard",
    ["Executive Overview", "Sales Performance", "Customer Analysis", "Product Analytics", "Forecasting & Insights"]
)

# Executive Overview
if dashboard == "Executive Overview":
    st.title("Executive Overview")
    st.markdown("---")
    
    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    total_revenue = sales_data['revenue'].sum()
    total_orders = len(sales_data)
    total_customers = sales_data['customer_id'].nunique()
    avg_order_value = sales_data['revenue'].mean()
    
    col1.metric("Total Revenue", f"${total_revenue:,.2f}")
    col2.metric("Total Orders", f"{total_orders:,}")
    col3.metric("Total Customers", f"{total_customers:,}")
    col4.metric("Avg Order Value", f"${avg_order_value:.2f}")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    # Revenue Trend
    monthly_revenue = sales_data.groupby(['year', 'month'])['revenue'].sum().reset_index()
    monthly_revenue['date'] = pd.to_datetime(monthly_revenue['year'].astype(str) + '-' + monthly_revenue['month'].astype(str) + '-01')
    
    fig_revenue = px.line(monthly_revenue, x='date', y='revenue', 
                          title='Revenue Trend',
                          labels={'revenue': 'Revenue ($)', 'date': 'Date'})
    fig_revenue.update_layout(height=400)
    col1.plotly_chart(fig_revenue, use_container_width=True)
    
    # Regional Distribution
    regional_revenue = sales_data.groupby('region_name')['revenue'].sum().reset_index()
    
    fig_region = px.pie(regional_revenue, values='revenue', names='region_name',
                       title='Revenue by Region',
                       hole=0.4)
    fig_region.update_layout(height=400)
    col2.plotly_chart(fig_region, use_container_width=True)
    
    st.markdown("---")
    
    # Top Products
    top_products = sales_data.groupby('product_name')['revenue'].sum().sort_values(ascending=False).head(10)
    
    fig_products = px.bar(x=top_products.values, y=top_products.index,
                          orientation='h',
                          title='Top 10 Products by Revenue',
                          labels={'x': 'Revenue ($)', 'y': 'Product'})
    fig_products.update_layout(height=400)
    st.plotly_chart(fig_products, use_container_width=True)

# Sales Performance
elif dashboard == "Sales Performance":
    st.title("Sales Performance")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    # Sales by Country
    country_sales = sales_data.groupby('country')['revenue'].sum().reset_index()
    
    fig_country = px.bar(country_sales, x='country', y='revenue',
                        title='Sales by Country',
                        labels={'revenue': 'Revenue ($)', 'country': 'Country'})
    fig_country.update_layout(height=400)
    col1.plotly_chart(fig_country, use_container_width=True)
    
    # Sales by Category
    category_sales = sales_data.groupby('category')['revenue'].sum().reset_index()
    
    fig_category = px.bar(category_sales, x='category', y='revenue',
                          title='Sales by Category',
                          labels={'revenue': 'Revenue ($)', 'category': 'Category'})
    fig_category.update_layout(height=400)
    col2.plotly_chart(fig_category, use_container_width=True)
    
    st.markdown("---")
    
    # Monthly Sales Comparison
    monthly_comparison = sales_data.groupby(['year', 'month'])['revenue'].sum().reset_index()
    monthly_comparison['date'] = pd.to_datetime(monthly_comparison['year'].astype(str) + '-' + monthly_comparison['month'].astype(str) + '-01')
    
    fig_monthly = px.line(monthly_comparison, x='date', y='revenue', color='year',
                         title='Monthly Sales Comparison',
                         labels={'revenue': 'Revenue ($)', 'date': 'Date'})
    fig_monthly.update_layout(height=400)
    st.plotly_chart(fig_monthly, use_container_width=True)
    
    st.markdown("---")
    
    # Product Performance Matrix
    product_perf = sales_data.groupby(['product_name', 'category']).agg({
        'revenue': 'sum',
        'quantity': 'sum'
    }).reset_index().sort_values('revenue', ascending=False)
    
    st.subheader("Product Performance Matrix")
    st.dataframe(product_perf, use_container_width=True)

# Customer Analysis
elif dashboard == "Customer Analysis":
    st.title("Customer Analysis")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    # Customer Segment Distribution
    segment_dist = sales_data.groupby('segment')['customer_id'].nunique().reset_index()
    segment_dist.columns = ['segment', 'count']
    
    fig_segment = px.pie(segment_dist, values='count', names='segment',
                        title='Customer Segment Distribution',
                        hole=0.4)
    fig_segment.update_layout(height=400)
    col1.plotly_chart(fig_segment, use_container_width=True)
    
    # Segment-wise Revenue
    segment_revenue = sales_data.groupby('segment')['revenue'].sum().reset_index()
    
    fig_seg_rev = px.bar(segment_revenue, x='segment', y='revenue',
                        title='Revenue by Segment',
                        labels={'revenue': 'Revenue ($)', 'segment': 'Segment'})
    fig_seg_rev.update_layout(height=400)
    col2.plotly_chart(fig_seg_rev, use_container_width=True)
    
    st.markdown("---")
    
    # Customer Lifetime Value
    clv = sales_data.groupby(['customer_name', 'segment'])['revenue'].sum().reset_index()
    clv = clv.sort_values('revenue', ascending=False).head(20)
    
    fig_clv = px.bar(clv, x='revenue', y='customer_name', color='segment',
                    orientation='h',
                    title='Customer Lifetime Value (Top 20)',
                    labels={'revenue': 'Revenue ($)', 'customer_name': 'Customer'})
    fig_clv.update_layout(height=500)
    st.plotly_chart(fig_clv, use_container_width=True)

# Product Analytics
elif dashboard == "Product Analytics":
    st.title("Product Analytics")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    # Product Category Performance
    category_perf = sales_data.groupby('category').agg({
        'revenue': 'sum',
        'quantity': 'sum'
    }).reset_index()
    
    fig_cat_perf = px.bar(category_perf, x='category', y='revenue',
                         title='Product Category Performance',
                         labels={'revenue': 'Revenue ($)', 'category': 'Category'})
    fig_cat_perf.update_layout(height=400)
    col1.plotly_chart(fig_cat_perf, use_container_width=True)
    
    # Inventory Insights
    inventory = sales_data.groupby('subcategory')['quantity'].sum().reset_index()
    inventory = inventory.sort_values('quantity', ascending=False)
    
    fig_inventory = px.bar(inventory, x='quantity', y='subcategory',
                          orientation='h',
                          title='Quantity Sold by Subcategory',
                          labels={'quantity': 'Quantity', 'subcategory': 'Subcategory'})
    fig_inventory.update_layout(height=400)
    col2.plotly_chart(fig_inventory, use_container_width=True)
    
    st.markdown("---")
    
    # Top Performing Products
    top_products = sales_data.groupby(['product_name', 'category']).agg({
        'revenue': 'sum',
        'quantity': 'sum'
    }).reset_index().sort_values('revenue', ascending=False)
    
    st.subheader("Top Performing Products")
    st.dataframe(top_products, use_container_width=True)

# Forecasting & Insights
elif dashboard == "Forecasting & Insights":
    st.title("Forecasting & Insights")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    # Seasonal Patterns
    seasonal = sales_data.groupby('month_name')['revenue'].mean().reset_index()
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    seasonal['month_name'] = pd.Categorical(seasonal['month_name'], categories=month_order, ordered=True)
    seasonal = seasonal.sort_values('month_name')
    
    fig_seasonal = px.line(seasonal, x='month_name', y='revenue',
                          title='Seasonal Revenue Patterns',
                          labels={'revenue': 'Avg Revenue ($)', 'month_name': 'Month'})
    fig_seasonal.update_layout(height=400)
    col1.plotly_chart(fig_seasonal, use_container_width=True)
    
    # Quarterly Revenue
    quarterly = sales_data.groupby(['year', 'quarter'])['revenue'].sum().reset_index()
    quarterly['period'] = quarterly['year'].astype(str) + '-Q' + quarterly['quarter'].astype(str)
    
    fig_quarterly = px.area(quarterly, x='period', y='revenue',
                           title='Quarterly Revenue',
                           labels={'revenue': 'Revenue ($)', 'period': 'Quarter'})
    fig_quarterly.update_layout(height=400)
    col2.plotly_chart(fig_quarterly, use_container_width=True)
    
    st.markdown("---")
    
    # Key Metrics Comparison
    st.subheader("Key Metrics")
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Total Revenue", f"${sales_data['revenue'].sum():,.2f}")
    col2.metric("Total Profit", f"${(sales_data['revenue'] - sales_data['cost']).sum():,.2f}")
    col3.metric("Total Orders", f"{len(sales_data):,}")
    
    st.markdown("---")
    
    # Day of Week Analysis
    dow_sales = sales_data.groupby('day_name')['revenue'].sum().reset_index()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    dow_sales['day_name'] = pd.Categorical(dow_sales['day_name'], categories=day_order, ordered=True)
    dow_sales = dow_sales.sort_values('day_name')
    
    fig_dow = px.bar(dow_sales, x='day_name', y='revenue',
                    title='Sales by Day of Week',
                    labels={'revenue': 'Revenue ($)', 'day_name': 'Day'})
    fig_dow.update_layout(height=400)
    st.plotly_chart(fig_dow, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("### Data Source: BI Assignment Database")
st.markdown("Tables: fact_sales, dim_date, dim_customer, dim_product, dim_region")
