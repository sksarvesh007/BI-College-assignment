"""
Analytics Orchestration Script
Runs all advanced analytics
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_all_analytics():
    """Run all analytics modules"""
    print("=" * 50)
    print("Running Advanced Analytics")
    print("=" * 50)
    
    # Run forecasting
    print("\n[1/2] Running revenue forecasting...")
    try:
        from analytics.forecasting import main as forecast_main
        forecast_main()
    except Exception as e:
        print(f"Forecasting failed: {e}")
    
    # Run clustering
    print("\n[2/2] Running customer segmentation...")
    try:
        from analytics.clustering import main as cluster_main
        cluster_main()
    except Exception as e:
        print(f"Clustering failed: {e}")
    
    print("\n" + "=" * 50)
    print("Analytics complete!")
    print("=" * 50)


if __name__ == "__main__":
    run_all_analytics()
