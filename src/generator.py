import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_climate_data(years=50, region='Global', scenario='Default', output_path='data/climate_data.csv'):
    """
    Generates a realistic synthetic climate dataset with regional and scenario variations.
    """
    print(f"--- Generating {years} years of {region} climate data ({scenario} scenario) ---")
    
    # 1. Setup Date Range
    start_date = datetime(1975, 1, 1)
    end_date = start_date + timedelta(days=years*365.25)
    date_rng = pd.date_range(start=start_date, end=end_date, freq='ME')
    n_samples = len(date_rng)
    
    # 2. Regional Parameters
    config = {
        'Global':   {'base_temp': 14.5, 'trend': 0.025, 'precip': 80, 'seasonal_amp': 10},
        'Tropical': {'base_temp': 26.5, 'trend': 0.015, 'precip': 180, 'seasonal_amp': 2},
        'Arctic':   {'base_temp': -15.0, 'trend': 0.06, 'precip': 20, 'seasonal_amp': 25},
        'Temperate':{'base_temp': 12.0, 'trend': 0.02, 'precip': 60, 'seasonal_amp': 15}
    }
    
    c = config.get(region, config['Global'])
    month_indices = date_rng.month
    
    # 3. Temperature Simulation
    seasonal_effect = c['seasonal_amp'] * np.sin(2 * np.pi * (month_indices - 1) / 12)
    noise = np.random.normal(0, 0.6, n_samples)
    
    # Trend Logic based on Scenario
    trend_vals = np.arange(n_samples) * (c['trend'] / 12)
    
    if scenario == 'High Emissions':
        # Accelerating trend (quadratic)
        trend_vals = trend_vals * (1 + np.linspace(0, 1, n_samples))
    elif scenario == 'Mitigation':
        # Trend plateaus after 2024 (roughly sample 580)
        mitigation_point = 588 # 12 months * 49 years
        if n_samples > mitigation_point:
            trend_vals[mitigation_point:] = trend_vals[mitigation_point]
            
    temperature = c['base_temp'] + trend_vals + seasonal_effect + noise
    
    # 4. Precipitation
    rainfall = np.random.gamma(shape=2, scale=c['precip']/2, size=n_samples)
    rainfall = rainfall + (c['precip']/2) * np.cos(2 * np.pi * (month_indices - 1) / 12)
    rainfall = np.maximum(5, rainfall)
    
    # 5. CO2 Concentration
    co2_base = 330
    co2_growth = 0.005 if scenario != 'High Emissions' else 0.008
    co2_concentration = co2_base * np.exp(np.arange(n_samples) * (co2_growth/12))
    
    # 6. Create DataFrame
    df = pd.DataFrame({
        'Date': date_rng,
        'Temperature_C': np.round(temperature, 2),
        'Precipitation_mm': np.round(rainfall, 2),
        'CO2_ppm': np.round(co2_concentration, 2),
        'Humidity_pct': np.random.randint(30, 95, size=n_samples)
    })
    
    # Add anomaly flags for later use
    mean_temp = df['Temperature_C'].mean()
    std_temp = df['Temperature_C'].std()
    df['Is_Anomaly'] = (np.abs(df['Temperature_C'] - mean_temp) > 2.5 * std_temp).astype(int)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    return df

if __name__ == "__main__":
    generate_climate_data()
