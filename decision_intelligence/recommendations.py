"""
Decision Intelligence Module
Generates actionable business recommendations based on analytics
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os


def get_key_metrics():
    """Fetch key business metrics from database"""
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
    
    metrics = {}
    
    # Total revenue
    revenue_query = "SELECT SUM(revenue) as total_revenue FROM fact_sales"
    metrics['total_revenue'] = pd.read_sql(revenue_query, engine).iloc[0]['total_revenue']
    
    # Total profit (calculated as revenue - cost)
    profit_query = "SELECT SUM(revenue - cost) as total_profit FROM fact_sales"
    metrics['total_profit'] = pd.read_sql(profit_query, engine).iloc[0]['total_profit']
    
    # Top region
    region_query = """
    SELECT r.region_name, SUM(f.revenue) as revenue
    FROM fact_sales f
    JOIN dim_region r ON f.region_id = r.region_id
    GROUP BY r.region_name
    ORDER BY revenue DESC
    LIMIT 1
    """
    top_region = pd.read_sql(region_query, engine)
    metrics['top_region'] = top_region.iloc[0]['region_name']
    metrics['top_region_revenue'] = top_region.iloc[0]['revenue']
    
    # Top product category
    category_query = """
    SELECT p.category, SUM(f.revenue) as revenue
    FROM fact_sales f
    JOIN dim_product p ON f.product_id = p.product_id
    GROUP BY p.category
    ORDER BY revenue DESC
    LIMIT 1
    """
    top_category = pd.read_sql(category_query, engine)
    metrics['top_category'] = top_category.iloc[0]['category']
    metrics['top_category_revenue'] = top_category.iloc[0]['revenue']
    
    # Customer segment performance
    segment_query = """
    SELECT c.segment, SUM(f.revenue) as revenue, COUNT(DISTINCT c.customer_id) as customers
    FROM fact_sales f
    JOIN dim_customer c ON f.customer_id = c.customer_id
    GROUP BY c.segment
    ORDER BY revenue DESC
    """
    metrics['segment_performance'] = pd.read_sql(segment_query, engine)
    
    engine.dispose()
    
    return metrics


def generate_recommendations(metrics):
    """Generate business recommendations based on metrics"""
    recommendations = []
    
    # Regional Strategy
    recommendations.append({
        'category': 'Regional Strategy',
        'priority': 'High',
        'recommendation': f"Focus expansion efforts on {metrics['top_region']} region as it generates ${metrics['top_region_revenue']:,.2f} in revenue.",
        'action': 'Increase marketing budget and sales team presence in top-performing regions.'
    })
    
    # Product Strategy
    recommendations.append({
        'category': 'Product Strategy',
        'priority': 'High',
        'recommendation': f"Prioritize {metrics['top_category']} category inventory and marketing.",
        'action': 'Expand product range in top category and negotiate better supplier terms.'
    })
    
    # Customer Strategy
    if not metrics['segment_performance'].empty:
        top_segment = metrics['segment_performance'].iloc[0]
        recommendations.append({
            'category': 'Customer Strategy',
            'priority': 'High',
            'recommendation': f"Target {top_segment['segment']} segment with personalized campaigns.",
            'action': 'Develop loyalty programs and tailored marketing for high-value segments.'
        })
    
    # Profit Optimization
    profit_margin = (metrics['total_profit'] / metrics['total_revenue']) * 100 if metrics['total_revenue'] > 0 else 0
    if profit_margin < 30:
        recommendations.append({
            'category': 'Profit Optimization',
            'priority': 'Medium',
            'recommendation': f"Current profit margin is {profit_margin:.1f}%. Focus on cost reduction.",
            'action': 'Review supplier contracts, optimize inventory management, and reduce operational costs.'
        })
    
    # Inventory Strategy
    recommendations.append({
        'category': 'Inventory Strategy',
        'priority': 'Medium',
        'recommendation': 'Use forecasting data to optimize inventory levels.',
        'action': 'Implement just-in-time inventory for high-demand products and reduce stock for slow movers.'
    })
    
    # Marketing Strategy
    recommendations.append({
        'category': 'Marketing Strategy',
        'priority': 'Medium',
        'recommendation': 'Allocate marketing budget based on regional and segment performance.',
        'action': 'Increase spend in high-ROI regions and segments, reduce spend in underperforming areas.'
    })
    
    return recommendations


def generate_report(metrics, recommendations):
    """Generate a comprehensive decision intelligence report"""
    report = []
    
    report.append("# Decision Intelligence Report")
    report.append("=" * 50)
    report.append("")
    
    # Executive Summary
    report.append("## Executive Summary")
    report.append(f"- Total Revenue: ${metrics['total_revenue']:,.2f}")
    report.append(f"- Total Profit: ${metrics['total_profit']:,.2f}")
    report.append(f"- Profit Margin: {(metrics['total_profit']/metrics['total_revenue']*100):.1f}%")
    report.append(f"- Top Region: {metrics['top_region']}")
    report.append(f"- Top Category: {metrics['top_category']}")
    report.append("")
    
    # Key Findings
    report.append("## Key Findings")
    report.append(f"1. {metrics['top_region']} is the highest-performing region with ${metrics['top_region_revenue']:,.2f} revenue.")
    report.append(f"2. {metrics['top_category']} category drives the most product sales.")
    report.append("")
    
    # Recommendations
    report.append("## Strategic Recommendations")
    report.append("")
    
    for i, rec in enumerate(recommendations, 1):
        report.append(f"### {i}. {rec['category']} (Priority: {rec['priority']})")
        report.append(f"**Recommendation:** {rec['recommendation']}")
        report.append(f"**Action:** {rec['action']}")
        report.append("")
    
    # Implementation Timeline
    report.append("## Implementation Timeline")
    report.append("- **Week 1-2:** Implement regional expansion strategy")
    report.append("- **Week 3-4:** Optimize product inventory and supplier negotiations")
    report.append("- **Week 5-6:** Launch customer segment marketing campaigns")
    report.append("- **Week 7-8:** Monitor and adjust strategies based on performance")
    report.append("")
    
    # Success Metrics
    report.append("## Success Metrics")
    report.append("- Revenue growth target: 15% quarter-over-quarter")
    report.append("- Profit margin improvement: 5 percentage points")
    report.append("- Customer retention rate: >85%")
    report.append("- Inventory turnover: Improve by 20%")
    
    return "\n".join(report)


def save_report(report):
    """Save report to file"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    report_file = os.path.join(script_dir, 'report.md')
    with open(report_file, 'w') as f:
        f.write(report)
    print(f"Decision intelligence report saved to {report_file}")


def main():
    """Main decision intelligence function"""
    print("Generating decision intelligence recommendations...")
    
    # Get metrics
    metrics = get_key_metrics()
    
    # Generate recommendations
    recommendations = generate_recommendations(metrics)
    
    # Generate report
    report = generate_report(metrics, recommendations)
    
    # Save report
    save_report(report)
    
    print("\nDecision intelligence report generated successfully!")
    print(f"Total recommendations: {len(recommendations)}")


if __name__ == "__main__":
    main()
