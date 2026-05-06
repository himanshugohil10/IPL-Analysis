# charts/distribution_charts.py

"""
Distribution and density visualization charts.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Optional


def create_score_distribution(
    df: pd.DataFrame,
    score_col: str = 'total_runs',
    group_col: str = 'era',
    title: str = "Score Distribution by Era",
    bin_size: int = 10
) -> go.Figure:
    """
    Create overlaid histograms showing score distributions by era.
    """
    fig = go.Figure()
    
    era_colors = {
        'Classical IPL': 'rgba(52, 152, 219, 0.6)',
        'Analytical IPL': 'rgba(46, 204, 113, 0.6)',
        'Intent Revolution': 'rgba(230, 126, 34, 0.6)',
        'Hyper Aggression': 'rgba(231, 76, 60, 0.6)',
        'Pre-Impact Era': 'rgba(52, 152, 219, 0.6)',
        'Impact Player Era': 'rgba(231, 76, 60, 0.6)'
    }
    
    if group_col in df.columns:
        groups = sorted(df[group_col].dropna().unique())
        for group in groups:
            group_data = df[df[group_col] == group][score_col].dropna()
            if len(group_data) == 0:
                continue
            color = era_colors.get(str(group), 'rgba(150, 150, 150, 0.6)')
            fig.add_trace(go.Histogram(
                x=group_data,
                name=str(group),
                xbins=dict(size=bin_size),
                marker_color=color,
                opacity=0.7,
                histnorm='probability',
                hovertemplate=f"{group}<br>Score: %{{x}}<br>Density: %{{y:.3f}}<extra></extra>"
            ))
        
        fig.update_layout(barmode='overlay')
    else:
        fig.add_trace(go.Histogram(
            x=df[score_col].dropna(),
            xbins=dict(size=bin_size),
            marker_color='#e74c3c',
            histnorm='probability',
            name='All Scores'
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Total Score",
        yaxis_title="Density",
        template='plotly_white',
        height=500,
        hovermode='x unified',
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_era_comparison_violin(
    df: pd.DataFrame,
    value_col: str = 'total_runs',
    group_col: str = 'era',
    title: str = "Score Distribution: Violin Plot by Era"
) -> go.Figure:
    """
    Create violin plots comparing score distributions across eras.
    """
    era_colors = {
        'Classical IPL': '#3498db',
        'Analytical IPL': '#2ecc71',
        'Intent Revolution': '#e67e22',
        'Hyper Aggression': '#e74c3c'
    }
    
    fig = go.Figure()
    
    if group_col in df.columns:
        groups = sorted(df[group_col].dropna().unique())
        for group in groups:
            group_data = df[df[group_col] == group][value_col].dropna()
            if len(group_data) == 0:
                continue
            color = era_colors.get(str(group), '#999999')
            fig.add_trace(go.Violin(
                y=group_data,
                name=str(group),
                box_visible=True,
                meanline_visible=True,
                fillcolor=color,
                line_color=color,
                opacity=0.8,
                points='outliers',
                hovertemplate=f"{group}<br>Score: %{{y}}<extra></extra>"
            ))
    
    fig.update_layout(
        title=title,
        yaxis_title=value_col.replace('_', ' ').title(),
        template='plotly_white',
        height=500,
        showlegend=True,
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_phase_heatmap(
    df: pd.DataFrame,
    x_col: str = 'season',
    y_col: str = 'phase',
    z_col: str = 'avg_run_rate',
    title: str = "Phase Performance Heatmap"
) -> go.Figure:
    """
    Create a heatmap showing phase-level metrics over time.
    """
    pivot = df.pivot_table(
        values=z_col,
        index=y_col,
        columns=x_col,
        aggfunc='mean'
    )
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns,
        y=pivot.index,
        colorscale='RdYlBu_r',
        text=np.round(pivot.values, 2),
        texttemplate='%{text}',
        textfont={"size": 11},
        hovertemplate=(
            f"Season: %{{x}}<br>"
            f"Phase: %{{y}}<br>"
            f"{z_col}: %{{z:.2f}}<extra></extra>"
        ),
        colorbar=dict(title=z_col.replace('_', ' ').title())
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=400,
        xaxis_title="Season",
        yaxis_title="Phase"
    )
    
    return fig


def create_team_scatter(
    df: pd.DataFrame,
    x_col: str = 'avg_score_per_inn',
    y_col: str = 'boundary_dep',
    size_col: str = 'n_innings',
    color_col: str = 'era',
    title: str = "Team Scoring Profile"
) -> go.Figure:
    """
    Create a scatter plot showing team profiles.
    """
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        size=size_col if size_col in df.columns else None,
        color=color_col if color_col in df.columns else None,
        hover_name=df.get('batting_team', df.index) if 'batting_team' in df.columns else None,
        hover_data=['season'] if 'season' in df.columns else None,
        title=title,
        template='plotly_white',
        height=500,
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    
    fig.update_traces(
        marker=dict(line=dict(width=1, color='white')),
        selector=dict(mode='markers')
    )
    
    return fig