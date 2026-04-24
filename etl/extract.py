"""
ETL Extract Module
Extracts data from CSV files
"""

import pandas as pd
import os
from pathlib import Path


def extract_sales_data(file_path):
    """Extract sales data from CSV"""
    try:
        df = pd.read_csv(file_path)
        print(f"Extracted {len(df)} records from sales data")
        return df
    except Exception as e:
        print(f"Error extracting sales data: {e}")
        return None


def extract_customer_data(file_path):
    """Extract customer data from CSV"""
    try:
        df = pd.read_csv(file_path)
        print(f"Extracted {len(df)} records from customer data")
        return df
    except Exception as e:
        print(f"Error extracting customer data: {e}")
        return None


def extract_region_data(file_path):
    """Extract region data from CSV"""
    try:
        df = pd.read_csv(file_path)
        print(f"Extracted {len(df)} records from region data")
        return df
    except Exception as e:
        print(f"Error extracting region data: {e}")
        return None


def extract_product_data(file_path):
    """Extract product data from CSV"""
    try:
        df = pd.read_csv(file_path)
        print(f"Extracted {len(df)} records from product data")
        return df
    except Exception as e:
        print(f"Error extracting product data: {e}")
        return None


def extract_all_data(raw_data_dir):
    """Extract all data from raw directory"""
    data_dir = Path(raw_data_dir)
    
    sales_file = data_dir / "sales.csv"
    customer_file = data_dir / "customers.csv"
    region_file = data_dir / "regions.csv"
    product_file = data_dir / "products.csv"
    
    data = {}
    
    if sales_file.exists():
        data['sales'] = extract_sales_data(sales_file)
    else:
        print(f"Sales file not found: {sales_file}")
        
    if customer_file.exists():
        data['customers'] = extract_customer_data(customer_file)
    else:
        print(f"Customer file not found: {customer_file}")
        
    if region_file.exists():
        data['regions'] = extract_region_data(region_file)
    else:
        print(f"Region file not found: {region_file}")
    
    if product_file.exists():
        data['products'] = extract_product_data(product_file)
    else:
        print(f"Product file not found: {product_file}")
    
    return data


if __name__ == "__main__":
    # Test extraction
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_data_dir = os.path.join(script_dir, '../data/raw')
    data = extract_all_data(raw_data_dir)
    print(f"Extracted data: {list(data.keys())}")
