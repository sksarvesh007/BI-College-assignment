"""
ETL Pipeline Orchestration Script
Runs the complete ETL process
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from etl.extract import extract_all_data
from etl.transform import transform_all_data
from etl.load import load_all_data


def run_etl_pipeline():
    """Run complete ETL pipeline"""
    print("=" * 50)
    print("Starting ETL Pipeline")
    print("=" * 50)
    
    # Step 1: Extract
    print("\n[1/3] Extracting data...")
    raw_data_dir = os.path.join(os.path.dirname(__file__), '../data/raw')
    raw_data = extract_all_data(raw_data_dir)
    
    if not raw_data or len(raw_data) == 0:
        print("No data extracted from CSV files.")
        print("Please ensure CSV files exist in data/raw/ directory:")
        print("  - sales.csv")
        print("  - customers.csv")
        print("  - regions.csv")
        print("  - products.csv")
        print("\nAlternatively, use SQL seed data by running:")
        print("  python scripts/setup_db.py")
        return False
    
    # Step 2: Transform
    print("\n[2/3] Transforming data...")
    transformed_data = transform_all_data(raw_data)
    
    # Step 3: Load
    print("\n[3/3] Loading data...")
    success = load_all_data(transformed_data)
    
    if success:
        print("\n" + "=" * 50)
        print("ETL Pipeline completed successfully!")
        print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("ETL Pipeline completed with errors")
        print("=" * 50)
    
    return success


if __name__ == "__main__":
    run_etl_pipeline()
