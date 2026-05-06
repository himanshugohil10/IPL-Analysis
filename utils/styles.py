"""
Custom styling utilities for the dashboard.
"""

import streamlit as st


def apply_custom_css():
    """Apply custom CSS styling to the dashboard."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

            :root {
                --app-bg: #f6f7fb;
                --surface: #ffffff;
                --surface-alt: #f2f4f7;
                --surface-soft: #fafbfc;
                --border: #d9dee7;
                --border-strong: #c8d0dc;
                --text: #1f2937;
                --text-muted: #667085;
                --accent: #d9485f;
                --accent-soft: #fcebed;
                --accent-hover: #bf3e52;
                --info: #2f6fed;
                --warning: #f59e0b;
                --success: #1f9d63;
                --danger: #dc4c64;
                --shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
            }

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                color: var(--text);
            }

            .stApp {
                background: linear-gradient(180deg, #fbfcfe 0%, var(--app-bg) 100%);
            }

            .main .block-container {
                padding-top: 2rem;
                padding-bottom: 2rem;
            }

            h1 {
                font-size: 2rem !important;
                font-weight: 700 !important;
                color: var(--text) !important;
                border-bottom: 3px solid var(--accent);
                padding-bottom: 0.75rem;
                margin-bottom: 1.5rem;
                letter-spacing: -0.02em;
            }

            h2 {
                font-size: 1.5rem !important;
                font-weight: 600 !important;
                color: var(--text) !important;
                margin-top: 2rem;
                margin-bottom: 1rem;
                letter-spacing: -0.01em;
            }

            h3, h4 {
                color: var(--text) !important;
            }

            p, li, label, .stMarkdown, .stCaption {
                color: var(--text);
            }

            div[data-testid="stMetric"] {
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: 14px;
                padding: 1rem;
                box-shadow: var(--shadow);
            }

            div[data-testid="stMetric"] label {
                color: var(--text-muted) !important;
                font-size: 0.8rem !important;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
                color: var(--text) !important;
                font-size: 1.75rem !important;
                font-weight: 700 !important;
            }

            .insight-box,
            .highlight-box,
            .warning-box,
            .success-box {
                padding: 1.1rem 1.4rem;
                border-radius: 10px;
                margin: 1rem 0;
                font-size: 0.95rem;
                line-height: 1.6;
                border: 1px solid var(--border);
                background: var(--surface);
                color: var(--text);
            }

            .insight-box {
                border-left: 4px solid var(--info);
                background: #eef4ff;
            }

            .highlight-box {
                border-left: 4px solid var(--warning);
                background: #fff7e8;
            }

            .warning-box {
                border-left: 4px solid var(--danger);
                background: #fff0f3;
            }

            .success-box {
                border-left: 4px solid var(--success);
                background: #edf9f2;
            }

            section[data-testid="stSidebar"] {
                background: var(--surface-soft);
                border-right: 1px solid var(--border);
            }

            section[data-testid="stSidebar"] .stMarkdown,
            section[data-testid="stSidebar"] label,
            section[data-testid="stSidebar"] p,
            section[data-testid="stSidebar"] .stCaption {
                color: var(--text) !important;
            }

            .sidebar-brand {
                text-align: center;
                padding: 1.2rem 0 0.6rem 0;
            }

            .sidebar-brand h1 {
                font-size: 1.75rem !important;
                border: none;
                margin: 0;
                padding: 0;
                color: var(--accent) !important;
            }

            .sidebar-brand p {
                margin: 0.35rem 0 0 0;
                color: var(--text-muted) !important;
                font-size: 0.9rem;
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 0.35rem;
                background: transparent;
            }

            .stTabs [data-baseweb="tab"] {
                border-radius: 10px 10px 0 0;
                padding: 0.6rem 1.1rem;
                font-weight: 500;
                font-size: 0.92rem;
                background: var(--surface-alt);
                color: var(--text-muted);
                border: 1px solid var(--border);
            }

            .stTabs [data-baseweb="tab"][aria-selected="true"] {
                background: var(--accent-soft);
                color: var(--accent);
                border-color: #f3c6ce;
            }

            .stButton button {
                border-radius: 10px;
                font-weight: 600;
                transition: all 0.2s ease;
                border: 1px solid var(--border-strong);
                color: var(--text);
                background: var(--surface);
            }

            .stButton button:hover {
                border-color: var(--accent);
                color: var(--accent);
                background: var(--accent-soft);
            }

            .stButton button[kind="primary"] {
                background: var(--accent);
                color: #ffffff;
                border-color: var(--accent);
            }

            .stButton button[kind="primary"]:hover {
                background: var(--accent-hover);
                color: #ffffff;
                border-color: var(--accent-hover);
            }

            .stSelectbox > div > div,
            .stMultiSelect > div > div,
            .stTextInput > div > div > input,
            .stNumberInput > div > div > input,
            .stSlider,
            .stExpander {
                background: var(--surface);
            }

            .dataframe {
                font-size: 0.85rem !important;
                border-radius: 10px;
                overflow: hidden;
            }

            .dataframe th {
                background: #eef1f6 !important;
                color: var(--text) !important;
                font-weight: 600 !important;
            }

            .streamlit-expanderHeader {
                font-weight: 600 !important;
                color: var(--text) !important;
                background: var(--surface-soft);
                border-radius: 8px;
            }

            .js-plotly-plot {
                border-radius: 12px;
                box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
            }

            .conclusion-hero {
                background: linear-gradient(135deg, #fff2e8 0%, #fde2e4 48%, #e7f0ff 100%);
                border: 1px solid #f3d0cf;
                border-radius: 20px;
                padding: 1.5rem 1.6rem;
                margin: 1rem 0 1.4rem 0;
                box-shadow: var(--shadow);
            }

            .conclusion-hero h3 {
                margin: 0 0 0.55rem 0;
                font-size: 1.35rem;
                color: #7a2332 !important;
            }

            .conclusion-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 1rem;
                margin: 1rem 0 1.4rem 0;
            }

            .conclusion-card {
                border-radius: 16px;
                padding: 1.1rem 1.15rem;
                border: 1px solid rgba(31, 41, 55, 0.08);
                box-shadow: 0 10px 20px rgba(15, 23, 42, 0.05);
                min-height: 150px;
            }

            .conclusion-card h4 {
                margin: 0 0 0.45rem 0;
                font-size: 1rem;
            }

            .conclusion-card p {
                margin: 0;
                line-height: 1.6;
                font-size: 0.95rem;
            }

            .conclusion-card--rose {
                background: linear-gradient(180deg, #fff1f3 0%, #ffffff 100%);
            }

            .conclusion-card--gold {
                background: linear-gradient(180deg, #fff8e8 0%, #ffffff 100%);
            }

            .conclusion-card--blue {
                background: linear-gradient(180deg, #eef5ff 0%, #ffffff 100%);
            }

            .conclusion-card--green {
                background: linear-gradient(180deg, #eefbf3 0%, #ffffff 100%);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def insight_box(text: str, box_type: str = "info"):
    """Display a styled insight box."""
    box_classes = {
        "info": "insight-box",
        "highlight": "highlight-box",
        "warning": "warning-box",
        "success": "success-box",
    }
    box_class = box_classes.get(box_type, "insight-box")
    st.markdown(f'<div class="{box_class}">{text}</div>', unsafe_allow_html=True)


def section_header(title: str, description: str = None):
    """Display a styled section header."""
    st.markdown(f"## {title}")
    if description:
        st.markdown(f"*{description}*")
    st.markdown("---")


def metric_explanation(metric_name: str, description: str):
    """Display a metric with its explanation."""
    with st.expander(f"About: {metric_name}"):
        st.markdown(description)
