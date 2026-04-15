import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.seasonal import seasonal_decompose
import scipy.stats as stats
import os

class ClimateAnalyzer:
    def __init__(self, data_path='data/climate_data.csv'):
        """
        Initializes the analyzer with the climate dataset.
        """
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Dataset not found at {data_path}")
            
        self.df = pd.read_csv(data_path)
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        self.df = self.df.sort_values('Date')
        
    def get_summary_stats(self):
        return self.df.describe()

    def detect_trends(self, feature='Temperature_C'):
        X = np.arange(len(self.df)).reshape(-1, 1)
        y = self.df[feature].values.reshape(-1, 1)
        
        model = LinearRegression()
        model.fit(X, y)
        
        slope = model.coef_[0][0]
        trend_line = model.predict(X)
        
        return {
            'slope_per_year': slope * 12,
            'intercept': model.intercept_[0],
            'trend_vals': trend_line.flatten(),
            'model': model
        }

    def detect_anomalies(self, feature='Temperature_C', threshold=2.5):
        z_scores = np.abs(stats.zscore(self.df[feature]))
        self.df[f'{feature}_ZScore'] = z_scores
        anomalies = self.df[z_scores > threshold].copy()
        return anomalies

    def decompose_time_series(self, feature='Temperature_C'):
        series = self.df.set_index('Date')[feature]
        result = seasonal_decompose(series, model='additive', period=12)
        return {
            'trend': result.trend,
            'seasonal': result.seasonal,
            'resid': result.resid
        }

    def generate_forecast(self, months=60, feature='Temperature_C'):
        """
        Predicts future values based on the calculated linear trend.
        """
        trend_data = self.detect_trends(feature)
        model = trend_data['model']
        
        # Determine starting point for X
        curr_len = len(self.df)
        X_future = np.arange(curr_len, curr_len + months).reshape(-1, 1)
        
        future_dates = pd.date_range(
            start=self.df['Date'].max() + pd.offsets.MonthEnd(1),
            periods=months,
            freq='ME'
        )
        
        predictions = model.predict(X_future).flatten()
        
        return pd.DataFrame({
            'Date': future_dates,
            f'{feature}_Forecast': np.round(predictions, 2)
        })

    def get_heatmap_data(self, feature='Temperature_C'):
        """
        Pivots data for a Year vs Month heatmap.
        """
        temp_df = self.df.copy()
        temp_df['Year'] = temp_df['Date'].dt.year
        temp_df['Month'] = temp_df['Date'].dt.month_name()
        
        # Define month order
        month_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                       'July', 'August', 'September', 'October', 'November', 'December']
        
        pivot_table = temp_df.pivot_table(index='Month', columns='Year', values=feature)
        pivot_table = pivot_table.reindex(month_order)
        
        return pivot_table

if __name__ == "__main__":
    analyzer = ClimateAnalyzer()
    forecast = analyzer.generate_forecast()
    print("--- 5 Year Forecast Preview ---")
    print(forecast.head())
