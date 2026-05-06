# charts/comparison_charts.py

"""
Comparison charts for teams, venues, and eras.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Optional, Dict


def create_era_radar(
    df: pd.DataFrame,
    metrics: List[str],
    group_col: str = 'era',
    title: str = "Era Comparison Radar"
) -> go.Figure:
    """
    Create a radar/spider chart comparing eras across metrics.
    """
    fig = go.Figure()
    
    era_colors = {
        'Classical IPL': '#3498db',
        'Analytical IPL': '#2ecc71',
        'Intent Revolution': '#e67e22',
        'Hyper Aggression': '#e74c3c'
    }
    
    if group_col in df.columns:
        groups = sorted(df[group_col].dropna().unique())
        for group in groups:
            group_data = df[df[group_col] == group]
            if len(group_data) == 0:
                continue
            
            values = []
            for metric in metrics:
                if metric in group_data.columns:
                    values.append(group_data[metric].mean())
            
            color = era_colors.get(str(group), '#999999')
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=metrics,
                name=str(group),
                fill='toself',
                line_color=color,
                opacity=0.6,
                hovertemplate=f"{group}<br>%{{theta}}: %{{r:.2f}}<extra></extra>"
            ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, max([max(trace.r) if hasattr(trace, 'r') else 0 for trace in fig.data]) * 1.1]
            )
        ),
        title=title,
        template='plotly_white',
        height=550,
        showlegend=True,
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_era_metric_heatmap(
    df: pd.DataFrame,
    metrics: List[str],
    group_col: str = 'era',
    title: str = "Era Comparison Heatmap"
) -> go.Figure:
    """
    Create a normalized heatmap to compare eras across batting metrics.
    """
    if group_col not in df.columns or not metrics:
        return go.Figure()

    metric_labels = {
        'avg_score': 'Avg Score',
        'avg_run_rate': 'Run Rate',
        'six_pct': 'Six %',
        'boundary_dep': 'Boundary Dependence',
        'freq_200plus': '200+ Frequency',
    }

    ordered = df[[group_col] + metrics].dropna(subset=[group_col]).copy()
    if ordered.empty:
        return go.Figure()

    heatmap_frame = ordered.groupby(group_col, observed=False)[metrics].mean()
    if heatmap_frame.empty:
        return go.Figure()

    normalized = heatmap_frame.copy()
    for metric in metrics:
        series = heatmap_frame[metric]
        spread = series.max() - series.min()
        if spread == 0:
            normalized[metric] = 0.5
        else:
            normalized[metric] = (series - series.min()) / spread

    text_matrix = [
        [f"{heatmap_frame.loc[era, metric]:.2f}" for metric in metrics]
        for era in heatmap_frame.index
    ]

    fig = go.Figure(
        data=go.Heatmap(
            z=normalized.values,
            x=[metric_labels.get(metric, metric.replace('_', ' ').title()) for metric in metrics],
            y=heatmap_frame.index.tolist(),
            text=text_matrix,
            texttemplate="%{text}",
            colorscale=[
                [0.0, '#f6efe8'],
                [0.5, '#f2a65a'],
                [1.0, '#b33f62'],
            ],
            colorbar=dict(title="Relative Intensity"),
            hovertemplate="Era: %{y}<br>Metric: %{x}<br>Value: %{text}<extra></extra>",
        )
    )

    fig.update_layout(
        title=title,
        template='plotly_white',
        height=420,
        xaxis_title="Metric",
        yaxis_title="Era",
        margin=dict(t=60, b=40, l=40, r=20),
    )

    return fig


def create_team_comparison_chart(
    df: pd.DataFrame,
    team_col: str = 'batting_team',
    metric_col: str = 'avg_score_per_inn',
    top_n: int = 10,
    title: str = "Team Comparison",
    horizontal: bool = True
) -> go.Figure:
    """
    Create a bar chart comparing top teams on a metric.
    """
    # Aggregate to team level (latest or average)
    team_agg = df.groupby(team_col)[metric_col].mean().sort_values(ascending=False)
    
    if top_n and top_n > 0:
        team_agg = team_agg.head(top_n)
    
    if horizontal:
        fig = go.Figure(go.Bar(
            x=team_agg.values,
            y=team_agg.index,
            orientation='h',
            marker=dict(
                color=team_agg.values,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title=metric_col.replace('_', ' ').title())
            ),
            hovertemplate=f"<b>%{{y}}</b><br>{metric_col}: %{{x:.2f}}<extra></extra>"
        ))
    else:
        fig = go.Figure(go.Bar(
            x=team_agg.index,
            y=team_agg.values,
            marker_color='#e74c3c',
            hovertemplate=f"<b>%{{x}}</b><br>{metric_col}: %{{y:.2f}}<extra></extra>"
        ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500 if horizontal else 400,
        showlegend=False,
        xaxis_title=metric_col.replace('_', ' ').title() if not horizontal else "",
        yaxis_title="" if horizontal else metric_col.replace('_', ' ').title()
    )
    
    return fig


def create_phase_bar_chart(
    df: pd.DataFrame,
    phase_col: str = 'phase',
    metric_col: str = 'run_rate',
    color_col: str = 'era',
    title: str = "Phase Analysis"
) -> go.Figure:
    """
    Create a grouped bar chart for phase comparisons.
    """
    phase_order = ['Powerplay', 'Middle Overs', 'Death Overs']
    
    fig = go.Figure()
    
    if color_col in df.columns:
        groups = sorted(df[color_col].dropna().unique())
        era_colors = {
            'Classical IPL': '#3498db',
            'Analytical IPL': '#2ecc71',
            'Intent Revolution': '#e67e22',
            'Hyper Aggression': '#e74c3c',
            'Pre-Impact Era': '#3498db',
            'Impact Player Era': '#e74c3c'
        }
        
        for group in groups:
            group_data = df[df[color_col] == group]
            if phase_col in group_data.columns and metric_col in group_data.columns:
                # Calculate mean per phase
                phase_means = group_data.groupby(phase_col)[metric_col].mean()
                # Order phases
                ordered_values = []
                ordered_phases = []
                for p in phase_order:
                    if p in phase_means.index:
                        ordered_values.append(phase_means[p])
                        ordered_phases.append(p)
                
                color = era_colors.get(str(group), '#999999')
                fig.add_trace(go.Bar(
                    x=ordered_phases,
                    y=ordered_values,
                    name=str(group),
                    marker_color=color,
                    hovertemplate=f"<b>{group}</b><br>Phase: %{{x}}<br>{metric_col}: %{{y:.2f}}<extra></extra>"
                ))
        
        fig.update_layout(barmode='group')
    
    fig.update_layout(
        title=title,
        xaxis_title="Phase",
        yaxis_title=metric_col.replace('_', ' ').title(),
        template='plotly_white',
        height=450,
        legend=dict(orientation='h', y=1.02),
        bargap=0.15,
        bargroupgap=0.1
    )
    
    return fig


def create_venue_comparison_chart(
    df: pd.DataFrame,
    venue_col: str = 'venue',
    metric_col: str = 'avg_score',
    top_n: int = 15,
    title: str = "Venue Batting Friendly Rankings",
    horizontal: bool = True
) -> go.Figure:
    """
    Create a chart ranking venues by batting friendliness.
    """
    venue_agg = df.groupby(venue_col)[metric_col].mean().sort_values(ascending=True)
    
    if top_n and top_n > 0:
        venue_agg = venue_agg.tail(top_n)
    
    short_labels = [
        venue if len(str(venue)) <= 30 else str(venue)[:27].rstrip() + '...'
        for venue in venue_agg.index
    ]

    fig = go.Figure(go.Bar(
        y=short_labels,
        x=venue_agg.values,
        orientation='h',
        customdata=list(venue_agg.index),
        marker=dict(
            color=venue_agg.values,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title=metric_col.replace('_', ' ').title())
        ),
        hovertemplate=f"<b>%{{customdata}}</b><br>{metric_col}: %{{x:.1f}}<extra></extra>"
    ))
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=550,
        showlegend=False,
        xaxis_title=metric_col.replace('_', ' ').title()
    )
    
    return fig
