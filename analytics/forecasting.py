"""
Revenue Forecasting using Prophet
Predicts future revenue based on historical data
"""

import pandas as pd
from sqlalchemy import create_engine, text
import os
from prophet import Prophet
import matplotlib.pyplot as plt


def get_sales_data():
    """Fetch sales data from database"""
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
    SELECT 
        d.date as ds,
        SUM(f.revenue) as y
    FROM fact_sales f
    JOIN dim_date d ON f.date_id = d.date_id
    GROUP BY d.date
    ORDER BY d.date
    """
    
    df = pd.read_sql(query, engine)
    engine.dispose()
    
    return df


def forecast_revenue(df, periods=90):
    """Forecast revenue using Prophet"""
    if df.empty:
        print("No data available for forecasting")
        return None, None
    
    # Initialize Prophet model
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        seasonality_mode='multiplicative'
    )
    
    # Fit model
    model.fit(df)
    
    # Create future dates
    future = model.make_future_dataframe(periods=periods)
    
    # Make predictions
    forecast = model.predict(future)
    
    return model, forecast


def plot_forecast(model, forecast):
    """Plot forecast results"""
    import os
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(script_dir, 'data/processed')
    os.makedirs(processed_dir, exist_ok=True)
    
    fig1 = model.plot(forecast)
    plt.title('Revenue Forecast')
    plt.xlabel('Date')
    plt.ylabel('Revenue')
    plt.tight_layout()
    plt.savefig(os.path.join(processed_dir, 'forecast_plot.png'), dpi=150)
    print("Forecast plot saved to data/processed/forecast_plot.png")
    
    fig2 = model.plot_components(forecast)
    plt.tight_layout()
    plt.savefig(os.path.join(processed_dir, 'forecast_components.png'), dpi=150)
    print("Forecast components saved to data/processed/forecast_components.png")


def save_forecast_results(forecast):
    """Save forecast results to CSV"""
    import os
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    processed_dir = os.path.join(script_dir, 'data/processed')
    os.makedirs(processed_dir, exist_ok=True)
    
    # Save only future predictions
    future_forecast = forecast[forecast['ds'] > forecast['ds'].max() - pd.Timedelta(days=90)]
    future_forecast.to_csv(os.path.join(processed_dir, 'forecast_results.csv'), index=False)
    print("Forecast results saved to data/processed/forecast_results.csv")


def main():
    """Main forecasting function"""
    print("Starting revenue forecasting...")
    
    # Get data
    df = get_sales_data()
    print(f"Loaded {len(df)} days of sales data")
    
    # Forecast
    model, forecast = forecast_revenue(df, periods=90)
    
    if model is not None:
        # Plot results
        plot_forecast(model, forecast)
        
        # Save results
        save_forecast_results(forecast)
        
        # Print summary
        print("\nForecast Summary:")
        print(f"Historical data period: {df['ds'].min()} to {df['ds'].max()}")
        print(f"Forecast period: {forecast['ds'].min()} to {forecast['ds'].max()}")
        print(f"Total forecasted revenue (next 90 days): ${forecast[forecast['ds'] > df['ds'].max()]['yhat'].sum():,.2f}")
        
        print("\nForecasting complete!")
    else:
        print("Forecasting failed")


if __name__ == "__main__":
    main()
