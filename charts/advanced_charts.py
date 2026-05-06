# charts/advanced_charts.py

"""
Advanced analytical charts including correlations and rolling metrics.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Optional, Tuple


def create_correlation_heatmap(
    df: pd.DataFrame,
    columns: List[str],
    title: str = "Metric Correlation Matrix"
) -> go.Figure:
    """
    Create a correlation heatmap between selected metrics.
    """
    corr = df[columns].corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        colorscale='RdBu_r',
        zmid=0,
        text=np.round(corr.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        hovertemplate="%{x} vs %{y}<br>Correlation: %{z:.3f}<extra></extra>",
        colorbar=dict(title="Correlation")
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=550,
        width=700
    )
    
    return fig


def create_percentile_bands(
    df: pd.DataFrame,
    x_col: str = 'season',
    y_col: str = 'avg_score',
    pct_cols: List[str] = None,
    title: str = "Score Distribution Percentiles"
) -> go.Figure:
    """
    Create a chart showing percentile bands over time.
    """
    fig = go.Figure()
    
    # Look for percentile columns
    if pct_cols is None:
        candidate_cols = [c for c in df.columns if 'p' in c.lower() and c != 'phase']
        if candidate_cols:
            pct_cols = candidate_cols
        else:
            # Use the main metric
            pct_cols = [y_col]
    
    colors = ['rgba(231, 76, 60, 0.2)', 'rgba(231, 76, 60, 0.4)', 
              'rgba(231, 76, 60, 0.6)', 'rgba(231, 76, 60, 0.8)']
    
    # Add main line
    fig.add_trace(go.Scatter(
        x=df[x_col],
        y=df[y_col],
        mode='lines+markers',
        name='Average',
        line=dict(color='#c0392b', width=3),
        marker=dict(size=8)
    ))
    
    # Add percentile fill if available
    lower_cols = [c for c in pct_cols if '25' in c or 'p25' in c.lower()]
    upper_cols = [c for c in pct_cols if '75' in c or 'p75' in c.lower()]
    
    if lower_cols and upper_cols:
        for lc, uc in zip(lower_cols[:2], upper_cols[:2]):
            if lc in df.columns and uc in df.columns:
                fig.add_trace(go.Scatter(
                    x=pd.concat([df[x_col], df[x_col][::-1]]),
                    y=pd.concat([df[uc], df[lc][::-1]]),
                    fill='toself',
                    fillcolor='rgba(231, 76, 60, 0.2)',
                    line=dict(color='rgba(255,255,255,0)'),
                    hoverinfo='skip',
                    name='25-75 percentile'
                ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        template='plotly_white',
        height=500,
        hovermode='x unified',
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_rolling_metric_chart(
    df: pd.DataFrame,
    x_col: str = 'season',
    y_col: str = 'avg_score',
    window: int = 3,
    title: str = "Rolling Average Trend"
) -> go.Figure:
    """
    Create a chart with rolling average trend.
    """
    df_sorted = df.sort_values(x_col).copy()
    
    fig = go.Figure()
    
    # Original values
    fig.add_trace(go.Scatter(
        x=df_sorted[x_col],
        y=df_sorted[y_col],
        mode='markers',
        name='Original',
        marker=dict(size=8, color='#bdc3c7'),
        hovertemplate=f"<b>%{{x}}</b><br>{y_col}: %{{y:.2f}}<extra></extra>"
    ))
    
    # Rolling average
    rolling = df_sorted[y_col].rolling(window=window, min_periods=1).mean()
    fig.add_trace(go.Scatter(
        x=df_sorted[x_col],
        y=rolling,
        mode='lines',
        name=f'{window}-Season Rolling Avg',
        line=dict(color='#e74c3c', width=3),
        hovertemplate=f"Rolling {y_col}: %{{y:.2f}}<extra></extra>"
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        template='plotly_white',
        height=450,
        hovermode='x unified',
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_bubble_evolution(
    df: pd.DataFrame,
    x_col: str = 'season_int',
    y_col: str = 'avg_score',
    size_col: str = 'n_matches',
    color_col: str = 'era',
    hover_name: str = 'season',
    title: str = "Scoring Evolution Bubble Chart"
) -> go.Figure:
    """
    Create an animated bubble chart showing metric evolution.
    """
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        size=size_col if size_col in df.columns else None,
        color=color_col if color_col in df.columns else None,
        hover_name=hover_name if hover_name in df.columns else None,
        title=title,
        template='plotly_white',
        height=500,
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    
    fig.update_traces(
        marker=dict(
            line=dict(width=1.5, color='white'),
            sizemode='area',
            sizeref=2.*max(df[size_col])/(30.**2) if size_col in df.columns else None,
        ),
        selector=dict(mode='markers')
    )
    
    return fig