"""
Customer Segmentation using K-Means Clustering
Segments customers based on RFM (Recency, Frequency, Monetary) analysis
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns


def get_customer_rfm_data():
    """Fetch customer RFM data from database"""
    db_type = os.getenv('DB_TYPE', 'sqlite')
    
    if db_type == 'sqlite':
        script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        db_name = os.getenv('DB_NAME', 'bi_assignment.db')
        db_path = os.path.join(script_dir, db_name)
        connection_string = f"sqlite:///{db_path}"
    else:
        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD', 'postgres')
        db_host = os.getenv('DB_HOST', 'localhost')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'bi_assignment')
        connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    
    engine = create_engine(connection_string)
    
    query = """
    WITH customer_metrics AS (
        SELECT 
            c.customer_id,
            c.customer_name,
            c.segment,
            COUNT(DISTINCT f.sales_id) as frequency,
            SUM(f.revenue) as monetary,
            MAX(d.date) as last_purchase_date
        FROM fact_sales f
        JOIN dim_customer c ON f.customer_id = c.customer_id
        JOIN dim_date d ON f.date_id = d.date_id
        GROUP BY c.customer_id, c.customer_name, c.segment
    ),
    max_date AS (
        SELECT MAX(last_purchase_date) as max_date FROM customer_metrics
    )
    SELECT 
        cm.*,
        CAST(julianday(md.max_date) - julianday(cm.last_purchase_date) AS INTEGER) as recency_days
    FROM customer_metrics cm
    CROSS JOIN max_date md
    """
    
    df = pd.read_sql(query, engine)
    engine.dispose()
    
    return df


def perform_rfm_clustering(df, n_clusters=4):
    """Perform K-Means clustering on RFM data"""
    if df.empty:
        print("No data available for clustering")
        return None, None
    
    # Select features for clustering
    features = ['recency_days', 'frequency', 'monetary']
    X = df[features].copy()
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Perform K-Means clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)
    
    return df, kmeans


def analyze_clusters(df):
    """Analyze and describe each cluster"""
    cluster_analysis = df.groupby('cluster').agg({
        'customer_id': 'count',
        'recency_days': 'mean',
        'frequency': 'mean',
        'monetary': 'mean'
    }).round(2)
    
    cluster_analysis.columns = ['customer_count', 'avg_recency_days', 'avg_frequency', 'avg_monetary']
    
    # Name clusters based on characteristics
    cluster_names = []
    for idx, row in cluster_analysis.iterrows():
        if row['avg_monetary'] > cluster_analysis['avg_monetary'].quantile(0.75):
            if row['avg_recency_days'] < cluster_analysis['avg_recency_days'].quantile(0.5):
                cluster_names.append('High Value - Recent')
            else:
                cluster_names.append('High Value - At Risk')
        elif row['avg_frequency'] > cluster_analysis['avg_frequency'].quantile(0.5):
            cluster_names.append('Frequent Buyers')
        else:
            cluster_names.append('Occasional Buyers')
    
    cluster_analysis['segment_name'] = cluster_names
    
    return cluster_analysis


def plot_clusters(df):
    """Plot cluster results"""
    import os
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(script_dir, 'data/processed')
    os.makedirs(processed_dir, exist_ok=True)
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Plot 1: Monetary vs Frequency
    sns.scatterplot(data=df, x='frequency', y='monetary', hue='cluster', palette='viridis', ax=axes[0, 0])
    axes[0, 0].set_title('Monetary vs Frequency by Cluster')
    axes[0, 0].set_xlabel('Frequency')
    axes[0, 0].set_ylabel('Monetary')
    
    # Plot 2: Recency vs Monetary
    sns.scatterplot(data=df, x='recency_days', y='monetary', hue='cluster', palette='viridis', ax=axes[0, 1])
    axes[0, 1].set_title('Recency vs Monetary by Cluster')
    axes[0, 1].set_xlabel('Recency (Days)')
    axes[0, 1].set_ylabel('Monetary')
    
    # Plot 3: Cluster distribution
    cluster_counts = df['cluster'].value_counts().sort_index()
    axes[1, 0].bar(cluster_counts.index, cluster_counts.values)
    axes[1, 0].set_title('Customer Distribution by Cluster')
    axes[1, 0].set_xlabel('Cluster')
    axes[1, 0].set_ylabel('Customer Count')
    
    # Plot 4: Average metrics by cluster
    cluster_avg = df.groupby('cluster')[['recency_days', 'frequency', 'monetary']].mean()
    cluster_avg.plot(kind='bar', ax=axes[1, 1])
    axes[1, 1].set_title('Average Metrics by Cluster')
    axes[1, 1].set_xlabel('Cluster')
    axes[1, 1].legend(['Recency', 'Frequency', 'Monetary'])
    
    plt.tight_layout()
    plt.savefig(os.path.join(processed_dir, 'clustering_results.png'), dpi=150)
    print("Clustering plot saved to data/processed/clustering_results.png")


def save_clustering_results(df, cluster_analysis):
    """Save clustering results to CSV"""
    import os
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(script_dir, 'data/processed')
    os.makedirs(processed_dir, exist_ok=True)
    
    df.to_csv(os.path.join(processed_dir, 'customer_clusters.csv'), index=False)
    cluster_analysis.to_csv(os.path.join(processed_dir, 'cluster_analysis.csv'))
    print("Clustering results saved to data/processed/")


def main():
    """Main clustering function"""
    print("Starting customer segmentation...")
    
    # Get RFM data
    df = get_customer_rfm_data()
    print(f"Loaded {len(df)} customers for analysis")
    
    # Perform clustering
    df_clustered, kmeans = perform_rfm_clustering(df, n_clusters=4)
    
    if df_clustered is not None:
        # Analyze clusters
        cluster_analysis = analyze_clusters(df_clustered)
        
        print("\nCluster Analysis:")
        print(cluster_analysis)
        
        # Plot results
        plot_clusters(df_clustered)
        
        # Save results
        save_clustering_results(df_clustered, cluster_analysis)
        
        print("\nCustomer segmentation complete!")
    else:
        print("Clustering failed")


if __name__ == "__main__":
    main()
