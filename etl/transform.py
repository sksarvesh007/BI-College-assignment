"""
ETL Transform Module
Transforms and cleans data
"""

import pandas as pd
import numpy as np
from datetime import datetime


def transform_sales_data(df):
    """Transform sales data"""
    if df is None or df.empty:
        return None
    
    # Handle missing values
    df = df.dropna(subset=['order_id', 'date', 'product_id', 'quantity', 'revenue'])
    
    # Convert date to datetime
    df['date'] = pd.to_datetime(df['date'])
    
    # Ensure numeric types
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')
    
    # Remove negative values
    df = df[(df['quantity'] > 0) & (df['revenue'] > 0)]
    
    # Calculate cost (assuming 60% of revenue)
    df['cost'] = df['revenue'] * 0.6
    
    print(f"Transformed sales data: {len(df)} records")
    return df


def transform_customer_data(df):
    """Transform customer data"""
    if df is None or df.empty:
        return None
    
    # Handle missing values
    df = df.dropna(subset=['customer_id', 'customer_name'])
    
    # Standardize segment names
    df['segment'] = df['segment'].str.title().str.strip()
    
    # Create age groups if not present
    if 'age' in df.columns and 'age_group' not in df.columns:
        df['age_group'] = pd.cut(df['age'], 
                                  bins=[0, 24, 34, 44, 54, 100],
                                  labels=['18-24', '25-34', '35-44', '45-54', '55+'])
    
    # Remove age column as it's not in the schema
    if 'age' in df.columns:
        df = df.drop(columns=['age'])
    
    print(f"Transformed customer data: {len(df)} records")
    return df


def transform_region_data(df):
    """Transform region data"""
    if df is None or df.empty:
        return None
    
    # Handle missing values
    df = df.dropna(subset=['region_id', 'region_name'])
    
    # Standardize names
    df['region_name'] = df['region_name'].str.title().str.strip()
    df['country'] = df['country'].str.title().str.strip()
    
    print(f"Transformed region data: {len(df)} records")
    return df


def transform_product_data(df):
    """Transform product data"""
    if df is None or df.empty:
        return None
    
    # Handle missing values
    df = df.dropna(subset=['product_id', 'product_name', 'unit_price'])
    
    # Standardize names
    df['product_name'] = df['product_name'].str.strip()
    df['category'] = df['category'].str.title().str.strip()
    df['subcategory'] = df['subcategory'].str.title().str.strip()
    
    # Ensure numeric price
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce')
    
    print(f"Transformed product data: {len(df)} records")
    return df


def create_date_dimension(start_date, end_date):
    """Create date dimension table"""
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    df = pd.DataFrame({'date': dates})
    
    df['date_id'] = (df['date'].dt.year * 10000 + 
                     df['date'].dt.month * 100 + 
                     df['date'].dt.day).astype(int)
    
    df['year'] = df['date'].dt.year
    df['quarter'] = df['date'].dt.quarter
    df['month'] = df['date'].dt.month
    df['month_name'] = df['date'].dt.strftime('%B')
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_name'] = df['date'].dt.strftime('%A')
    df['is_weekend'] = df['day_of_week'].isin([5, 6])
    
    print(f"Created date dimension: {len(df)} records")
    return df


def transform_all_data(raw_data):
    """Transform all extracted data"""
    transformed = {}
    
    if 'sales' in raw_data and raw_data['sales'] is not None:
        transformed['sales'] = transform_sales_data(raw_data['sales'])
    
    if 'customers' in raw_data and raw_data['customers'] is not None:
        transformed['customers'] = transform_customer_data(raw_data['customers'])
    
    if 'regions' in raw_data and raw_data['regions'] is not None:
        transformed['regions'] = transform_region_data(raw_data['regions'])
    
    if 'products' in raw_data and raw_data['products'] is not None:
        transformed['products'] = transform_product_data(raw_data['products'])
    
    # Create date dimension
    transformed['dates'] = create_date_dimension('2023-01-01', '2023-12-31')
    
    return transformed


if __name__ == "__main__":
    # Test transformation
    test_sales = pd.DataFrame({
        'order_id': [1, 2, 3],
        'date': ['2023-01-01', '2023-01-02', '2023-01-03'],
        'product_id': [1, 2, 3],
        'quantity': [5, 10, 3],
        'revenue': [500, 1000, 300]
    })
    
    transformed = transform_sales_data(test_sales)
    print(transformed.head())
