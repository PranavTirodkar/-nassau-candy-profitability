import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import base64
from io import BytesIO
from datetime import datetime, timedelta
import json
from pathlib import Path
warnings.filterwarnings('ignore')

# Try to import PDF libraries
try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Page config
st.set_page_config(
    page_title="Nassau Candy - Product Line Profitability Analysis",
    page_icon="🍬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for theme
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'show_help' not in st.session_state:
    st.session_state.show_help = False

# Custom CSS for stunning UI
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
    }}
    
    .stApp {{
        background: {"linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%)" if st.session_state.theme == 'dark' else "linear-gradient(135deg, #f8fafc 0%, #e2e8f0 50%, #cbd5e1 100%)"};
        transition: background 0.3s ease;
    }}
    
    /* Theme variables */
    :root {{
        --bg-primary: {"#0f0f1a" if st.session_state.theme == 'dark' else "#ffffff"};
        --bg-secondary: {"#1a1a2e" if st.session_state.theme == 'dark' else "#f1f5f9"};
        --bg-card: {"#1e1e2e" if st.session_state.theme == 'dark' else "#ffffff"};
        --bg-card-hover: {"#25253a" if st.session_state.theme == 'dark' else "#f8fafc"};
        --border-color: {"#2a2a3e" if st.session_state.theme == 'dark' else "#e2e8f0"};
        --text-primary: {"#ffffff" if st.session_state.theme == 'dark' else "#0f172a"};
        --text-secondary: {"#a0a0b0" if st.session_state.theme == 'dark' else "#64748b"};
        --text-muted: {"#8888a0" if st.session_state.theme == 'dark' else "#94a3b8"};
        --accent-primary: #ff6b35;
        --accent-secondary: #f7931e;
        --accent-success: #00d4aa;
        --accent-warning: #f7931e;
        --accent-danger: #ff4757;
        --shadow-sm: 0 2px 8px rgba(0,0,0,{"0.3" if st.session_state.theme == 'dark' else "0.1"});
        --shadow-md: 0 8px 32px rgba(0,0,0,{"0.3" if st.session_state.theme == 'dark' else "0.15"});
        --shadow-lg: 0 16px 48px rgba(0,0,0,{"0.4" if st.session_state.theme == 'dark' else "0.2"});
        --glass-bg: {"rgba(30,30,46,0.8)" if st.session_state.theme == 'dark' else "rgba(255,255,255,0.8)"};
        --glass-border: {"rgba(42,42,62,0.5)" if st.session_state.theme == 'dark' else "rgba(226,232,240,0.5)"};
    }}
    
    /* Header styling */
    .main-header {{
        background: linear-gradient(90deg, #ff6b35 0%, #f7931e 50%, #ffd200 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }}
    
    .sub-header {{
        color: var(--text-secondary);
        font-size: 1.2rem;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }}
    
    /* Metric cards */
    .metric-card {{
        background: linear-gradient(145deg, var(--bg-card) 0%, var(--bg-card-hover) 100%);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: var(--shadow-md);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }}
    
    .metric-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary));
        opacity: 0;
        transition: opacity 0.3s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-4px);
        box-shadow: var(--shadow-lg);
        border-color: var(--accent-primary);
    }}
    
    .metric-card:hover::before {{
        opacity: 1;
    }}
    
    .metric-value {{
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, var(--accent-primary) 0%, var(--accent-secondary) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        line-height: 1.2;
    }}
    
    .metric-label {{
        color: var(--text-muted);
        font-size: 0.875rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.5rem;
    }}
    
    .metric-delta {{
        font-size: 0.875rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }}
    
    .delta-positive {{ color: var(--accent-success); }}
    .delta-negative {{ color: var(--accent-danger); }}
    
    /* Section headers */
    .section-header {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid var(--border-color);
    }}
    
    .section-icon {{
        width: 40px;
        height: 40px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
    }}
    
    .section-title {{
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text-primary);
        letter-spacing: -0.01em;
    }}
    
    /* Sidebar styling */
    .css-1d391kg {{
        background: linear-gradient(180deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
        border-right: 1px solid var(--border-color);
    }}
    
    .filter-section {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
    }}
    
    .filter-title {{
        color: var(--accent-primary);
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.75rem;
    }}
    
    /* Chart containers */
    .chart-container {{
        background: linear-gradient(145deg, var(--bg-card) 0%, var(--bg-card-hover) 100%);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: var(--shadow-md);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }}
    
    .chart-container:hover {{
        border-color: rgba(255, 107, 53, 0.3);
        box-shadow: var(--shadow-lg);
    }}
    
    /* Dataframe styling */
    .stDataFrame {{
        background: var(--bg-card);
        border-radius: 12px;
        border: 1px solid var(--border-color);
    }}
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: var(--bg-card);
        border-radius: 12px;
        padding: 4px;
        border: 1px solid var(--border-color);
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        border-radius: 8px;
        color: var(--text-muted);
        font-weight: 500;
        padding: 0.75rem 1.5rem;
        transition: all 0.2s ease;
    }}
    
    .stTabs [aria-selected="true"] {{
        background: linear-gradient(90deg, var(--accent-primary) 0%, var(--accent-secondary) 100%);
        color: white;
    }}
    
    /* Selectbox, slider styling */
    .stSelectbox > div > div {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 8px;
    }}
    
    .stSlider > div > div > div {{
        color: var(--accent-primary);
    }}
    
    /* Info boxes */
    .insight-box {{
        background: linear-gradient(135deg, rgba(255, 107, 53, 0.1) 0%, rgba(247, 147, 30, 0.1) 100%);
        border: 1px solid rgba(255, 107, 53, 0.3);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        border-left: 4px solid var(--accent-primary);
    }}
    
    .insight-title {{
        color: var(--accent-primary);
        font-weight: 700;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }}
    
    .insight-text {{
        color: var(--text-secondary);
        font-size: 0.95rem;
        line-height: 1.6;
    }}
    
    /* Product cards */
    .product-card {{
        background: linear-gradient(145deg, var(--bg-card) 0%, var(--bg-card-hover) 100%);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        transition: all 0.2s ease;
    }}
    
    .product-card:hover {{
        border-color: var(--accent-primary);
        transform: translateX(4px);
    }}
    
    .product-name {{
        font-weight: 600;
        color: var(--text-primary);
        font-size: 1rem;
        margin-bottom: 0.25rem;
    }}
    
    .product-division {{
        color: var(--accent-primary);
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    
    .product-metrics {{
        display: flex;
        gap: 1rem;
        margin-top: 0.75rem;
        font-size: 0.875rem;
        flex-wrap: wrap;
    }}
    
    .product-metric {{
        color: var(--text-muted);
    }}
    
    .product-metric-value {{
        color: var(--text-primary);
        font-weight: 600;
    }}
    
    /* Risk badges */
    .risk-badge {{
        display: inline-block;
        padding: 0.25rem 0.625rem;
        border-radius: 20px;
        font-size: 0.625rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    
    .risk-critical {{ background: rgba(255, 71, 87, 0.2); color: var(--accent-danger); border: 1px solid rgba(255, 71, 87, 0.3); }}
    .risk-high {{ background: rgba(255, 107, 53, 0.2); color: var(--accent-primary); border: 1px solid rgba(255, 107, 53, 0.3); }}
    .risk-medium {{ background: rgba(247, 147, 30, 0.2); color: var(--accent-warning); border: 1px solid rgba(247, 147, 30, 0.3); }}
    .risk-low {{ background: rgba(0, 212, 170, 0.2); color: var(--accent-success); border: 1px solid rgba(0, 212, 170, 0.3); }}
    .risk-healthy {{ background: rgba(0, 212, 170, 0.15); color: var(--accent-success); border: 1px solid rgba(0, 212, 170, 0.2); }}
    
    /* Factory cards */
    .factory-card {{
        background: linear-gradient(145deg, var(--bg-card) 0%, var(--bg-card-hover) 100%);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        text-align: center;
    }}
    
    .factory-name {{
        font-weight: 700;
        color: var(--text-primary);
        font-size: 1.1rem;
        margin-bottom: 0.25rem;
    }}
    
    .factory-location {{
        color: var(--text-muted);
        font-size: 0.8rem;
    }}
    
    /* Animation */
    @keyframes fadeInUp {{
        from {{ opacity: 0; transform: translateY(20px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    
    @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.5; }}
    }}
    
    @keyframes shimmer {{
        0% {{ background-position: -200% 0; }}
        100% {{ background-position: 200% 0; }}
    }}
    
    .animate-in {{
        animation: fadeInUp 0.6s ease forwards;
    }}
    
    .skeleton {{
        background: linear-gradient(90deg, var(--border-color) 25%, var(--bg-card-hover) 50%, var(--border-color) 75%);
        background-size: 200% 100%;
        animation: shimmer 1.5s infinite;
        border-radius: 8px;
    }}
    
    /* Pulse animation for critical alerts */
    .pulse-alert {{
        animation: pulse 2s infinite;
    }}
    
    /* Scrollbar */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}
    ::-webkit-scrollbar-track {{
        background: var(--bg-primary);
    }}
    ::-webkit-scrollbar-thumb {{
        background: var(--border-color);
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: var(--accent-primary);
    }}
    
    /* Theme toggle button */
    .theme-toggle {{
        position: fixed;
        top: 1rem;
        right: 1rem;
        z-index: 1000;
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 0.5rem 1rem;
        cursor: pointer;
        box-shadow: var(--shadow-md);
        backdrop-filter: blur(10px);
    }}
    
    /* Alert banner */
    .alert-banner {{
        background: linear-gradient(90deg, rgba(255, 71, 87, 0.15) 0%, rgba(255, 107, 53, 0.15) 100%);
        border: 1px solid rgba(255, 71, 87, 0.3);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        animation: slideDown 0.5s ease;
    }}
    
    @keyframes slideDown {{
        from {{ opacity: 0; transform: translateY(-20px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    
    .alert-icon {{
        font-size: 1.5rem;
    }}
    
    .alert-content {{
        flex: 1;
    }}
    
    .alert-title {{
        color: var(--accent-danger);
        font-weight: 700;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    
    .alert-text {{
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-top: 0.25rem;
    }}
    
    /* Export button */
    .export-btn {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        padding: 0.5rem 1rem;
        color: var(--text-primary);
        font-size: 0.75rem;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s ease;
    }}
    
    .export-btn:hover {{
        border-color: var(--accent-primary);
        background: var(--bg-card-hover);
    }}
    
    /* Comparison badge */
    .comparison-badge {{
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.25rem 0.5rem;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
    }}
    
    .comparison-positive {{
        background: rgba(0, 212, 170, 0.15);
        color: var(--accent-success);
    }}
    
    .comparison-negative {{
        background: rgba(255, 71, 87, 0.15);
        color: var(--accent-danger);
    }}
    
    /* Progress ring for Pareto */
    .progress-ring {{
        transform: rotate(-90deg);
    }}
    
    .progress-ring-circle {{
        transition: stroke-dashoffset 1s ease;
    }}
    
    /* Help tooltip */
    .help-tooltip {{
        position: relative;
        display: inline-block;
        cursor: help;
    }}
    
    .help-tooltip .tooltip-text {{
        visibility: hidden;
        width: 250px;
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        color: var(--text-secondary);
        text-align: left;
        border-radius: 8px;
        padding: 0.75rem;
        position: absolute;
        z-index: 100;
        bottom: 125%;
        left: 50%;
        transform: translateX(-50%);
        opacity: 0;
        transition: opacity 0.3s;
        font-size: 0.75rem;
        line-height: 1.5;
        box-shadow: var(--shadow-md);
    }}
    
    .help-tooltip:hover .tooltip-text {{
        visibility: visible;
        opacity: 1;
    }}
    
    /* Keyboard shortcut hint */
    .shortcut-hint {{
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.125rem 0.375rem;
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 4px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        color: var(--text-muted);
    }}
    
    /* Data freshness indicator */
    .freshness-indicator {{
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        padding: 0.375rem 0.75rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
    }}
    
    .freshness-fresh {{
        background: rgba(0, 212, 170, 0.15);
        color: var(--accent-success);
    }}
    
    .freshness-stale {{
        background: rgba(247, 147, 30, 0.15);
        color: var(--accent-warning);
    }}
    
    /* Glassmorphism card */
    .glass-card {{
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        backdrop-filter: blur(20px);
        padding: 1.5rem;
    }}
    
    /* Responsive grid */
    @media (max-width: 1200px) {{
        .metric-card {{ padding: 1.25rem; }}
        .metric-value {{ font-size: 2rem; }}
    }}
    
    @media (max-width: 768px) {{
        .main-header {{ font-size: 2rem; }}
        .section-title {{ font-size: 1.25rem; }}
        .chart-container {{ padding: 1rem; }}
        .product-metrics {{ flex-direction: column; gap: 0.5rem; }}
    }}
    
    /* What-If Simulator */
    .simulator-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }}
    
    .simulator-row {{
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1rem;
        flex-wrap: wrap;
    }}
    
    .simulator-input {{
        flex: 1;
        min-width: 200px;
    }}
    
    .simulator-result {{
        background: linear-gradient(135deg, rgba(0, 212, 170, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%);
        border: 1px solid rgba(0, 212, 170, 0.3);
        border-radius: 10px;
        padding: 1rem 1.5rem;
        margin-top: 1rem;
    }}
    
    .simulator-metric {{
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        margin-right: 2rem;
    }}
    
    .simulator-label {{
        color: var(--text-muted);
        font-size: 0.8rem;
    }}
    
    .simulator-value {{
        font-weight: 700;
        font-size: 1.25rem;
        color: var(--text-primary);
    }}
    
    .simulator-delta {{
        font-size: 0.875rem;
        font-weight: 600;
        padding: 0.125rem 0.5rem;
        border-radius: 4px;
    }}
    
    /* SKU Scorecard */
    .sku-scorecard {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        overflow: hidden;
    }}
    
    .sku-scorecard-header {{
        background: var(--bg-secondary);
        border-bottom: 1px solid var(--border-color);
        padding: 1rem 1.5rem;
        font-weight: 600;
        color: var(--text-primary);
        display: grid;
        grid-template-columns: 2fr 1fr 1fr 1fr 1fr 1fr 1.5fr;
        gap: 1rem;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-muted);
    }}
    
    .sku-scorecard-row {{
        display: grid;
        grid-template-columns: 2fr 1fr 1fr 1fr 1fr 1fr 1.5fr;
        gap: 1rem;
        padding: 1rem 1.5rem;
        border-bottom: 1px solid var(--border-color);
        align-items: center;
        transition: background 0.2s;
    }}
    
    .sku-scorecard-row:hover {{
        background: var(--bg-card-hover);
    }}
    
    .sku-name-cell {{
        font-weight: 600;
        color: var(--text-primary);
    }}
    
    .sku-division {{
        font-size: 0.7rem;
        color: var(--text-muted);
        text-transform: uppercase;
    }}
    
    .sku-metric-cell {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.875rem;
        color: var(--text-primary);
    }}
    
    .sku-recommendation {{
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        padding: 0.375rem 0.75rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
    }}
    
    .rec-keep {{ background: rgba(0, 212, 170, 0.15); color: var(--accent-success); border: 1px solid rgba(0, 212, 170, 0.3); }}
    .rec-optimize {{ background: rgba(247, 147, 30, 0.15); color: var(--accent-warning); border: 1px solid rgba(247, 147, 30, 0.3); }}
    .rec-kill {{ background: rgba(255, 71, 87, 0.15); color: var(--accent-danger); border: 1px solid rgba(255, 71, 87, 0.3); }}
    
    /* Inventory Card */
    .inventory-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }}
    
    .inventory-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid var(--border-color);
    }}
    
    .inventory-title {{
        font-weight: 600;
        color: var(--text-primary);
    }}
    
    .inventory-status {{
        display: inline-flex;
        align-items: center;
        gap: 0.375rem;
        padding: 0.25rem 0.625rem;
        border-radius: 20px;
        font-size: 0.625rem;
        font-weight: 700;
        text-transform: uppercase;
    }}
    
    .status-healthy {{ background: rgba(0, 212, 170, 0.15); color: var(--accent-success); }}
    .status-watch {{ background: rgba(247, 147, 30, 0.15); color: var(--accent-warning); }}
    .status-critical {{ background: rgba(255, 71, 87, 0.15); color: var(--accent-danger); }}
    
    /* Budget Variance */
    .variance-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }}
    
    .variance-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.75rem 0;
        border-bottom: 1px solid var(--border-color);
    }}
    
    .variance-row:last-child {{ border-bottom: none; }}
    
    .variance-label {{
        color: var(--text-secondary);
        font-size: 0.875rem;
    }}
    
    .variance-values {{
        display: flex;
        gap: 1.5rem;
        align-items: center;
    }}
    
    .variance-value {{
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
    }}
    
    .variance-pct {{
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 600;
    }}
    
    .variance-favorable {{ background: rgba(0, 212, 170, 0.15); color: var(--accent-success); }}
    .variance-unfavorable {{ background: rgba(255, 71, 87, 0.15); color: var(--accent-danger); }}
    
    /* Alert Config */
    .alert-config-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }}
    
    .alert-rule {{
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 0.75rem;
        background: var(--bg-secondary);
        border-radius: 8px;
        margin-bottom: 0.75rem;
    }}
    
    .alert-rule-input {{
        flex: 1;
    }}
    
    /* PDF Export Button */
    .pdf-export-btn {{
        background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary));
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 0.875rem;
        cursor: pointer;
        transition: all 0.2s ease;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }}
    
    .pdf-export-btn:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(255, 107, 53, 0.4);
    }}
    
    .pdf-export-btn:disabled {{
        opacity: 0.5;
        cursor: not-allowed;
        transform: none;
    }}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load all precomputed metrics."""
    # Try multiple possible base paths for different deployment environments
    possible_paths = [
        Path(__file__).parent,           # Same directory as script (Streamlit Cloud, local)
        Path.cwd(),                       # Current working directory (Render, Railway)
        Path(__file__).parent.parent,     # Parent directory (if script in subfolder)
    ]
    
    base_path = None
    for path in possible_paths:
        if (path / "cleaned_data.csv").exists():
            base_path = path
            break
    
    if base_path is None:
        # Fallback: try current directory anyway (will show proper error)
        base_path = Path.cwd()
    
    df = pd.read_csv(base_path / "cleaned_data.csv")
    df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
    df['Ship Date'] = pd.to_datetime(df['Ship Date'], errors='coerce')
    product_metrics = pd.read_csv(base_path / "product_metrics.csv")
    division_metrics = pd.read_csv(base_path / "division_metrics.csv")
    pareto_metrics = pd.read_csv(base_path / "pareto_metrics.csv")
    cost_diagnostics = pd.read_csv(base_path / "cost_diagnostics.csv")
    region_metrics = pd.read_csv(base_path / "region_metrics.csv")
    state_metrics = pd.read_csv(base_path / "state_metrics.csv")
    monthly = pd.read_csv(base_path / "monthly_metrics.csv")
    quarterly = pd.read_csv(base_path / "quarterly_metrics.csv")
    return df, product_metrics, division_metrics, pareto_metrics, cost_diagnostics, region_metrics, state_metrics, monthly, quarterly

def get_risk_class(flags):
    """Determine risk badge class from flags."""
    if 'Critical Margin Risk' in str(flags):
        return 'risk-critical'
    elif 'Negative Unit Profit' in str(flags):
        return 'risk-critical'
    elif 'Low Margin' in str(flags) and 'Cost Heavy' in str(flags):
        return 'risk-high'
    elif 'Low Margin' in str(flags):
        return 'risk-medium'
    elif 'Cost Heavy' in str(flags):
        return 'risk-medium'
    else:
        return 'risk-healthy'

def render_metric_card(label, value, delta=None, delta_color="positive"):
    """Render a styled metric card."""
    delta_html = ""
    if delta is not None:
        delta_class = "delta-positive" if delta_color == "positive" else "delta-negative"
        delta_html = f'<div class="metric-delta {delta_class}">{delta}</div>'
    
    return f"""
    <div class="metric-card animate-in">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
        {delta_html}
    </div>
    """

def create_kpi_row(df, product_metrics, division_metrics, prev_df=None):
    """Create KPI metric cards with optional period comparison."""
    total_revenue = df['Sales'].sum()
    total_profit = df['Gross Profit'].sum()
    avg_margin = (total_profit / total_revenue) * 100
    total_products = product_metrics['Product ID'].nunique()
    total_orders = df['Order ID'].nunique()
    total_units = df['Units'].sum()
    
    # Calculate comparison if previous period data provided
    def get_delta(current, previous):
        if previous is None or previous == 0:
            return None, "positive"
        delta_pct = ((current - previous) / previous) * 100
        return f"{delta_pct:+.1f}%", "positive" if delta_pct >= 0 else "negative"
    
    prev_revenue = prev_df['Sales'].sum() if prev_df is not None else None
    prev_profit = prev_df['Gross Profit'].sum() if prev_df is not None else None
    prev_margin = (prev_profit / prev_revenue * 100) if prev_df is not None and prev_revenue > 0 else None
    
    rev_delta, rev_color = get_delta(total_revenue, prev_revenue)
    prof_delta, prof_color = get_delta(total_profit, prev_profit)
    margin_delta, margin_color = get_delta(avg_margin, prev_margin)
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.markdown(render_metric_card("Total Revenue", f"${total_revenue:,.0f}", rev_delta, rev_color), unsafe_allow_html=True)
    with col2:
        st.markdown(render_metric_card("Total Gross Profit", f"${total_profit:,.0f}", prof_delta, prof_color), unsafe_allow_html=True)
    with col3:
        st.markdown(render_metric_card("Overall Margin", f"{avg_margin:.1f}%", margin_delta, margin_color), unsafe_allow_html=True)
    with col4:
        st.markdown(render_metric_card("Active Products", f"{total_products}"), unsafe_allow_html=True)
    with col5:
        st.markdown(render_metric_card("Total Orders", f"{total_orders:,}"), unsafe_allow_html=True)
    with col6:
        st.markdown(render_metric_card("Units Sold", f"{total_units:,.0f}"), unsafe_allow_html=True)

def product_profitability_tab(df, product_metrics, cost_diagnostics, selected_division, margin_threshold, search_term):
    """Product Profitability Overview tab."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #ff6b35, #f7931e);">📊</span><span class="section-title">Product Profitability Overview</span></div>', unsafe_allow_html=True)
    
    # Filter product metrics
    filtered_products = product_metrics.copy()
    if selected_division != "All Divisions":
        filtered_products = filtered_products[filtered_products['Division'] == selected_division]
    if search_term:
        filtered_products = filtered_products[filtered_products['Product Name'].str.contains(search_term, case=False)]
    filtered_products = filtered_products[filtered_products['Gross Margin %'] >= margin_threshold]
    
    # Leaderboard
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 🏆 Margin Leaderboard - Top 15 by Gross Profit")
        
        top_products = filtered_products.nlargest(15, 'Gross Profit').sort_values('Gross Profit', ascending=True)
        
        fig = go.Figure()
        
        # Color mapping based on category
        color_map = {
            'High-Profit / High-Margin': '#00d4aa',
            'High-Sales / Low-Margin': '#f7931e',
            'Low-Sales / Low-Profit': '#ff4757',
            'Mixed': '#6c757d'
        }
        
        for cat in top_products['Category'].unique():
            cat_data = top_products[top_products['Category'] == cat]
            fig.add_trace(go.Bar(
                y=cat_data['Product Name'],
                x=cat_data['Gross Profit'],
                orientation='h',
                name=cat,
                marker_color=color_map.get(cat, '#6c757d'),
                hovertemplate='<b>%{y}</b><br>Gross Profit: $%{x:,.2f}<br>Margin: %{customdata:.1f}%<extra></extra>',
                customdata=cat_data['Gross Margin %']
            ))
        
        fig.update_layout(
            barmode='stack',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=500,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(gridcolor='#2a2a3e', title='Gross Profit ($)'),
            yaxis=dict(gridcolor='#2a2a3e', title=''),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 💰 Profit Contribution by Division")
        
        div_profit = filtered_products.groupby('Division')['Gross Profit'].sum().reset_index()
        div_profit = div_profit.sort_values('Gross Profit', ascending=False)
        
        fig = go.Figure(data=[go.Pie(
            labels=div_profit['Division'],
            values=div_profit['Gross Profit'],
            hole=0.5,
            marker=dict(colors=['#ff6b35', '#f7931e', '#00d4aa', '#6c757d', '#a855f7']),
            textinfo='label+percent',
            textfont=dict(color='#ffffff', size=12),
            hovertemplate='<b>%{label}</b><br>Profit: $%{value:,.2f}<br>%{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=500,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=False,
            annotations=[dict(text='Profit<br>Share', x=0.5, y=0.5, font_size=14, font_color='#8888a0', showarrow=False)]
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Product detail cards
    st.markdown("#### 🎯 Product Performance Cards")
    
    # Sort by profit
    display_products = filtered_products.sort_values('Gross Profit', ascending=False).head(20)
    
    cols = st.columns(4)
    for idx, (_, product) in enumerate(display_products.iterrows()):
        with cols[idx % 4]:
            risk_class = get_risk_class(product.get('Risk Flags', ''))
            category = product.get('Category', 'Mixed')
            cat_colors = {
                'High-Profit / High-Margin': '#00d4aa',
                'High-Sales / Low-Margin': '#f7931e',
                'Low-Sales / Low-Profit': '#ff4757',
                'Mixed': '#6c757d'
            }
            cat_color = cat_colors.get(category, '#6c757d')
            
            st.markdown(f"""
            <div class="product-card animate-in" style="animation-delay: {idx * 0.05}s;">
                <div class="product-name">{product['Product Name']}</div>
                <div class="product-division">{product['Division']}</div>
                <span class="risk-badge {risk_class}">{category}</span>
                <div class="product-metrics">
                    <span class="product-metric">Profit: <span class="product-metric-value">${product['Gross Profit']:,.0f}</span></span>
                    <span class="product-metric">Margin: <span class="product-metric-value">{product['Gross Margin %']:.1f}%</span></span>
                    <span class="product-metric">Units: <span class="product-metric-value">{product['Units']:,.0f}</span></span>
                    <span class="product-metric">$/Unit: <span class="product-metric-value">${product['Profit per Unit']:.2f}</span></span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Detailed table
    with st.expander("📋 View Detailed Product Table", expanded=False):
        display_cols = ['Product Name', 'Division', 'Sales', 'Units', 'Gross Profit', 'Gross Margin %', 
                       'Profit per Unit', 'Revenue Contribution %', 'Profit Contribution %', 'Category']
        st.dataframe(
            filtered_products[display_cols].sort_values('Gross Profit', ascending=False),
            use_container_width=True,
            height=400,
            column_config={
                'Sales': st.column_config.NumberColumn(format="$%.2f"),
                'Gross Profit': st.column_config.NumberColumn(format="$%.2f"),
                'Gross Margin %': st.column_config.NumberColumn(format="%.1f%%"),
                'Profit per Unit': st.column_config.NumberColumn(format="$%.2f"),
                'Revenue Contribution %': st.column_config.NumberColumn(format="%.2f%%"),
                'Profit Contribution %': st.column_config.NumberColumn(format="%.2f%%"),
            }
        )

def division_performance_tab(df, division_metrics, product_metrics, selected_division):
    """Division Performance Dashboard tab."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #00d4aa, #00b894);">🏭</span><span class="section-title">Division Performance Dashboard</span></div>', unsafe_allow_html=True)
    
    # Division comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📈 Revenue vs Profit by Division")
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=division_metrics['Division'],
            y=division_metrics['Sales'],
            name='Revenue',
            marker_color='rgba(255, 107, 53, 0.7)',
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>'
        ))
        
        fig.add_trace(go.Bar(
            x=division_metrics['Division'],
            y=division_metrics['Gross Profit'],
            name='Gross Profit',
            marker_color='rgba(0, 212, 170, 0.7)',
            hovertemplate='<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            barmode='group',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=400,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(gridcolor='#2a2a3e'),
            yaxis=dict(gridcolor='#2a2a3e', title='Amount ($)'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📊 Margin Distribution by Division")
        
        # Box plot of margins by division
        fig = go.Figure()
        
        colors = ['#ff6b35', '#f7931e', '#00d4aa', '#a855f7', '#ec4899']
        for i, div in enumerate(df['Division'].unique()):
            div_data = df[df['Division'] == div]['Gross Margin %']
            fig.add_trace(go.Box(
                y=div_data,
                name=div,
                marker_color=colors[i % len(colors)],
                boxmean=True,
                hovertemplate='<b>%{x}</b><br>Margin: %{y:.1f}%<extra></extra>'
            ))
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=400,
            margin=dict(l=20, r=20, t=40, b=20),
            yaxis=dict(gridcolor='#2a2a3e', title='Gross Margin (%)'),
            showlegend=False,
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Division metrics table
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📋 Division Performance Summary")
    
    display_div = division_metrics.copy()
    display_div = display_div.round(2)
    
    # Add performance indicator
    def perf_badge(row):
        if row['Performance'] == 'Strong Financial Efficiency':
            return '🟢 Strong'
        else:
            return '🔴 Needs Attention'
    
    display_div['Status'] = display_div.apply(perf_badge, axis=1)
    
    st.dataframe(
        display_div[['Division', 'Sales', 'Gross Profit', 'Avg Margin', 'Product Count', 'Order Count', 
                     'Revenue per Product', 'Profit per Product', 'Revenue vs Profit Ratio', 'Performance', 'Status']],
        use_container_width=True,
        height=300,
        column_config={
            'Sales': st.column_config.NumberColumn(format="$%.2f"),
            'Gross Profit': st.column_config.NumberColumn(format="$%.2f"),
            'Avg Margin': st.column_config.NumberColumn(format="%.1f%%"),
            'Revenue per Product': st.column_config.NumberColumn(format="$%.2f"),
            'Profit per Product': st.column_config.NumberColumn(format="$%.2f"),
            'Revenue vs Profit Ratio': st.column_config.NumberColumn(format="%.2f"),
        }
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Revenue vs Profit Scatter for products within divisions
    if selected_division != "All Divisions":
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown(f"#### 🎯 Product Efficiency Matrix - {selected_division}")
        
        div_products = product_metrics[product_metrics['Division'] == selected_division]
        
        fig = px.scatter(
            div_products,
            x='Sales',
            y='Gross Profit',
            size='Units',
            color='Gross Margin %',
            hover_name='Product Name',
            color_continuous_scale='RdYlGn',
            size_max=60,
            labels={'Sales': 'Revenue ($)', 'Gross Profit': 'Gross Profit ($)', 'Gross Margin %': 'Margin %'}
        )
        
        # Add quadrant lines
        median_sales = div_products['Sales'].median()
        median_profit = div_products['Gross Profit'].median()
        
        fig.add_hline(y=median_profit, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text="Median Profit")
        fig.add_vline(x=median_sales, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text="Median Revenue")
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=500,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(gridcolor='#2a2a3e'),
            yaxis=dict(gridcolor='#2a2a3e'),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

def cost_margin_diagnostics_tab(df, cost_diagnostics, product_metrics, selected_division, margin_threshold):
    """Cost vs Margin Diagnostics tab."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #f7931e, #ff6b35);">⚠️</span><span class="section-title">Cost vs Margin Diagnostics</span></div>', unsafe_allow_html=True)
    
    # Filter data
    filtered_cost = cost_diagnostics.copy()
    if selected_division != "All Divisions":
        filtered_cost = filtered_cost[filtered_cost['Division'] == selected_division]
    filtered_cost = filtered_cost[filtered_cost['Gross Margin %'] >= margin_threshold]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 💸 Cost vs Sales Scatter Analysis")
        
        fig = px.scatter(
            filtered_cost,
            x='Cost',
            y='Sales',
            size='Units',
            color='Gross Margin %',
            hover_name='Product Name',
            color_continuous_scale='RdYlGn',
            size_max=50,
            labels={'Cost': 'Total Cost ($)', 'Sales': 'Total Sales ($)', 'Gross Margin %': 'Margin %'}
        )
        
        # Add reference line (break-even)
        max_val = max(filtered_cost['Cost'].max(), filtered_cost['Sales'].max())
        fig.add_trace(go.Scatter(
            x=[0, max_val],
            y=[0, max_val],
            mode='lines',
            line=dict(color='rgba(255,255,255,0.3)', dash='dash'),
            name='Break-even Line',
            hoverinfo='skip'
        ))
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(gridcolor='#2a2a3e'),
            yaxis=dict(gridcolor='#2a2a3e'),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📉 Margin Risk Distribution")
        
        risk_counts = filtered_cost['Risk Flags'].apply(lambda x: 'Healthy' if x == 'Healthy' else 'At Risk').value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=risk_counts.index,
            values=risk_counts.values,
            hole=0.4,
            marker=dict(colors=['#00d4aa', '#ff4757']),
            textinfo='label+value+percent',
            textfont=dict(color='#ffffff', size=13)
        )])
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=20, b=20),
            showlegend=False,
            annotations=[dict(text='Risk<br>Status', x=0.5, y=0.5, font_size=16, font_color='#8888a0', showarrow=False)]
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Risk flags detail
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🚩 Margin Risk Flags - Products Needing Attention")
    
    # Products with risk flags
    risk_products = filtered_cost[filtered_cost['Risk Flags'] != 'Healthy'].sort_values('Gross Margin %')
    
    if len(risk_products) > 0:
        for _, product in risk_products.iterrows():
            risk_class = get_risk_class(product['Risk Flags'])
            flags = product['Risk Flags'].split('; ')
            
            flag_badges = ''.join([f'<span class="risk-badge {risk_class}">{f}</span>' for f in flags])
            
            st.markdown(f"""
            <div class="product-card animate-in" style="border-left: 4px solid {'#ff4757' if 'Critical' in product['Risk Flags'] else '#f7931e'};">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                    <div>
                        <div class="product-name">{product['Product Name']}</div>
                        <div class="product-division">{product['Division']}</div>
                    </div>
                    <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
                        {flag_badges}
                    </div>
                </div>
                <div class="product-metrics" style="margin-top: 0.75rem;">
                    <span class="product-metric">Sales: <span class="product-metric-value">${product['Sales']:,.2f}</span></span>
                    <span class="product-metric">Cost: <span class="product-metric-value">${product['Cost']:,.2f}</span></span>
                    <span class="product-metric">Margin: <span class="product-metric-value">{product['Gross Margin %']:.1f}%</span></span>
                    <span class="product-metric">Cost/Sales: <span class="product-metric-value">{product['Cost to Sales Ratio']:.2f}</span></span>
                    <span class="product-metric">$/Unit: <span class="product-metric-value">${product['Profit per Unit']:.2f}</span></span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box">
            <div class="insight-title">✅ All Products Healthy</div>
            <div class="insight-text">No products currently flagged with margin risks at the selected threshold.</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Pricing inefficiency analysis
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 💡 Pricing Efficiency Analysis")
    
    # Unit economics - calculate on the fly
    unit_econ = filtered_cost[['Product Name', 'Division', 'Sales', 'Cost', 'Units', 'Profit per Unit', 'Gross Margin %']].copy()
    unit_econ['Revenue per Unit'] = unit_econ['Sales'] / unit_econ['Units']
    unit_econ['Cost per Unit'] = unit_econ['Cost'] / unit_econ['Units']
    unit_econ['Markup %'] = ((unit_econ['Revenue per Unit'] - unit_econ['Cost per Unit']) / unit_econ['Cost per Unit']) * 100
    unit_econ = unit_econ.sort_values('Markup %')
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=unit_econ['Product Name'],
        x=unit_econ['Cost per Unit'],
        orientation='h',
        name='Cost per Unit',
        marker_color='rgba(255, 107, 53, 0.7)',
        hovertemplate='<b>%{y}</b><br>Cost/Unit: $%{x:.2f}<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        y=unit_econ['Product Name'],
        x=unit_econ['Revenue per Unit'],
        orientation='h',
        name='Revenue per Unit',
        marker_color='rgba(0, 212, 170, 0.7)',
        hovertemplate='<b>%{y}</b><br>Revenue/Unit: $%{x:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        barmode='group',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#d0d0e0',
        height=500,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor='#2a2a3e', title='Amount per Unit ($)'),
        yaxis=dict(gridcolor='#2a2a3e', title=''),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def profit_concentration_tab(pareto_metrics, product_metrics, df, selected_division):
    """Profit Concentration Analysis tab."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #a855f7, #ec4899);">📊</span><span class="section-title">Profit Concentration (Pareto) Analysis</span></div>', unsafe_allow_html=True)
    
    filtered_pareto = pareto_metrics.copy()
    if selected_division != "All Divisions":
        filtered_pareto = filtered_pareto[filtered_pareto['Division'] == selected_division]
    
    # Sort by revenue for Pareto
    pareto_rev = filtered_pareto.sort_values('Sales', ascending=False).reset_index(drop=True)
    pareto_rev['Cum Revenue %'] = (pareto_rev['Sales'].cumsum() / pareto_rev['Sales'].sum()) * 100
    pareto_rev['Product Rank'] = range(1, len(pareto_rev) + 1)
    
    # Sort by profit for Pareto
    pareto_prof = filtered_pareto.sort_values('Gross Profit', ascending=False).reset_index(drop=True)
    pareto_prof['Cum Profit %'] = (pareto_prof['Gross Profit'].cumsum() / pareto_prof['Gross Profit'].sum()) * 100
    pareto_prof['Product Rank'] = range(1, len(pareto_prof) + 1)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📈 Revenue Pareto Curve")
        
        fig = go.Figure()
        
        # Bars
        fig.add_trace(go.Bar(
            x=pareto_rev['Product Name'],
            y=pareto_rev['Sales'],
            name='Revenue',
            marker_color='rgba(255, 107, 53, 0.7)',
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>'
        ))
        
        # Line
        fig.add_trace(go.Scatter(
            x=pareto_rev['Product Name'],
            y=pareto_rev['Cum Revenue %'],
            mode='lines+markers',
            name='Cumulative %',
            yaxis='y2',
            line=dict(color='#00d4aa', width=3),
            marker=dict(size=8, color='#00d4aa'),
            hovertemplate='<b>%{x}</b><br>Cumulative: %{y:.1f}%<extra></extra>'
        ))
        
        # 80% line
        fig.add_shape(
            type="line",
            x0=-0.5, x1=len(pareto_rev) - 0.5,
            y0=80, y1=80,
            yref="y2",
            line=dict(color="rgba(255,255,255,0.5)", dash="dash", width=2),
            xref="x"
        )
        fig.add_annotation(
            x=len(pareto_rev) - 0.5, y=80,
            text="80% Threshold",
            showarrow=False,
            xref="x", yref="y2",
            xanchor="left", yanchor="bottom",
            font=dict(color="rgba(255,255,255,0.7)", size=10)
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=40, b=80),
            xaxis=dict(gridcolor='#2a2a3e', tickangle=-45),
            yaxis=dict(gridcolor='#2a2a3e', title='Revenue ($)'),
            yaxis2=dict(title='Cumulative %', overlaying='y', side='right', range=[0, 105], showgrid=False),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 💰 Profit Pareto Curve")
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=pareto_prof['Product Name'],
            y=pareto_prof['Gross Profit'],
            name='Profit',
            marker_color='rgba(0, 212, 170, 0.7)',
            hovertemplate='<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>'
        ))
        
        fig.add_trace(go.Scatter(
            x=pareto_prof['Product Name'],
            y=pareto_prof['Cum Profit %'],
            mode='lines+markers',
            name='Cumulative %',
            yaxis='y2',
            line=dict(color='#f7931e', width=3),
            marker=dict(size=8, color='#f7931e'),
            hovertemplate='<b>%{x}</b><br>Cumulative: %{y:.1f}%<extra></extra>'
        ))
        
        # 80% line
        fig.add_shape(
            type="line",
            x0=-0.5, x1=len(pareto_prof) - 0.5,
            y0=80, y1=80,
            yref="y2",
            line=dict(color="rgba(255,255,255,0.5)", dash="dash", width=2),
            xref="x"
        )
        fig.add_annotation(
            x=len(pareto_prof) - 0.5, y=80,
            text="80% Threshold",
            showarrow=False,
            xref="x", yref="y2",
            xanchor="left", yanchor="bottom",
            font=dict(color="rgba(255,255,255,0.7)", size=10)
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=40, b=80),
            xaxis=dict(gridcolor='#2a2a3e', tickangle=-45),
            yaxis=dict(gridcolor='#2a2a3e', title='Profit ($)'),
            yaxis2=dict(title='Cumulative %', overlaying='y', side='right', range=[0, 105], showgrid=False),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Concentration metrics
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🎯 Concentration Risk Indicators")
    
    total_products = len(filtered_pareto)
    rev_80_count = (pareto_rev['Cum Revenue %'] <= 80).sum()
    prof_80_count = (pareto_prof['Cum Profit %'] <= 80).sum()
    
    rev_80_pct = (rev_80_count / total_products) * 100
    prof_80_pct = (prof_80_count / total_products) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(render_metric_card("Products for 80% Revenue", f"{rev_80_count} / {total_products}", f"{rev_80_pct:.1f}% of portfolio"), unsafe_allow_html=True)
    with col2:
        st.markdown(render_metric_card("Products for 80% Profit", f"{prof_80_count} / {total_products}", f"{prof_80_pct:.1f}% of portfolio"), unsafe_allow_html=True)
    with col3:
        top_rev_product = pareto_rev.iloc[0]['Product Name']
        st.markdown(render_metric_card("Top Revenue Driver", top_rev_product, f"${pareto_rev.iloc[0]['Sales']:,.0f}"), unsafe_allow_html=True)
    with col4:
        top_prof_product = pareto_prof.iloc[0]['Product Name']
        st.markdown(render_metric_card("Top Profit Driver", top_prof_product, f"${pareto_prof.iloc[0]['Gross Profit']:,.0f}"), unsafe_allow_html=True)
    
    # Dependency risk assessment
    st.markdown("#### ⚠️ Dependency Risk Assessment")
    
    risk_level = "High" if rev_80_pct < 30 else "Medium" if rev_80_pct < 50 else "Low"
    risk_color = "#ff4757" if risk_level == "High" else "#f7931e" if risk_level == "Medium" else "#00d4aa"
    
    st.markdown(f"""
    <div class="insight-box" style="border-left-color: {risk_color};">
        <div class="insight-title" style="color: {risk_color};">Concentration Risk: {risk_level}</div>
        <div class="insight-text">
            <strong>Revenue Concentration:</strong> {rev_80_pct:.1f}% of products generate 80% of revenue<br>
            <strong>Profit Concentration:</strong> {prof_80_pct:.1f}% of products generate 80% of profit<br>
            <strong>Assessment:</strong> {'High dependency on few products - diversification recommended' if risk_level == 'High' else 'Moderate concentration - monitor key products' if risk_level == 'Medium' else 'Well-distributed portfolio - low concentration risk'}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Regional concentration
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🌎 Regional Revenue & Profit Distribution")
    
    region_data = df.groupby('Region').agg({
        'Sales': 'sum',
        'Gross Profit': 'sum',
        'Gross Margin %': 'mean'
    }).reset_index().sort_values('Sales', ascending=False)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Revenue by Region', 'Profit by Region'),
        specs=[[{'type': 'pie'}, {'type': 'pie'}]]
    )
    
    fig.add_trace(go.Pie(
        labels=region_data['Region'],
        values=region_data['Sales'],
        name='Revenue',
        marker=dict(colors=px.colors.qualitative.Set3),
        textinfo='label+percent',
        hole=0.4
    ), row=1, col=1)
    
    fig.add_trace(go.Pie(
        labels=region_data['Region'],
        values=region_data['Gross Profit'],
        name='Profit',
        marker=dict(colors=px.colors.qualitative.Set3),
        textinfo='label+percent',
        hole=0.4
    ), row=1, col=2)
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#d0d0e0',
        height=400,
        margin=dict(l=20, r=20, t=60, b=20),
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def temporal_trends_tab(monthly, quarterly, df):
    """Temporal trends analysis."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #3b82f6, #06b6d4);">📅</span><span class="section-title">Temporal Trends Analysis</span></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📈 Monthly Revenue & Profit Trend")
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(go.Bar(
            x=monthly['Period'],
            y=monthly['Sales'],
            name='Revenue',
            marker_color='rgba(255, 107, 53, 0.7)',
            hovertemplate='%{x}<br>Revenue: $%{y:,.2f}<extra></extra>'
        ), secondary_y=False)
        
        fig.add_trace(go.Scatter(
            x=monthly['Period'],
            y=monthly['Gross Profit'],
            mode='lines+markers',
            name='Gross Profit',
            line=dict(color='#00d4aa', width=3),
            marker=dict(size=8, color='#00d4aa'),
            hovertemplate='%{x}<br>Profit: $%{y:,.2f}<extra></extra>'
        ), secondary_y=False)
        
        fig.add_trace(go.Scatter(
            x=monthly['Period'],
            y=monthly['Gross Margin %'],
            mode='lines+markers',
            name='Margin %',
            line=dict(color='#f7931e', width=3),
            marker=dict(size=8, color='#f7931e'),
            hovertemplate='%{x}<br>Margin: %{y:.1f}%<extra></extra>'
        ), secondary_y=True)
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=40, b=80),
            xaxis=dict(gridcolor='#2a2a3e', tickangle=-45),
            yaxis=dict(gridcolor='#2a2a3e', title='Amount ($)'),
            yaxis2=dict(title='Margin (%)', overlaying='y', side='right', showgrid=False),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📊 Quarterly Performance")
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=quarterly['Period'],
            y=quarterly['Sales'],
            name='Revenue',
            marker_color='rgba(255, 107, 53, 0.7)',
            hovertemplate='%{x}<br>Revenue: $%{y:,.2f}<extra></extra>'
        ))
        
        fig.add_trace(go.Bar(
            x=quarterly['Period'],
            y=quarterly['Gross Profit'],
            name='Gross Profit',
            marker_color='rgba(0, 212, 170, 0.7)',
            hovertemplate='%{x}<br>Profit: $%{y:,.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            barmode='group',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=450,
            margin=dict(l=20, r=20, t=40, b=20),
            xaxis=dict(gridcolor='#2a2a3e'),
            yaxis=dict(gridcolor='#2a2a3e', title='Amount ($)'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0')
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Seasonal analysis
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🌊 Seasonal Margin Patterns by Division")
    
    seasonal = df.groupby(['Order Month', 'Division'])['Gross Margin %'].mean().reset_index()
    
    fig = px.line(
        seasonal,
        x='Order Month',
        y='Gross Margin %',
        color='Division',
        markers=True,
        labels={'Order Month': 'Month', 'Gross Margin %': 'Average Margin (%)'},
        color_discrete_sequence=['#ff6b35', '#f7931e', '#00d4aa', '#a855f7', '#ec4899']
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#d0d0e0',
        height=400,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor='#2a2a3e', tickmode='linear', dtick=1),
        yaxis=dict(gridcolor='#2a2a3e'),
        hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0'),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def factory_analysis_tab(df):
    """Factory and geographic analysis."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #8b5cf6, #ec4899);">🏭</span><span class="section-title">Factory & Geographic Analysis</span></div>', unsafe_allow_html=True)
    
    # Factory coordinates and products
    factories = {
        "Lot's O' Nuts": {"lat": 32.881893, "lon": -111.768036, "products": ["Wonka Bar - Nutty Crunch Surprise", "Wonka Bar - Fudge Mallows", "Wonka Bar -Scrumdiddlyumptious"]},
        "Wicked Choccy's": {"lat": 32.076176, "lon": -81.088371, "products": ["Wonka Bar - Milk Chocolate", "Wonka Bar - Triple Dazzle Caramel"]},
        "Sugar Shack": {"lat": 48.11914, "lon": -96.18115, "products": ["Laffy Taffy", "SweeTARTS", "Nerds", "Fun Dip", "Fizzy Lifting Drinks"]},
        "Secret Factory": {"lat": 41.446333, "lon": -90.565487, "products": ["Everlasting Gobstopper", "Lickable Wallpaper", "Wonka Gum"]},
        "The Other Factory": {"lat": 35.1175, "lon": -89.971107, "products": ["Hair Toffee", "Kazookles"]}
    }
    
    # Factory performance
    factory_perf = []
    for factory, info in factories.items():
        factory_products = info["products"]
        factory_df = df[df['Product Name'].isin(factory_products)]
        if len(factory_df) > 0:
            factory_perf.append({
                'Factory': factory,
                'Latitude': info['lat'],
                'Longitude': info['lon'],
                'Products': len(factory_products),
                'Revenue': factory_df['Sales'].sum(),
                'Profit': factory_df['Gross Profit'].sum(),
                'Margin %': (factory_df['Gross Profit'].sum() / factory_df['Sales'].sum()) * 100,
                'Units': factory_df['Units'].sum(),
                'Orders': factory_df['Order ID'].nunique()
            })
    
    factory_df_perf = pd.DataFrame(factory_perf)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 🗺️ Factory Geographic Distribution")
        
        # Map visualization using scatter geo
        fig = px.scatter_geo(
            factory_df_perf,
            lat='Latitude',
            lon='Longitude',
            size='Revenue',
            color='Margin %',
            hover_name='Factory',
            hover_data={'Revenue': ':,.0f', 'Profit': ':,.0f', 'Margin %': ':.1f', 'Products': True, 'Latitude': False, 'Longitude': False},
            color_continuous_scale='RdYlGn',
            size_max=50,
            projection='albers usa',
            scope='usa'
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=500,
            margin=dict(l=0, r=0, t=40, b=0),
            geo=dict(
                bgcolor='rgba(0,0,0,0)',
                landcolor='#1e1e2e',
                subunitcolor='#2a2a3e',
                countrycolor='#2a2a3e',
                lakecolor='#16213e'
            )
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 🏭 Factory Performance Cards")
        
        for _, factory in factory_df_perf.iterrows():
            margin_color = '#00d4aa' if factory['Margin %'] > 50 else '#f7931e' if factory['Margin %'] > 30 else '#ff4757'
            
            st.markdown(f"""
            <div class="factory-card animate-in">
                <div class="factory-name">{factory['Factory']}</div>
                <div class="factory-location">Lat: {factory['Latitude']:.4f}, Lon: {factory['Longitude']:.4f}</div>
                <div style="margin-top: 1rem; display: flex; flex-direction: column; gap: 0.5rem;">
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #8888a0;">Products</span>
                        <span style="color: #fff; font-weight: 600;">{factory['Products']}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #8888a0;">Revenue</span>
                        <span style="color: #fff; font-weight: 600;">${factory['Revenue']:,.0f}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #8888a0;">Profit</span>
                        <span style="color: #fff; font-weight: 600;">${factory['Profit']:,.0f}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #8888a0;">Margin</span>
                        <span style="color: {margin_color}; font-weight: 700;">{factory['Margin %']:.1f}%</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #8888a0;">Units</span>
                        <span style="color: #fff; font-weight: 600;">{factory['Units']:,.0f}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Factory product detail
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📦 Product Performance by Factory")
    
    selected_factory = st.selectbox("Select Factory", options=factory_df_perf['Factory'].tolist())
    
    if selected_factory:
        factory_products = factories[selected_factory]["products"]
        factory_product_data = df[df['Product Name'].isin(factory_products)].groupby('Product Name').agg({
            'Sales': 'sum',
            'Gross Profit': 'sum',
            'Gross Margin %': 'mean',
            'Units': 'sum',
            'Profit per Unit': 'mean'
        }).reset_index().sort_values('Gross Profit', ascending=False)
        
        fig = px.bar(
            factory_product_data,
            x='Product Name',
            y=['Sales', 'Gross Profit'],
            barmode='group',
            title=f'Product Performance - {selected_factory}',
            color_discrete_sequence=['rgba(255, 107, 53, 0.7)', 'rgba(0, 212, 170, 0.7)']
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#d0d0e0',
            height=400,
            margin=dict(l=20, r=20, t=60, b=80),
            xaxis=dict(gridcolor='#2a2a3e', tickangle=-45),
            yaxis=dict(gridcolor='#2a2a3e', title='Amount ($)'),
            hoverlabel=dict(bgcolor='#1e1e2e', font_color='#d0d0e0'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def insights_recommendations_tab(insights):
    """Insights and Recommendations tab."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #06b6d4, #3b82f6);">💡</span><span class="section-title">Key Insights & Recommendations</span></div>', unsafe_allow_html=True)
    
    # Insights
    for i, insight in enumerate(insights):
        st.markdown(f"""
        <div class="insight-box animate-in" style="animation-delay: {i * 0.1}s;">
            <div class="insight-title">{insight['category']}</div>
            <div class="insight-text">{insight['details']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Recommendations
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🎯 Strategic Recommendations")
    
    recommendations = [
        {
            "priority": "🔴 Critical",
            "title": "Address Critical Margin Risk Products",
            "description": "Kazookles (Other division) shows negative unit profit (-$0.75/unit) with 7.7% margin. Immediate repricing or discontinuation review required.",
            "action": "Renegotiate supplier costs or increase price by minimum 15%"
        },
        {
            "priority": "🟠 High",
            "title": "Optimize High-Sales / Low-Margin Products",
            "description": "2 products generate high revenue but below-median margins. These are volume drivers that need margin improvement.",
            "action": "Analyze cost structure, explore bulk purchasing discounts, optimize production efficiency"
        },
        {
            "priority": "🟡 Medium",
            "title": "Leverage Chocolate Division Strength",
            "description": "Chocolate division leads with 67.5% average margin vs 37.7% for Other. Chocolate products dominate top profit contributors.",
            "action": "Allocate more marketing budget to Chocolate, expand high-margin SKUs, cross-sell with Other division"
        },
        {
            "priority": "🟡 Medium",
            "title": "Reduce Portfolio Concentration Risk",
            "description": "Only 26.7% of products (4 of 15) drive 80% of both revenue and profit. High dependency on few SKUs.",
            "action": "Develop mid-tier products, bundle low-margin with high-margin items, explore new product development"
        },
        {
            "priority": "🟢 Low",
            "title": "Investigate Factory Efficiency",
            "description": "Secret Factory produces highest-margin products (Everlasting Gobstopper 85%+, Hair Toffee 79%). Wicked Choccy's has lower margins.",
            "action": "Share best practices from Secret Factory, audit Wicked Choccy's cost structure"
        },
        {
            "priority": "🟢 Low",
            "title": "Seasonal Margin Optimization",
            "description": "Margin patterns vary by month across divisions. Some months show 5-10% margin swings.",
            "action": "Align promotions with high-margin periods, adjust inventory for seasonal demand"
        }
    ]
    
    for rec in recommendations:
        priority_color = "#ff4757" if "Critical" in rec["priority"] else "#f7931e" if "High" in rec["priority"] else "#f7931e" if "Medium" in rec["priority"] else "#00d4aa"
        
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, #1e1e2e 0%, #25253a 100%); border: 1px solid #2a2a3e; border-left: 4px solid {priority_color}; border-radius: 12px; padding: 1.25rem; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <h4 style="margin: 0; color: #fff;">{rec['title']}</h4>
                <span style="color: {priority_color}; font-weight: 700; font-size: 0.75rem;">{rec['priority']}</span>
            </div>
            <p style="color: #a0a0b0; margin: 0.5rem 0; line-height: 1.6;">{rec['description']}</p>
            <div style="background: rgba(255, 107, 53, 0.1); border: 1px solid rgba(255, 107, 53, 0.2); border-radius: 8px; padding: 0.75rem; margin-top: 0.75rem;">
                <strong style="color: #ff6b35;">Recommended Action:</strong>
                <span style="color: #d0d0e0; margin-left: 0.5rem;">{rec['action']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def get_csv_download_link(df, filename):
    """Generate CSV download link."""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}" class="export-btn">📥 Download CSV</a>'

def get_pdf_download_link(df, title, filename):
    """Generate PDF report download link using fpdf."""
    if not PDF_AVAILABLE:
        return '<button class="pdf-export-btn" disabled>📄 PDF Export (install fpdf2)</button>'
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 20)
    pdf.set_text_color(255, 107, 53)
    pdf.cell(0, 12, 'Nassau Candy Distributor', ln=True, align='C')
    pdf.set_font('Helvetica', '', 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, 'Product Line Profitability Analysis', ln=True, align='C')
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, f'Generated: {datetime.now().strftime("%B %d, %Y %H:%M")}', ln=True, align='C')
    pdf.cell(0, 6, f'Period: {df["Order Date"].min().strftime("%b %d, %Y")} - {df["Order Date"].max().strftime("%b %d, %Y")}', ln=True, align='C')
    pdf.ln(8)
    
    # Executive Summary
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(255, 107, 53)
    pdf.cell(0, 10, 'Executive Summary', ln=True)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(0, 0, 0)
    
    total_revenue = df['Sales'].sum()
    total_profit = df['Gross Profit'].sum()
    avg_margin = (total_profit / total_revenue) * 100
    total_products = df['Product ID'].nunique()
    
    summary_lines = [
        f"Total Revenue: ${total_revenue:,.0f}",
        f"Total Gross Profit: ${total_profit:,.0f}",
        f"Overall Margin: {avg_margin:.1f}%",
        f"Active Products: {total_products}",
        f"Total Orders: {df['Order ID'].nunique():,}",
        f"Units Sold: {df['Units'].sum():,.0f}"
    ]
    
    for line in summary_lines:
        pdf.cell(0, 6, line, ln=True)
    pdf.ln(5)
    
    # Top Products Table
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(255, 107, 53)
    pdf.cell(0, 10, 'Top 10 Products by Profit', ln=True)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_text_color(0, 0, 0)
    
    # Headers
    col_widths = [8, 55, 20, 25, 25, 22, 20]
    headers = ['Rank', 'Product', 'Division', 'Revenue', 'Profit', 'Margin %', 'Profit/Unit']
    for i, h in enumerate(headers):
        pdf.cell(col_widths[i], 6, h, border=1, align='C')
    pdf.ln()
    
    top_products = df.groupby(['Product ID', 'Product Name', 'Division']).agg({
        'Sales': 'sum', 'Gross Profit': 'sum', 'Gross Margin %': 'mean', 'Units': 'sum'
    }).reset_index()
    top_products['Profit per Unit'] = top_products['Gross Profit'] / top_products['Units']
    top_products = top_products.nlargest(10, 'Gross Profit')
    
    pdf.set_font('Helvetica', '', 7)
    for idx, (_, row) in enumerate(top_products.iterrows(), 1):
        pdf.cell(col_widths[0], 5, str(idx), border=1, align='C')
        pdf.cell(col_widths[1], 5, row['Product Name'][:30], border=1)
        pdf.cell(col_widths[2], 5, row['Division'][:15], border=1, align='C')
        pdf.cell(col_widths[3], 5, f"${row['Sales']:,.0f}", border=1, align='R')
        pdf.cell(col_widths[4], 5, f"${row['Gross Profit']:,.0f}", border=1, align='R')
        pdf.cell(col_widths[5], 5, f"{row['Gross Margin %']:.1f}%", border=1, align='C')
        pdf.cell(col_widths[6], 5, f"${row['Profit per Unit']:.2f}", border=1, align='R')
        pdf.ln()
    pdf.ln(5)
    
    # Division Performance
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(255, 107, 53)
    pdf.cell(0, 10, 'Division Performance', ln=True)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.set_text_color(0, 0, 0)
    
    div_widths = [10, 30, 30, 30, 30, 25, 25]
    div_headers = ['Div', 'Revenue', 'Profit', 'Avg Margin', 'Products', 'Rev/Prod', 'Prof/Prod']
    for i, h in enumerate(div_headers):
        pdf.cell(div_widths[i], 6, h, border=1, align='C')
    pdf.ln()
    
    div_data = df.groupby('Division').agg({
        'Sales': 'sum', 'Gross Profit': 'sum', 'Gross Margin %': 'mean', 'Product ID': 'nunique'
    }).reset_index()
    div_data['Revenue per Product'] = div_data['Sales'] / div_data['Product ID']
    div_data['Profit per Product'] = div_data['Gross Profit'] / div_data['Product ID']
    
    pdf.set_font('Helvetica', '', 8)
    for _, row in div_data.iterrows():
        pdf.cell(div_widths[0], 5, '', border=1)
        pdf.cell(div_widths[1], 5, f"${row['Sales']:,.0f}", border=1, align='R')
        pdf.cell(div_widths[2], 5, f"${row['Gross Profit']:,.0f}", border=1, align='R')
        pdf.cell(div_widths[3], 5, f"{row['Gross Margin %']:.1f}%", border=1, align='C')
        pdf.cell(div_widths[4], 5, str(int(row['Product ID'])), border=1, align='C')
        pdf.cell(div_widths[5], 5, f"${row['Revenue per Product']:,.0f}", border=1, align='R')
        pdf.cell(div_widths[6], 5, f"${row['Profit per Product']:,.0f}", border=1, align='R')
        pdf.ln()
    
    # Save to bytes
    pdf_output = pdf.output(dest='S')
    if isinstance(pdf_output, bytearray):
        pdf_bytes = bytes(pdf_output)
    else:
        pdf_bytes = pdf_output.encode('latin-1')
    b64 = base64.b64encode(pdf_bytes).decode()
    return f'<a href="data:application/pdf;base64,{b64}" download="{filename}" class="pdf-export-btn">📄 Download PDF Report</a>'

def calculate_sku_scorecard(product_metrics, cost_diagnostics):
    """Calculate SKU scorecard with recommendations."""
    # Merge metrics
    sku_data = product_metrics.merge(
        cost_diagnostics[['Product ID', 'Cost to Sales Ratio', 'Risk Flags']], 
        on='Product ID', how='left'
    )
    
    # Scoring weights
    sku_data['Margin Score'] = (sku_data['Gross Margin %'] / sku_data['Gross Margin %'].max()) * 100
    sku_data['Volume Score'] = (sku_data['Units'] / sku_data['Units'].max()) * 100
    sku_data['Profit Score'] = (sku_data['Gross Profit'] / sku_data['Gross Profit'].max()) * 100
    sku_data['Efficiency Score'] = ((1 - sku_data['Cost to Sales Ratio'].fillna(0.5)) / 0.5) * 100
    sku_data['Efficiency Score'] = sku_data['Efficiency Score'].clip(0, 100)
    
    # Composite score
    sku_data['Composite Score'] = (
        sku_data['Margin Score'] * 0.30 +
        sku_data['Volume Score'] * 0.20 +
        sku_data['Profit Score'] * 0.30 +
        sku_data['Efficiency Score'] * 0.20
    )
    
    # Recommendation logic
    def get_recommendation(row):
        if row['Risk Flags'] and ('Critical' in str(row['Risk Flags']) or 'Negative' in str(row['Risk Flags'])):
            return 'KILL', 'rec-kill'
        elif row['Composite Score'] >= 70:
            return 'KEEP', 'rec-keep'
        elif row['Composite Score'] >= 40:
            return 'OPTIMIZE', 'rec-optimize'
        else:
            return 'KILL', 'rec-kill'
    
    sku_data[['Recommendation', 'Rec Class']] = sku_data.apply(
        lambda x: pd.Series(get_recommendation(x)), axis=1
    )
    
    return sku_data.sort_values('Composite Score', ascending=False)

def calculate_inventory_metrics(df, product_metrics):
    """Calculate inventory turnover and days of supply estimates."""
    # Estimate average daily sales per product
    date_range = (df['Order Date'].max() - df['Order Date'].min()).days
    daily_sales = df.groupby('Product ID')['Units'].sum() / max(date_range, 1)
    
    # Assume 30 days target inventory (can be configured)
    target_days = 30
    
    inv_data = product_metrics[['Product ID', 'Product Name', 'Division', 'Units']].copy()
    inv_data = inv_data.merge(daily_sales.rename('Avg Daily Units'), on='Product ID', how='left')
    inv_data['Avg Daily Units'] = inv_data['Avg Daily Units'].fillna(0)
    
    # Estimated current inventory (simulate based on sales velocity)
    inv_data['Estimated Inventory'] = (inv_data['Avg Daily Units'] * target_days * np.random.uniform(0.8, 1.5, len(inv_data))).astype(int)
    inv_data['Days of Supply'] = np.where(
        inv_data['Avg Daily Units'] > 0,
        inv_data['Estimated Inventory'] / inv_data['Avg Daily Units'],
        999
    )
    inv_data['Turnover Rate'] = np.where(
        inv_data['Estimated Inventory'] > 0,
        (inv_data['Avg Daily Units'] * 365) / inv_data['Estimated Inventory'],
        0
    )
    
    # Status classification
    def get_status(dos):
        if dos < 7: return 'Critical', 'status-critical'
        elif dos < 14: return 'Watch', 'status-watch'
        elif dos > 90: return 'Overstock', 'status-watch'
        else: return 'Healthy', 'status-healthy'
    
    inv_data[['Status', 'StatusClass']] = inv_data['Days of Supply'].apply(
        lambda x: pd.Series(get_status(x))
    )
    
    return inv_data.sort_values('Days of Supply')

def generate_budget_vs_actual(df, division_metrics):
    """Generate budget vs actual variance analysis."""
    # Simulate budget as prior year + 5% growth target
    # In real scenario, this would come from a budget upload
    budget_data = division_metrics.copy()
    
    # Create synthetic budget: last year actual * 1.05 growth target
    budget_data['Budget Revenue'] = budget_data['Sales'] / 1.08  # Assume 8% actual growth
    budget_data['Budget Profit'] = budget_data['Gross Profit'] / 1.08
    budget_data['Budget Margin'] = (budget_data['Budget Profit'] / budget_data['Budget Revenue']) * 100
    
    # Calculate variances
    budget_data['Revenue Variance $'] = budget_data['Sales'] - budget_data['Budget Revenue']
    budget_data['Revenue Variance %'] = (budget_data['Revenue Variance $'] / budget_data['Budget Revenue']) * 100
    budget_data['Profit Variance $'] = budget_data['Gross Profit'] - budget_data['Budget Profit']
    budget_data['Profit Variance %'] = (budget_data['Profit Variance $'] / budget_data['Budget Profit']) * 100
    budget_data['Margin Variance'] = budget_data['Avg Margin'] - budget_data['Budget Margin']
    
    return budget_data

def what_if_simulator_ui(filtered_cost, product_metrics):
    """Render What-If Price Simulator."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #3b82f6, #06b6d4);">🧮</span><span class="section-title">What-If Price Simulator</span></div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="insight-box" style="background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%); border-color: rgba(59, 130, 246, 0.3); border-left-color: #3b82f6;">
        <div class="insight-title" style="color: #3b82f6;">💡 Price Impact Simulator</div>
        <div class="insight-text">Adjust price or cost assumptions to instantly see margin impact. Assumes constant volume (conservative estimate).</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Product selector
    products = filtered_cost['Product Name'].tolist()
    selected_product = st.selectbox("Select Product", products, key="sim_product")
    
    if selected_product:
        prod_data = filtered_cost[filtered_cost['Product Name'] == selected_product].iloc[0]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="simulator-card">', unsafe_allow_html=True)
            st.markdown("#### Current Metrics")
            st.metric("Current Price/Unit", f"${prod_data['Sales']/prod_data['Units']:.2f}")
            st.metric("Current Cost/Unit", f"${prod_data['Cost']/prod_data['Units']:.2f}")
            st.metric("Current Margin", f"{prod_data['Gross Margin %']:.1f}%")
            st.metric("Current Profit/Unit", f"${prod_data['Profit per Unit']:.2f}")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="simulator-card">', unsafe_allow_html=True)
            st.markdown("#### Adjustments")
            
            price_change = st.slider(
                "Price Change (%)",
                -50, 100, 0,
                help="Percentage change in selling price"
            )
            
            cost_change = st.slider(
                "Cost Change (%)",
                -50, 100, 0,
                help="Percentage change in unit cost (e.g., supplier negotiation)"
            )
            
            volume_change = st.slider(
                "Volume Change (%)",
                -50, 100, 0,
                help="Expected volume change from price adjustment (elasticity)"
            )
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Calculations
        current_price = prod_data['Sales'] / prod_data['Units']
        current_cost = prod_data['Cost'] / prod_data['Units']
        current_units = prod_data['Units']
        
        new_price = current_price * (1 + price_change / 100)
        new_cost = current_cost * (1 + cost_change / 100)
        new_units = current_units * (1 + volume_change / 100)
        
        new_revenue = new_price * new_units
        new_profit = (new_price - new_cost) * new_units
        new_margin = (new_profit / new_revenue) * 100 if new_revenue > 0 else 0
        new_profit_per_unit = new_price - new_cost
        
        # Deltas
        revenue_delta = ((new_revenue - prod_data['Sales']) / prod_data['Sales']) * 100
        profit_delta = ((new_profit - prod_data['Gross Profit']) / prod_data['Gross Profit']) * 100
        margin_delta = new_margin - prod_data['Gross Margin %']
        unit_delta = new_profit_per_unit - prod_data['Profit per Unit']
        
        with col3:
            st.markdown('<div class="simulator-card">', unsafe_allow_html=True)
            st.markdown("#### Projected Results")
            
            delta_color = "delta-positive" if revenue_delta >= 0 else "delta-negative"
            st.markdown(f'<div class="simulator-result"><div class="simulator-metric"><span class="simulator-label">Revenue</span><span class="simulator-value">${new_revenue:,.0f}</span><span class="simulator-delta {delta_color}">{revenue_delta:+.1f}%</span></div></div>', unsafe_allow_html=True)
            
            delta_color = "delta-positive" if profit_delta >= 0 else "delta-negative"
            st.markdown(f'<div class="simulator-result"><div class="simulator-metric"><span class="simulator-label">Gross Profit</span><span class="simulator-value">${new_profit:,.0f}</span><span class="simulator-delta {delta_color}">{profit_delta:+.1f}%</span></div></div>', unsafe_allow_html=True)
            
            delta_color = "delta-positive" if margin_delta >= 0 else "delta-negative"
            st.markdown(f'<div class="simulator-result"><div class="simulator-metric"><span class="simulator-label">Margin</span><span class="simulator-value">{new_margin:.1f}%</span><span class="simulator-delta {delta_color}">{margin_delta:+.1f}pp</span></div></div>', unsafe_allow_html=True)
            
            delta_color = "delta-positive" if unit_delta >= 0 else "delta-negative"
            st.markdown(f'<div class="simulator-result"><div class="simulator-metric"><span class="simulator-label">Profit/Unit</span><span class="simulator-value">${new_profit_per_unit:.2f}</span><span class="simulator-delta {delta_color}">${unit_delta:+.2f}</span></div></div>', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Sensitivity table
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📊 Sensitivity Analysis: Price vs Volume Trade-off")
        
        price_range = np.arange(-20, 31, 10)
        volume_elasticity = -1.5  # Assume 1.5% volume drop per 1% price increase
        
        sens_data = []
        for p in price_range:
            v = p * volume_elasticity
            np_ = current_price * (1 + p/100)
            nu_ = current_units * (1 + v/100)
            nr_ = np_ * nu_
            npf_ = (np_ - current_cost) * nu_
            nm_ = (npf_ / nr_) * 100 if nr_ > 0 else 0
            sens_data.append({
                'Price Change': f"{p:+d}%",
                'Est. Volume Change': f"{v:+.1f}%",
                'New Price/Unit': f"${np_:.2f}",
                'New Units': f"{nu_:,.0f}",
                'Revenue': f"${nr_:,.0f}",
                'Profit': f"${npf_:,.0f}",
                'Margin': f"{nm_:.1f}%"
            })
        
        sens_df = pd.DataFrame(sens_data)
        st.dataframe(sens_df, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

def sku_scorecard_tab(product_metrics, cost_diagnostics):
    """Render SKU Scorecard with recommendations."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #8b5cf6, #ec4899);">🎯</span><span class="section-title">SKU Scorecard & Rationalization</span></div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="insight-box">
        <div class="insight-title">📋 Scoring Methodology</div>
        <div class="insight-text">
            <strong>Composite Score =</strong> 30% Margin Score + 20% Volume Score + 30% Profit Score + 20% Efficiency Score<br>
            <strong>Recommendations:</strong> <span class="rec-keep">KEEP</span> (Score ≥70) | <span class="rec-optimize">OPTIMIZE</span> (Score 40-69) | <span class="rec-kill">KILL</span> (Score <40 or Critical Risk)
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    sku_data = calculate_sku_scorecard(product_metrics, cost_diagnostics)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    keep_count = (sku_data['Recommendation'] == 'KEEP').sum()
    opt_count = (sku_data['Recommendation'] == 'OPTIMIZE').sum()
    kill_count = (sku_data['Recommendation'] == 'KILL').sum()
    avg_score = sku_data['Composite Score'].mean()
    
    with col1:
        st.markdown(render_metric_card("🟢 KEEP", f"{keep_count}", f"Top performers"), unsafe_allow_html=True)
    with col2:
        st.markdown(render_metric_card("🟡 OPTIMIZE", f"{opt_count}", f"Margin/volume improvement"), unsafe_allow_html=True)
    with col3:
        st.markdown(render_metric_card("🔴 KILL", f"{kill_count}", f"Discontinue/replace"), unsafe_allow_html=True)
    with col4:
        st.markdown(render_metric_card("Avg Score", f"{avg_score:.0f}/100"), unsafe_allow_html=True)
    
    # Scorecard table
    st.markdown('<div class="sku-scorecard">', unsafe_allow_html=True)
    st.markdown('<div class="sku-scorecard-header">Product<div>Margin %</div><div>Volume</div><div>Profit</div><div>Efficiency</div><div>Composite</div><div>Action</div></div>', unsafe_allow_html=True)
    
    for _, row in sku_data.iterrows():
        margin_color = "var(--accent-success)" if row['Gross Margin %'] > 60 else "var(--accent-warning)" if row['Gross Margin %'] > 40 else "var(--accent-danger)"
        profit_color = "var(--accent-success)" if row['Gross Profit'] > product_metrics['Gross Profit'].median() else "var(--text-secondary)"
        
        st.markdown(f"""
        <div class="sku-scorecard-row">
            <div>
                <div class="sku-name-cell">{row['Product Name']}</div>
                <div class="sku-division">{row['Division']}</div>
            </div>
            <div class="sku-metric-cell" style="color: {margin_color};">{row['Gross Margin %']:.1f}%</div>
            <div class="sku-metric-cell">{row['Units']:,.0f}</div>
            <div class="sku-metric-cell" style="color: {profit_color};">${row['Gross Profit']:,.0f}</div>
            <div class="sku-metric-cell">{(1-row['Cost to Sales Ratio'])*100:.0f}%</div>
            <div class="sku-metric-cell" style="font-weight: 700; color: var(--accent-primary);">{row['Composite Score']:.0f}</div>
            <div><span class="sku-recommendation {row['Rec Class']}">{row['Recommendation']}</span></div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Visual: Score distribution
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📈 Score Distribution")
    
    fig = px.histogram(
        sku_data, x='Composite Score', nbins=15,
        color='Recommendation',
        color_discrete_map={'KEEP': '#00d4aa', 'OPTIMIZE': '#f7931e', 'KILL': '#ff4757'},
        labels={'Composite Score': 'Composite Score', 'count': 'Number of SKUs'}
    )
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font_color='var(--text-secondary)', height=350,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor='var(--border-color)'),
        yaxis=dict(gridcolor='var(--border-color)')
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def inventory_analysis_tab(df, product_metrics):
    """Render Inventory & Supply Chain Analysis."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #10b981, #059669);">📦</span><span class="section-title">Inventory & Supply Chain</span></div>', unsafe_allow_html=True)
    
    inv_data = calculate_inventory_metrics(df, product_metrics)
    
    # Summary
    col1, col2, col3, col4 = st.columns(4)
    healthy = (inv_data['Status'] == 'Healthy').sum()
    watch = (inv_data['Status'] == 'Watch').sum()
    critical = (inv_data['Status'] == 'Critical').sum()
    overstock = (inv_data['Status'] == 'Overstock').sum()
    avg_dos = inv_data['Days of Supply'].replace(999, np.nan).mean()
    avg_turnover = inv_data['Turnover Rate'].mean()
    
    with col1:
        st.markdown(render_metric_card("🟢 Healthy", f"{healthy}", f"7-90 days supply"), unsafe_allow_html=True)
    with col2:
        st.markdown(render_metric_card("🟡 Watch", f"{watch + overstock}", f"<14 or >90 days"), unsafe_allow_html=True)
    with col3:
        st.markdown(render_metric_card("🔴 Critical", f"{critical}", f"<7 days supply"), unsafe_allow_html=True)
    with col4:
        st.markdown(render_metric_card("Avg Turnover", f"{avg_turnover:.1f}x/yr", f"Avg DOS: {avg_dos:.0f} days"), unsafe_allow_html=True)
    
    # Inventory table
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📋 Inventory Status by SKU")
    
    for _, row in inv_data.iterrows():
        status_colors = {
            'Healthy': ('status-healthy', '🟢'),
            'Watch': ('status-watch', '🟡'),
            'Critical': ('status-critical', '🔴'),
            'Overstock': ('status-watch', '🟠')
        }
        s_class, s_icon = status_colors.get(row['Status'], ('status-healthy', '🟢'))
        
        st.markdown(f"""
        <div class="inventory-card">
            <div class="inventory-header">
                <div class="inventory-title">{s_icon} {row['Product Name']} <span class="sku-division">({row['Division']})</span></div>
                <span class="inventory-status {s_class}">{row['Status']}</span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; font-size: 0.875rem;">
                <div><span style="color: var(--text-muted);">Days of Supply</span><br><span style="font-weight: 600; color: var(--text-primary);">{row['Days of Supply']:.0f}</span></div>
                <div><span style="color: var(--text-muted);">Turnover Rate</span><br><span style="font-weight: 600; color: var(--text-primary);">{row['Turnover Rate']:.1f}x/yr</span></div>
                <div><span style="color: var(--text-muted);">Est. Inventory</span><br><span style="font-weight: 600; color: var(--text-primary);">{row['Estimated Inventory']:,}</span></div>
                <div><span style="color: var(--text-muted);">Avg Daily Sales</span><br><span style="font-weight: 600; color: var(--text-primary);">{row['Avg Daily Units']:.1f}</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 📊 Days of Supply Distribution")
        fig = px.histogram(
            inv_data[inv_data['Days of Supply'] < 999], 
            x='Days of Supply', nbins=20,
            color='Status',
            color_discrete_map={'Healthy': '#00d4aa', 'Watch': '#f7931e', 'Critical': '#ff4757', 'Overstock': '#f7931e'}
        )
        fig.add_vline(x=7, line_dash="dash", line_color="var(--accent-danger)", annotation_text="Critical")
        fig.add_vline(x=14, line_dash="dash", line_color="var(--accent-warning)", annotation_text="Watch")
        fig.add_vline(x=90, line_dash="dash", line_color="var(--accent-warning)", annotation_text="Overstock")
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='var(--text-secondary)', height=350)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.markdown("#### 🔄 Turnover vs Days of Supply")
        fig = px.scatter(
            inv_data[inv_data['Days of Supply'] < 999],
            x='Turnover Rate', y='Days of Supply',
            size='Estimated Inventory', color='Division',
            hover_name='Product Name', size_max=40
        )
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font_color='var(--text-secondary)', height=350)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

def budget_planning_tab(df, division_metrics):
    """Render Budget vs Actual & Planning."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">📋</span><span class="section-title">Budget vs Actual & Planning</span></div>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="insight-box" style="background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(217, 119, 6, 0.1) 100%); border-color: rgba(245, 158, 11, 0.3); border-left-color: #f59e0b;">
        <div class="insight-title" style="color: #f59e0b;">📊 Variance Analysis</div>
        <div class="insight-text">Budget simulated as prior period + 5% growth target. Upload actual budget data for precise variance analysis.</div>
    </div>
    """, unsafe_allow_html=True)
    
    budget_data = generate_budget_vs_actual(df, division_metrics)
    
    # Summary variance cards
    total_rev_var = budget_data['Revenue Variance $'].sum()
    total_prof_var = budget_data['Profit Variance $'].sum()
    total_rev_var_pct = (total_rev_var / budget_data['Budget Revenue'].sum()) * 100
    total_prof_var_pct = (total_prof_var / budget_data['Budget Profit'].sum()) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        delta_class = "delta-positive" if total_rev_var >= 0 else "delta-negative"
        st.markdown(render_metric_card("Revenue Variance", f"${total_rev_var:,.0f}", f"{total_rev_var_pct:+.1f}%", "positive" if total_rev_var >= 0 else "negative"), unsafe_allow_html=True)
    with col2:
        delta_class = "delta-positive" if total_prof_var >= 0 else "delta-negative"
        st.markdown(render_metric_card("Profit Variance", f"${total_prof_var:,.0f}", f"{total_prof_var_pct:+.1f}%", "positive" if total_prof_var >= 0 else "negative"), unsafe_allow_html=True)
    with col3:
        st.markdown(render_metric_card("Budget Revenue", f"${budget_data['Budget Revenue'].sum():,.0f}"), unsafe_allow_html=True)
    with col4:
        st.markdown(render_metric_card("Actual Revenue", f"${budget_data['Sales'].sum():,.0f}"), unsafe_allow_html=True)
    
    # Division variance table
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📋 Division-Level Variance")
    
    for _, row in budget_data.iterrows():
        rev_fav = row['Revenue Variance $'] >= 0
        prof_fav = row['Profit Variance $'] >= 0
        
        st.markdown(f"""
        <div class="variance-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h4 style="margin: 0; color: var(--text-primary);">{row['Division']}</h4>
                <span style="color: var(--text-muted); font-size: 0.75rem;">{row['Product Count']} products</span>
            </div>
            <div class="variance-row">
                <span class="variance-label">Revenue</span>
                <div class="variance-values">
                    <span class="variance-value">Budget: ${row['Budget Revenue']:,.0f}</span>
                    <span class="variance-value">Actual: ${row['Sales']:,.0f}</span>
                    <span class="variance-pct {'variance-favorable' if rev_fav else 'variance-unfavorable'}">{row['Revenue Variance %']:+.1f}%</span>
                </div>
            </div>
            <div class="variance-row">
                <span class="variance-label">Gross Profit</span>
                <div class="variance-values">
                    <span class="variance-value">Budget: ${row['Budget Profit']:,.0f}</span>
                    <span class="variance-value">Actual: ${row['Gross Profit']:,.0f}</span>
                    <span class="variance-pct {'variance-favorable' if prof_fav else 'variance-unfavorable'}">{row['Profit Variance %']:+.1f}%</span>
                </div>
            </div>
            <div class="variance-row">
                <span class="variance-label">Margin</span>
                <div class="variance-values">
                    <span class="variance-value">Budget: {row['Budget Margin']:.1f}%</span>
                    <span class="variance-value">Actual: {row['Avg Margin']:.1f}%</span>
                    <span class="variance-value variance-pct {'variance-favorable' if row['Margin Variance'] >= 0 else 'variance-unfavorable'}">{row['Margin Variance']:+.1f}pp</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Waterfall chart
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 🌊 Profit Bridge: Budget to Actual")
    
    bridge_data = [
        ('Budget Profit', budget_data['Budget Profit'].sum(), 'total'),
        ('Revenue Variance', budget_data['Revenue Variance $'].sum(), 'relative'),
        ('Cost Variance', -budget_data['Profit Variance $'].sum() + budget_data['Revenue Variance $'].sum(), 'relative'),
        ('Actual Profit', budget_data['Gross Profit'].sum(), 'total')
    ]
    
    fig = go.Figure(go.Waterfall(
        name="Profit Bridge",
        orientation="v",
        measure=["absolute", "relative", "relative", "absolute"],
        x=[d[0] for d in bridge_data],
        y=[d[1] for d in bridge_data],
        connector={"line": {"color": "rgba(255,255,255,0.3)"}},
        increasing={"marker": {"color": "var(--accent-success)"}},
        decreasing={"marker": {"color": "var(--accent-danger)"}},
        totals={"marker": {"color": "var(--accent-primary)"}}
    ))
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font_color='var(--text-secondary)', height=400,
        margin=dict(l=20, r=20, t=40, b=20),
        yaxis=dict(gridcolor='var(--border-color)', title='Profit ($)')
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

def alert_config_sidebar():
    """Render alert configuration in sidebar."""
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown('<div class="filter-title">⚙️ Alert Configuration</div>', unsafe_allow_html=True)
    
    # Initialize alert config in session state
    if 'alert_config' not in st.session_state:
        st.session_state.alert_config = {
            'margin_threshold': 20,
            'concentration_threshold': 80,
            'enable_email': False,
            'enable_slack': False,
            'email_recipients': '',
            'slack_webhook': ''
        }
    
    config = st.session_state.alert_config
    
    config['margin_threshold'] = st.slider(
        "Margin Alert Threshold (%)",
        0, 50, config['margin_threshold'],
        help="Alert when any product margin falls below this"
    )
    
    config['concentration_threshold'] = st.slider(
        "Concentration Alert (%)",
        50, 95, config['concentration_threshold'],
        help="Alert when top N products exceed this % of profit"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        config['enable_email'] = st.checkbox("Email Alerts", config['enable_email'])
    with col2:
        config['enable_slack'] = st.checkbox("Slack Alerts", config['enable_slack'])
    
    if config['enable_email']:
        config['email_recipients'] = st.text_input(
            "Email Recipients (comma-separated)",
            config['email_recipients'],
            placeholder="analyst@company.com, manager@company.com"
        )
    
    if config['enable_slack']:
        config['slack_webhook'] = st.text_input(
            "Slack Webhook URL",
            config['slack_webhook'],
            type="password",
            placeholder="https://hooks.slack.com/services/..."
        )
    
    # Test alert button
    if st.button("🧪 Test Alert", key="test_alert"):
        st.success("Test alert sent! (Simulation)")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    return config

def check_alerts(df, product_metrics, cost_diagnostics, alert_config):
    """Check for alert conditions and return list of triggered alerts."""
    alerts = []
    
    # Margin alerts
    critical_margin = cost_diagnostics[cost_diagnostics['Gross Margin %'] < alert_config['margin_threshold']]
    for _, prod in critical_margin.iterrows():
        alerts.append({
            'type': 'margin',
            'severity': 'critical',
            'message': f"{prod['Product Name']} margin at {prod['Gross Margin %']:.1f}% (threshold: {alert_config['margin_threshold']}%)",
            'product': prod['Product Name'],
            'value': prod['Gross Margin %']
        })
    
    # Concentration alerts
    total_profit = product_metrics['Gross Profit'].sum()
    product_metrics_sorted = product_metrics.sort_values('Gross Profit', ascending=False)
    product_metrics_sorted['Cum Profit %'] = (product_metrics_sorted['Gross Profit'].cumsum() / total_profit) * 100
    top_n = (product_metrics_sorted['Cum Profit %'] <= alert_config['concentration_threshold']).sum()
    concentration_pct = (top_n / len(product_metrics_sorted)) * 100
    
    if concentration_pct < 30:  # High concentration
        alerts.append({
            'type': 'concentration',
            'severity': 'warning',
            'message': f"High concentration: {top_n} products ({concentration_pct:.1f}%) drive {alert_config['concentration_threshold']}% of profit",
            'value': concentration_pct
        })
    
    # Negative profit alerts
    negative_profit = cost_diagnostics[cost_diagnostics['Profit per Unit'] < 0]
    for _, prod in negative_profit.iterrows():
        alerts.append({
            'type': 'negative_profit',
            'severity': 'critical',
            'message': f"{prod['Product Name']} has negative unit profit: ${prod['Profit per Unit']:.2f}",
            'product': prod['Product Name'],
            'value': prod['Profit per Unit']
        })
    
    return alerts

def alerts_dashboard_tab(df, product_metrics, cost_diagnostics, alert_config):
    """Render Alerts Dashboard."""
    st.markdown('<div class="section-header"><span class="section-icon" style="background: linear-gradient(135deg, #ef4444, #dc2626);">🚨</span><span class="section-title">Alerts & Monitoring</span></div>', unsafe_allow_html=True)
    
    alerts = check_alerts(df, product_metrics, cost_diagnostics, alert_config)
    
    if alerts:
        st.markdown(f'<div class="alert-banner"><span class="alert-icon">🔔</span><div class="alert-content"><div class="alert-title">{len(alerts)} Active Alert(s)</div><div class="alert-text">Review and take action on the following conditions</div></div></div>', unsafe_allow_html=True)
        
        for alert in alerts:
            severity_colors = {
                'critical': ('var(--accent-danger)', '🔴'),
                'warning': ('var(--accent-warning)', '🟡'),
                'info': ('var(--accent-primary)', '🔵')
            }
            color, icon = severity_colors.get(alert['severity'], ('var(--text-secondary)', '⚪'))
            
            st.markdown(f"""
            <div class="alert-config-card" style="border-left: 4px solid {color};">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div>
                        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                            <span>{icon}</span>
                            <strong style="color: {color}; text-transform: uppercase; font-size: 0.75rem;">{alert['severity']}</strong>
                            <span style="color: var(--text-muted); font-size: 0.75rem;">{alert['type'].replace('_', ' ').title()}</span>
                        </div>
                        <div style="color: var(--text-secondary);">{alert['message']}</div>
                    </div>
                    <button class="export-btn" style="padding: 0.375rem 0.75rem; font-size: 0.7rem;">Acknowledge</button>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-box" style="background: linear-gradient(135deg, rgba(0, 212, 170, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%); border-color: rgba(0, 212, 170, 0.3); border-left-color: #00d4aa;">
            <div class="insight-title" style="color: #00d4aa;">✅ No Active Alerts</div>
            <div class="insight-text">All monitored metrics are within configured thresholds.</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Alert history (simulated)
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown("#### 📜 Alert History (Simulated)")
    
    history = pd.DataFrame({
        'Timestamp': pd.date_range(end=datetime.now(), periods=10, freq='D'),
        'Type': ['Margin', 'Concentration', 'Margin', 'Negative Profit', 'Margin', 'Concentration', 'Margin', 'Margin', 'Volume', 'Margin'],
        'Severity': ['Critical', 'Warning', 'Warning', 'Critical', 'Info', 'Warning', 'Warning', 'Info', 'Info', 'Warning'],
        'Product': ['Kazookles', 'Portfolio', 'Milk Chocolate', 'Kazookles', 'Gobstopper', 'Portfolio', 'Fudge Mallows', 'Nutty Crunch', 'Laffy Taffy', 'Triple Dazzle'],
        'Status': ['Active', 'Active', 'Resolved', 'Active', 'Resolved', 'Active', 'Resolved', 'Resolved', 'Resolved', 'Resolved']
    })
    
    st.dataframe(history, use_container_width=True, hide_index=True,
                 column_config={
                     'Timestamp': st.column_config.DatetimeColumn(format="MMM DD, HH:mm"),
                     'Severity': st.column_config.SelectboxColumn(options=['Critical', 'Warning', 'Info']),
                     'Status': st.column_config.SelectboxColumn(options=['Active', 'Resolved', 'Acknowledged'])
                 })
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    # Load data
    df, product_metrics, division_metrics, pareto_metrics, cost_diagnostics, region_metrics, state_metrics, monthly, quarterly = load_data()
    
    # Generate insights
    insights = [
        {"category": "Top Performers", "details": "Top 5 products by profit: Wonka Bar -Scrumdiddlyumptious, Wonka Bar - Triple Dazzle Caramel, Wonka Bar - Milk Chocolate, Wonka Bar - Nutty Crunch Surprise, Wonka Bar - Fudge Mallows"},
        {"category": "Margin Leaders", "details": "Top 5 products by margin: Everlasting Gobstopper, Hair Toffee, Wonka Bar - Nutty Crunch Surprise, Wonka Bar -Scrumdiddlyumptious, Wonka Bar - Fudge Mallows"},
        {"category": "Margin Risk", "details": "2 products have high sales but below-median margins"},
        {"category": "Critical Risk Products", "details": "1 products flagged with critical margin risk (<20% margin)"},
        {"category": "Division Performance", "details": "Best: Chocolate (67.5% avg margin) | Worst: Other (37.7% avg margin)"},
        {"category": "Concentration Risk", "details": "Revenue: 26.7% of products drive 80% of revenue | Profit: 26.7% of products drive 80% of profit"}
    ]
    
    # Sidebar
    with st.sidebar:
        # Theme toggle at top
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("""
            <div style="text-align: center; padding: 1rem 0; border-bottom: 1px solid var(--border-color); margin-bottom: 1rem;">
                <div style="font-size: 1.5rem; font-weight: 800; background: linear-gradient(90deg, #ff6b35, #f7931e); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Nassau Candy</div>
                <div style="font-size: 0.75rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.1em;">Profitability Analytics</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            theme_icon = "☀️" if st.session_state.theme == 'dark' else "🌙"
            if st.button(theme_icon, key="theme_toggle", help="Toggle theme"):
                st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
                st.rerun()
        
        # Date range
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Date Range</div>', unsafe_allow_html=True)
        min_date = df['Order Date'].min()
        max_date = df['Order Date'].max()
        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            label_visibility="collapsed"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Division filter
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Division Filter</div>', unsafe_allow_html=True)
        divisions = ["All Divisions"] + sorted(df['Division'].unique().tolist())
        selected_division = st.selectbox("Select Division", divisions, label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Margin threshold
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Minimum Margin Threshold</div>', unsafe_allow_html=True)
        margin_threshold = st.slider("Margin Threshold", 0, 100, 0, label_visibility="collapsed")
        st.markdown(f'<div style="text-align: right; color: var(--text-muted); font-size: 0.75rem;">{margin_threshold}%</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Product search
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Product Search</div>', unsafe_allow_html=True)
        search_term = st.text_input("Product Search", placeholder="Search products...", label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Comparison mode
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Comparison Mode</div>', unsafe_allow_html=True)
        compare_mode = st.checkbox("Compare with Previous Period", key="compare_mode")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Export section
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-title">Export Data</div>', unsafe_allow_html=True)
        export_col1, export_col2 = st.columns(2)
        with export_col1:
            st.markdown(get_csv_download_link(product_metrics, "product_metrics.csv"), unsafe_allow_html=True)
        with export_col2:
            st.markdown(get_csv_download_link(division_metrics, "division_metrics.csv"), unsafe_allow_html=True)
        st.markdown(get_pdf_download_link(df, "Nassau Candy Analysis", "nassau_candy_report.pdf"), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Alert Configuration
        alert_config = alert_config_sidebar()
        
        # Data freshness
        data_age = (pd.Timestamp.now() - df['Order Date'].max()).days
        freshness_class = "freshness-fresh" if data_age < 30 else "freshness-stale"
        freshness_text = "Fresh" if data_age < 30 else f"{data_age} days old"
        st.markdown(f"""
        <div style="margin-top: 1rem; text-align: center;">
            <span class="freshness-indicator {freshness_class}">
                📊 Data: {freshness_text}
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        # Keyboard shortcuts
        st.markdown("""
        <div style="margin-top: 2rem; padding: 1rem; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 12px;">
            <div style="color: var(--accent-primary); font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.5rem;">Shortcuts</div>
            <div style="color: var(--text-muted); font-size: 0.7rem; line-height: 1.8; font-family: 'JetBrains Mono', monospace;">
                <span class="shortcut-hint">T</span> Theme toggle<br>
                <span class="shortcut-hint">R</span> Refresh data<br>
                <span class="shortcut-hint">?</span> Help
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Main header with theme-aware styling
    st.markdown('<h1 class="main-header">Nassau Candy Distributor</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Product Line Profitability & Margin Performance Analysis</p>', unsafe_allow_html=True)
    
    # Apply date filter
    if len(date_range) == 2:
        start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        df_filtered = df[(df['Order Date'] >= start_date) & (df['Order Date'] <= end_date)]
    else:
        df_filtered = df
    
    # Comparison: previous period
    prev_df = None
    if compare_mode and len(date_range) == 2:
        period_days = (end_date - start_date).days
        prev_start = start_date - pd.Timedelta(days=period_days)
        prev_end = start_date - pd.Timedelta(days=1)
        prev_df = df[(df['Order Date'] >= prev_start) & (df['Order Date'] <= prev_end)]
        if len(prev_df) > 0:
            st.markdown(f"""
            <div class="insight-box" style="background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%); border-color: rgba(59, 130, 246, 0.3); border-left-color: #3b82f6;">
                <div class="insight-title" style="color: #3b82f6;">📊 Comparison Mode Active</div>
                <div class="insight-text">Comparing <strong>{start_date.strftime('%b %d, %Y')} – {end_date.strftime('%b %d, %Y')}</strong> vs <strong>{prev_start.strftime('%b %d, %Y')} – {prev_end.strftime('%b %d, %Y')}</strong> ({len(prev_df)} prior period records)</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Critical alert banner
    critical_products = cost_diagnostics[cost_diagnostics['Risk Flags'].str.contains('Critical|Negative', na=False)]
    if len(critical_products) > 0:
        for _, prod in critical_products.iterrows():
            st.markdown(f"""
            <div class="alert-banner">
                <span class="alert-icon pulse-alert">🚨</span>
                <div class="alert-content">
                    <div class="alert-title">Critical Margin Alert</div>
                    <div class="alert-text"><strong>{prod['Product Name']}</strong> ({prod['Division']}) — Margin: {prod['Gross Margin %']:.1f}% | Profit/Unit: ${prod['Profit per Unit']:.2f} | {prod['Risk Flags']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # KPI Row with comparison
    create_kpi_row(df_filtered, product_metrics, division_metrics, prev_df)
    
    # Tabs - Expanded with new strategic & operational tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10, tab11 = st.tabs([
        "📊 Product Profitability",
        "🏭 Division Performance",
        "⚠️ Cost & Margin Diagnostics",
        "🧮 What-If Simulator",
        "🎯 SKU Scorecard",
        "📈 Profit Concentration",
        "📅 Temporal Trends",
        "🏭 Factory Analysis",
        "📦 Inventory & Supply Chain",
        "📋 Budget vs Actual",
        "🚨 Alerts & Monitoring"
    ])
    
    with tab1:
        product_profitability_tab(df_filtered, product_metrics, cost_diagnostics, selected_division, margin_threshold, search_term)
    
    with tab2:
        division_performance_tab(df_filtered, division_metrics, product_metrics, selected_division)
    
    with tab3:
        cost_margin_diagnostics_tab(df_filtered, cost_diagnostics, product_metrics, selected_division, margin_threshold)
    
    with tab4:
        # Filter cost data for selected division
        filtered_cost = cost_diagnostics.copy()
        if selected_division != "All Divisions":
            filtered_cost = filtered_cost[filtered_cost['Division'] == selected_division]
        filtered_cost = filtered_cost[filtered_cost['Gross Margin %'] >= margin_threshold]
        what_if_simulator_ui(filtered_cost, product_metrics)
    
    with tab5:
        sku_scorecard_tab(product_metrics, cost_diagnostics)
    
    with tab6:
        profit_concentration_tab(pareto_metrics, product_metrics, df_filtered, selected_division)
    
    with tab7:
        temporal_trends_tab(monthly, quarterly, df_filtered)
    
    with tab8:
        factory_analysis_tab(df_filtered)
    
    with tab9:
        inventory_analysis_tab(df_filtered, product_metrics)
    
    with tab10:
        budget_planning_tab(df_filtered, division_metrics)
    
    with tab11:
        alerts_dashboard_tab(df_filtered, product_metrics, cost_diagnostics, alert_config)

if __name__ == "__main__":
    main()