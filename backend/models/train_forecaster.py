import os
import json
import pandas as pd
import numpy as np
from datetime import datetime
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")

def train_forecaster(data_path='../../data/synthetic_transactions.csv', forecast_path='forecasts.json'):
    # Adjust path if run from project root
    if not os.path.exists(data_path):
        data_path = 'data/synthetic_transactions.csv'
        forecast_path = 'backend/models/forecasts.json'

    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Extract year-month
    df['YearMonth'] = df['Date'].dt.to_period('M')
    
    # Group by category and month
    monthly_data = df.groupby(['Category', 'YearMonth'])['Amount'].sum().reset_index()
    monthly_data['YearMonth'] = monthly_data['YearMonth'].dt.to_timestamp()
    
    categories = df['Category'].unique()
    forecasts = {}

    print("Training ARIMA models for each category...")
    for cat in categories:
        cat_data = monthly_data[monthly_data['Category'] == cat].sort_values('YearMonth')
        
        # Ensure we have a continuous time series
        if len(cat_data) < 3:
            # Not enough data, just take the mean
            forecasts[cat] = round(float(cat_data['Amount'].mean()), 2)
            continue
            
        cat_data.set_index('YearMonth', inplace=True)
        ts = cat_data['Amount']
        
        try:
            # Fit a simple ARIMA model (order p,d,q)
            # Since data is small (12 months), keep it simple: ARIMA(1,0,0) or moving average
            model = ARIMA(ts, order=(1, 0, 0))
            model_fit = model.fit()
            
            # Forecast next month (1 step)
            # if model fails to converge or errors, fall back to mean
            nxt = model_fit.forecast(steps=1)
            forecast = float(nxt.iloc[0])
            
            # Simple heuristic: if it predicts negative, set to average of last 3 months
            if forecast < 0:
                forecast = float(ts.tail(3).mean())
            
            forecasts[cat] = round(forecast, 2)
        except Exception as e:
            # Fallback to 3-month simple moving average
            forecasts[cat] = round(float(ts.tail(3).mean()), 2)

    # Save forecasts
    os.makedirs(os.path.dirname(forecast_path) if os.path.dirname(forecast_path) else '.', exist_ok=True)
    
    print(f"Saving forecasts to {forecast_path}...")
    with open(forecast_path, 'w') as f:
        json.dump(forecasts, f, indent=4)
        
    print("Done! Forecasts:", forecasts)

if __name__ == "__main__":
    train_forecaster()
