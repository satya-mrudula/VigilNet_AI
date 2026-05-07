import streamlit as st
import pandas as pd
import numpy as np
import time
import sys
import os
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Add parent dir to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from detection_engine.engine import ThreatDetectionEngine
from alerts.alert_system import AlertSystem
from dataset.data_simulator import generate_simulated_data

# Page config
st.set_page_config(
    page_title="VigilNet AI Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), 'style.css')
    try:
        with open(css_path, 'r') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()

# Initialize Engine and Alert System
@st.cache_resource
def load_systems():
    engine = ThreatDetectionEngine()
    alert_sys = AlertSystem()
    return engine, alert_sys

engine, alert_sys = load_systems()

# Session State for History
if 'history' not in st.session_state:
    st.session_state.history = pd.DataFrame()
if 'is_running' not in st.session_state:
    st.session_state.is_running = False

# Sidebar
st.sidebar.title("🛡️ VIGILNET AI")
st.sidebar.markdown("### Threat Intelligence System")
st.sidebar.markdown("---")

run_simulation = st.sidebar.button("Start Live Feed" if not st.session_state.is_running else "Stop Live Feed")
if run_simulation:
    st.session_state.is_running = not st.session_state.is_running

st.sidebar.markdown("### System Status")
status_color = "🟢 Online" if st.session_state.is_running else "🔴 Offline"
st.sidebar.markdown(f"**Engine:** {status_color}")
if engine.rf_model is not None:
    st.sidebar.markdown("**Models:** 🟢 Loaded")
else:
    st.sidebar.markdown("**Models:** 🔴 Error (Run train_models.py)")

# Main Layout
st.title("VigilNet AI: Cyber Threat Intelligence")
st.markdown("Real-time network anomaly detection and attack classification.")

# Layout Columns
col1, col2, col3, col4 = st.columns(4)
metric_container = st.empty()

# Charts Containers
chart_col1, chart_col2 = st.columns([2, 1])
live_traffic_chart = chart_col1.empty()
threat_distribution_chart = chart_col2.empty()

# Table and Alerts
data_col1, data_col2 = st.columns([2, 1])
live_data_table = data_col1.empty()
alerts_container = data_col2.empty()

# Simulation Loop
if st.session_state.is_running:
    if engine.rf_model is None:
        st.error("Models not found! Please run `python models/train_models.py` first.")
        st.session_state.is_running = False
    else:
        while st.session_state.is_running:
            # Generate 1 new sample mimicking a live feed
            new_data_df = generate_simulated_data(num_samples=1)
            raw_dict = new_data_df.iloc[0].to_dict()
            
            # Process with engine
            result = engine.process_traffic(raw_dict)
            
            # Generate alert if necessary
            alert = alert_sys.generate_alert(result)
            
            # Update history
            new_row = pd.DataFrame([result])
            st.session_state.history = pd.concat([new_row, st.session_state.history]).head(100) # keep last 100
            
            df = st.session_state.history
            
            # Update Metrics
            with metric_container.container():
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Scanned", len(df))
                c2.metric("Active Threats", len(df[df['threat_level'].isin(['High', 'Critical'])]))
                c3.metric("Anomalies Detected", len(df[df['is_anomaly'] == True]))
                
                latest_score = df.iloc[0]['threat_score']
                c4.metric("Current Threat Score", f"{latest_score:.1f}")
            
            # Update Live Traffic Chart
            with live_traffic_chart.container():
                st.subheader("Live Threat Score Feed")
                if not df.empty:
                    fig = px.line(df, x='timestamp', y='threat_score', 
                                  color_discrete_sequence=['#3fb950'],
                                  template='plotly_dark')
                    fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300)
                    st.plotly_chart(fig, use_container_width=True)
                    
            # Update Threat Distribution
            with threat_distribution_chart.container():
                st.subheader("Attack Classification")
                if not df.empty:
                    counts = df['classification'].value_counts().reset_index()
                    counts.columns = ['Attack', 'Count']
                    fig2 = px.pie(counts, values='Count', names='Attack',
                                  hole=0.4, template='plotly_dark',
                                  color_discrete_sequence=px.colors.sequential.Reds_r)
                    fig2.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300)
                    st.plotly_chart(fig2, use_container_width=True)
                    
            # Update Data Table
            with live_data_table.container():
                st.subheader("Real-Time Network Feed")
                display_df = df[['timestamp', 'classification', 'threat_score', 'threat_level', 'is_anomaly']].copy()
                st.dataframe(display_df.head(10), use_container_width=True)
                
            # Update Alerts
            with alerts_container.container():
                st.subheader("Active Alerts")
                recent_alerts = alert_sys.get_recent_alerts(limit=5)
                for a in recent_alerts:
                    css_class = f"alert-{a['level'].lower()}"
                    st.markdown(f'<div class="alert-box {css_class}"><b>[{a["level"]}]</b> {a["message"]}<br><small>{a["timestamp"]}</small></div>', unsafe_allow_html=True)
                    
            time.sleep(1) # simulate 1-second interval feed

else:
    st.info("Live feed is stopped. Click 'Start Live Feed' in the sidebar to begin monitoring.")
    if not st.session_state.history.empty:
        # Display static history
        df = st.session_state.history
        
        with metric_container.container():
             c1, c2, c3, c4 = st.columns(4)
             c1.metric("Total Scanned", len(df))
             c2.metric("Active Threats", len(df[df['threat_level'].isin(['High', 'Critical'])]))
             c3.metric("Anomalies Detected", len(df[df['is_anomaly'] == True]))
             c4.metric("Current Threat Score", f"{df.iloc[0]['threat_score']:.1f}")
             
        with live_traffic_chart.container():
             st.subheader("Threat Score History")
             fig = px.line(df, x='timestamp', y='threat_score', template='plotly_dark')
             fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300)
             st.plotly_chart(fig, use_container_width=True)
             
        with data_col1:
             st.subheader("Scan History")
             st.dataframe(df[['timestamp', 'classification', 'threat_score', 'threat_level']], use_container_width=True)
             
        with alerts_container.container():
             st.subheader("Recent Alerts")
             recent_alerts = alert_sys.get_recent_alerts(limit=5)
             for a in recent_alerts:
                 css_class = f"alert-{a['level'].lower()}"
                 st.markdown(f'<div class="alert-box {css_class}"><b>[{a["level"]}]</b> {a["message"]}<br><small>{a["timestamp"]}</small></div>', unsafe_allow_html=True)
