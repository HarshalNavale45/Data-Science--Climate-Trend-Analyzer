import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import scipy.stats as stats

# --- RESOLVE PATH FOR MODULE IMPORTS ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.analyzer import ClimateAnalyzer
from src.generator import generate_climate_data

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Climate Intelligence Hub",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- PREMIUM GLASSMORPHISM CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(rgba(14, 17, 23, 0.85), rgba(14, 17, 23, 0.85)), 
                    url('https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&q=80&w=2070');
        background-size: cover;
        background-attachment: fixed;
    }

    .stApp {
        background: transparent;
    }

    /* Glass Cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 20px !important;
        padding: 25px !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37) !important;
        transition: transform 0.3s ease;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border: 1px solid rgba(0, 212, 255, 0.4) !important;
    }

    .glass-panel {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 25px;
        padding: 30px;
        margin-bottom: 25px;
    }

    h1, h2, h3 {
        color: #ffffff !important;
        font-weight: 800 !important;
        letter-spacing: -1px !important;
    }

    .highlight-text {
        color: #00d4ff;
        font-weight: 700;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #0e1117;
    }
    ::-webkit-scrollbar-thumb {
        background: #333;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR CONTROL CENTER ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1835/1835102.png", width=80)
    st.title("🛰️ Climate Console")
    st.markdown("---")
    
    st.subheader("📍 Region Simulation")
    region = st.selectbox("Select Target Region", ["Global", "Tropical", "Arctic", "Temperate"])
    
    st.subheader("📉 Emission Scenario")
    scenario = st.radio("Choose Path", ["Default", "Mitigation", "High Emissions"])
    
    st.markdown("---")
    if st.button("🚀 Regenerate Analysis", use_container_width=True):
        with st.spinner("Generating Climate Matrix..."):
            generate_climate_data(region=region, scenario=scenario)
            st.cache_data.clear()
            st.success("Simulation Updated!")

# --- DATA LOADING ---
@st.cache_data
def get_analysis_bundle():
    analyzer = ClimateAnalyzer()
    df = analyzer.df
    trend_info = analyzer.detect_trends()
    anomalies = analyzer.detect_anomalies()
    forecast_df = analyzer.generate_forecast(months=120) # 10 Year Forecast
    heatmap_df = analyzer.get_heatmap_data()
    return analyzer, df, trend_info, anomalies, forecast_df, heatmap_df

try:
    analyzer, df, trend, anomalies, forecast, heatmap = get_analysis_bundle()
except:
    generate_climate_data()
    analyzer, df, trend, anomalies, forecast, heatmap = get_analysis_bundle()

# --- MAIN DASHBOARD INTERFACE ---

# Header
col_h1, col_h2 = st.columns([2, 1])
with col_h1:
    st.title(f"{region} Climate Intelligence Hub")
    st.markdown(f"Status: <span class='highlight-text'>Analytical Matrix Active</span> | Mode: <span class='highlight-text'>{scenario}</span>", unsafe_allow_html=True)

# Top Metrics
st.markdown("<br>", unsafe_allow_html=True)
m1, m2, m3, m4 = st.columns(4)

last_temp = df['Temperature_C'].iloc[-1]
base_temp = df['Temperature_C'].iloc[0]
temp_delta = last_temp - base_temp

m1.metric("Current Avg Temp", f"{last_temp}°C", f"{temp_delta:+.2f}°C vs Base")
m2.metric("Warming Velocity", f"{trend['slope_per_year']:.3f}°C/yr", "Critical Trend")
m3.metric("CO2 Concentration", f"{df['CO2_ppm'].iloc[-1]:.0f} ppm", "Rising")
m4.metric("Volatility Index", f"{len(anomalies)} Events", "Extreme")

st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
# Main Analytical Tabs (Combined for simplicity)
tab_main, tab_forecast, tab_heatmap, tab_co2, tab_precip = st.tabs([
    "📊 Trends", "🔮 Forecast", "🔥 Heatmap", "🌫️ CO2 Link", "💧 Precipitation"
])

with tab_main:
    st.subheader("Temperature Trend & Anomaly Analysis")
    fig = go.Figure()
    # Historical Data
    fig.add_trace(go.Scatter(
        x=df['Date'], y=df['Temperature_C'],
        mode='lines', name='Observed Temperature',
        line=dict(color='rgba(255, 255, 255, 0.4)', width=1)
    ))
    # Regression Trend
    fig.add_trace(go.Scatter(
        x=df['Date'], y=trend['trend_vals'],
        name='Linear Trend Line',
        line=dict(color='#00d4ff', width=3, dash='dash')
    ))
    # Anomaly Markers
    fig.add_trace(go.Scatter(
        x=anomalies['Date'], y=anomalies['Temperature_C'],
        mode='markers', name='Climate Anomalies',
        marker=dict(color='#ff4b4b', size=10, symbol='circle-open', line=dict(width=2))
    ))
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        height=500,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig, use_container_width=True)

with tab_forecast:
    st.subheader("10-Year Climatic Projection")
    st.info("Projecting future climatic states based on current warming velocity and systemic inertia.")
    
    fig_forecast = go.Figure()
    fig_forecast.add_trace(go.Scatter(
        x=df['Date'].tail(120), y=df['Temperature_C'].tail(120),
        name="Recent History", line=dict(color='rgba(255, 255, 255, 0.5)')
    ))
    fig_forecast.add_trace(go.Scatter(
        x=forecast['Date'], y=forecast['Temperature_C_Forecast'],
        name="Projected Path", line=dict(color='#00ff88', width=4, dash='dot')
    ))
    fig_forecast.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=500)
    st.plotly_chart(fig_forecast, use_container_width=True)

with tab_heatmap:
    st.subheader("Monthly Anomaly Distribution")
    fig_heat = px.imshow(
        heatmap,
        labels=dict(x="Year", y="Month", color="Temp (°C)"),
        color_continuous_scale='RdBu_r',
        aspect="auto"
    )
    fig_heat.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=500)
    st.plotly_chart(fig_heat, use_container_width=True)

with tab_co2:
    st.subheader("🌫️ Atmospheric CO2 Correlation")
    fig_corr = px.scatter(
        df, x='CO2_ppm', y='Temperature_C',
        color='Temperature_C', color_continuous_scale='Plasma',
        trendline="ols"
    )
    fig_corr.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=500)
    st.plotly_chart(fig_corr, use_container_width=True)

with tab_precip:
    st.subheader("💧 Precipitation Volatility Cycle")
    decomp = analyzer.decompose_time_series(feature='Precipitation_mm')
    fig_precip = px.line(decomp['seasonal'].head(24), title="Annual Rainfall Cycle", color_discrete_sequence=['#4b96ff'])
    fig_precip.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=500)
    st.plotly_chart(fig_precip, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)

# Detailed Insights
st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
st.subheader("🛰️ System Intelligence Report")
st.write(f"Comprehensive analysis of the **{region}** environment under a **{scenario}** paradigm reveals a systemic warming of **{trend['slope_per_year']:.4f}°C** per annum.")
cols = st.columns(3)
with cols[0]:
    st.write("**Forecast Insight:** Temperatures are expected to exceed sustainable thresholds within the next decade if systemic inertia continues.")
with cols[1]:
    st.write(f"**Anomaly Alert:** {len(anomalies)} severe climatic spikes detected. Frequency of extreme events has shown a deviation of {stats.zscore(df['Temperature_C']).std():.2f} sigma.")
with cols[2]:
    if st.button("📥 Export Research Bundle"):
        st.download_button("Download CSV", df.to_csv(), "climate_data.csv", "text/csv")
st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<p style='text-align: center; color: rgba(255,255,255,0.3); font-size: 0.8rem;'>Climate Intelligence Hub | Advanced Data Science Portfolio | Designed for Recruiter Review</p>", unsafe_allow_html=True)
