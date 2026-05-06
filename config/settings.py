# config/settings.py

"""
Global configuration for the IPL Analytics Dashboard.
"""

import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "analysis_outputs"
STYLES_DIR = BASE_DIR / "styles"

# ── Page Configuration ─────────────────────────────────────────────────────────
PAGE_CONFIG = {
    "page_title": "IPL Scoring Evolution Analytics",
    "page_icon": "🏏",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# ── Era Definitions ────────────────────────────────────────────────────────────
ERA_ORDER = [
    "Classical IPL",
    "Analytical IPL",
    "Intent Revolution",
    "Hyper Aggression"
]

ERA_COLORS = {
    "Classical IPL": "#3498db",
    "Analytical IPL": "#2ecc71",
    "Intent Revolution": "#e67e22",
    "Hyper Aggression": "#e74c3c"
}

# ── Phase Definitions ──────────────────────────────────────────────────────────
PHASES = ["Powerplay", "Middle Overs", "Death Overs"]
PHASE_COLORS = {
    "Powerplay": "#2ecc71",
    "Middle Overs": "#3498db",
    "Death Overs": "#e74c3c"
}

# ── Metric Descriptions ────────────────────────────────────────────────────────
METRIC_DESCRIPTIONS = {
    "avg_score": "Average first-innings total runs scored",
    "avg_run_rate": "Average runs per over across all deliveries",
    "boundary_pct": "Percentage of deliveries resulting in boundaries (4s + 6s)",
    "six_pct": "Percentage of deliveries resulting in sixes",
    "dot_pct": "Percentage of deliveries resulting in zero runs (dot balls)",
    "boundary_dep": "Percentage of total runs coming from boundaries",
    "six_four_ratio": "Ratio of sixes to fours (values > 0.5 indicate six-heavy batting)",
    "balls_per_bdry": "Average balls faced between boundaries",
    "rotation_pct": "Percentage of deliveries resulting in 1s, 2s, or 3s (strike rotation)",
    "freq_200plus": "Proportion of innings scoring 200 or more runs",
    "wkts_per_over": "Average wickets lost per over",
    "runs_per_wicket": "Average runs scored per wicket lost (batting efficiency)",
    "chase_success_pct": "Percentage of successful run chases"
}

# ── Color Palettes ─────────────────────────────────────────────────────────────
SEQUENTIAL_COLORS = [
    '#0d0887', '#46039f', '#7201a8', '#9b179e', '#bc3789',
    '#d8576b', '#ed7953', '#fb9f3a', '#fdca26', '#f0f921'
]

TEAM_COLORS_DEFAULT = [
    '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
    '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
]

# ── Chart Configuration ────────────────────────────────────────────────────────
CHART_TEMPLATE = "plotly_white"
CHART_HEIGHT_DEFAULT = 500
CHART_HEIGHT_SMALL = 350
CHART_HEIGHT_LARGE = 650

# ── Filter Defaults ────────────────────────────────────────────────────────────
DEFAULT_SEASONS = ('2008', '2025')
DEFAULT_ERAS = ERA_ORDER

# ── Cache Settings ──────────────────────────────────────────────────────────────
CACHE_TTL = 3600  # 1 hour

# ── Custom CSS ─────────────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    
    h1 {
        font-size: 2.2rem;
        border-bottom: 3px solid #e74c3c;
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
    }
    
    h2 {
        font-size: 1.6rem;
        color: #2c3e50;
        margin-top: 2rem;
    }
    
    h3 {
        font-size: 1.2rem;
        color: #34495e;
    }
    
    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 1rem;
        color: white;
    }
    
    div[data-testid="stMetric"] label {
        color: rgba(255,255,255,0.9) !important;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        padding: 0 1rem;
    }
    
    /* Insight boxes */
    .insight-box {
        background-color: #f0f4f8;
        border-left: 4px solid #3498db;
        padding: 1rem 1.5rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    .highlight-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem 1.5rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 0.85rem;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 4px 4px 0 0;
        padding: 0.5rem 1rem;
    }
    
    /* Button styling */
    .stButton button {
        border-radius: 6px;
        font-weight: 500;
    }
    
    /* Select boxes */
    .stSelectbox label, .stMultiSelect label {
        font-weight: 500;
        color: #2c3e50;
    }
</style>
"""