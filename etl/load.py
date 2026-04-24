"""
ETL Load Module
Loads transformed data into database (PostgreSQL or SQLite)
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os


def get_db_connection():
    """Create database connection"""
    # Check if using SQLite for testing
    db_type = os.getenv('DB_TYPE', 'postgresql')
    
    if db_type == 'sqlite':
        db_name = os.getenv('DB_NAME', 'bi_assignment.db')
        connection_string = f"sqlite:///{db_name}"
    else:
        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD', 'postgres')
        db_host = os.getenv('DB_HOST', 'localhost')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'bi_assignment')
        connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    
    engine = create_engine(connection_string)
    
    return engine


def load_dim_date(df, engine):
    """Load date dimension"""
    if df is None or df.empty:
        print("No date data to load")
        return False
    
    try:
        df.to_sql('dim_date', engine, if_exists='append', index=False)
        print(f"Loaded {len(df)} records into dim_date")
        return True
    except Exception as e:
        print(f"Error loading dim_date: {e}")
        return False


def load_dim_customer(df, engine):
    """Load customer dimension"""
    if df is None or df.empty:
        print("No customer data to load")
        return False
    
    try:
        df.to_sql('dim_customer', engine, if_exists='append', index=False)
        print(f"Loaded {len(df)} records into dim_customer")
        return True
    except Exception as e:
        print(f"Error loading dim_customer: {e}")
        return False


def load_dim_product(df, engine):
    """Load product dimension"""
    if df is None or df.empty:
        print("No product data to load")
        return False
    
    try:
        df.to_sql('dim_product', engine, if_exists='append', index=False)
        print(f"Loaded {len(df)} records into dim_product")
        return True
    except Exception as e:
        print(f"Error loading dim_product: {e}")
        return False


def load_dim_region(df, engine):
    """Load region dimension"""
    if df is None or df.empty:
        print("No region data to load")
        return False
    
    try:
        df.to_sql('dim_region', engine, if_exists='append', index=False)
        print(f"Loaded {len(df)} records into dim_region")
        return True
    except Exception as e:
        print(f"Error loading dim_region: {e}")
        return False


def load_fact_sales(df, engine):
    """Load sales fact table"""
    if df is None or df.empty:
        print("No sales data to load")
        return False
    
    try:
        # Map date_id from date column
        df['date_id'] = (df['date'].dt.year * 10000 + 
                        df['date'].dt.month * 100 + 
                        df['date'].dt.day).astype(int)
        
        # Rename order_id to sales_id
        if 'order_id' in df.columns and 'sales_id' not in df.columns:
            df = df.rename(columns={'order_id': 'sales_id'})
        
        # Add sales_id if not present
        if 'sales_id' not in df.columns:
            df['sales_id'] = range(1, len(df) + 1)
        
        # Select only required columns
        columns_to_load = ['sales_id', 'date_id', 'customer_id', 'product_id', 'region_id', 
                          'quantity', 'revenue', 'cost']
        
        df_to_load = df[columns_to_load]
        
        df_to_load.to_sql('fact_sales', engine, if_exists='append', index=False)
        print(f"Loaded {len(df_to_load)} records into fact_sales")
        return True
    except Exception as e:
        print(f"Error loading fact_sales: {e}")
        return False


def load_all_data(transformed_data):
    """Load all transformed data into database"""
    engine = get_db_connection()
    
    success = True
    
    # Load dimensions first
    if 'dates' in transformed_data:
        if not load_dim_date(transformed_data['dates'], engine):
            success = False
    
    if 'customers' in transformed_data:
        if not load_dim_customer(transformed_data['customers'], engine):
            success = False
    
    if 'regions' in transformed_data:
        if not load_dim_region(transformed_data['regions'], engine):
            success = False
    
    if 'products' in transformed_data:
        if not load_dim_product(transformed_data['products'], engine):
            success = False
    
    # Load fact table last
    if 'sales' in transformed_data:
        if not load_fact_sales(transformed_data['sales'], engine):
            success = False
    
    engine.dispose()
    
    if success:
        print("All data loaded successfully")
    else:
        print("Some data failed to load")
    
    return success


if __name__ == "__main__":
    # Test connection
    try:
        engine = get_db_connection()
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            print("Database connection successful")
            print(f"PostgreSQL version: {result.fetchone()}")
        engine.dispose()
    except Exception as e:
        print(f"Database connection failed: {e}")
