# charts/evolution_charts.py

"""
Time-series evolution charts for IPL scoring metrics.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Optional


def create_score_evolution_chart(
    df: pd.DataFrame,
    metric_col: str = 'avg_score',
    color_col: str = 'era',
    title: str = "IPL Scoring Evolution",
    y_label: str = "Average Score",
    show_median: bool = True,
    highlight_seasons: Optional[List[str]] = None
) -> go.Figure:
    """
    Create an interactive score evolution line chart with era highlighting.
    """
    fig = go.Figure()
    
    # Era-based coloring
    eras = df[color_col].dropna().unique() if color_col in df.columns else []
    era_colors = {
        'Classical IPL': '#3498db',
        'Analytical IPL': '#2ecc71',
        'Intent Revolution': '#e67e22',
        'Hyper Aggression': '#e74c3c',
        'Pre-Impact Era': '#3498db',
        'Impact Player Era': '#e74c3c'
    }
    
    if len(eras) > 0:
        for era in eras:
            era_data = df[df[color_col] == era].sort_values('season')
            if len(era_data) == 0:
                continue
            color = era_colors.get(str(era), '#999999')
            fig.add_trace(go.Scatter(
                x=era_data['season'],
                y=era_data[metric_col],
                mode='lines+markers',
                name=str(era),
                line=dict(color=color, width=3),
                marker=dict(size=10, color=color, line=dict(width=1, color='white')),
                hovertemplate=(
                    f"<b>%{{x}}</b><br>"
                    f"{y_label}: %{{y:.1f}}<br>"
                    f"Era: {era}<br>"
                    "<extra></extra>"
                )
            ))
    else:
        fig.add_trace(go.Scatter(
            x=df['season'],
            y=df[metric_col],
            mode='lines+markers',
            name=y_label,
            line=dict(color='#e74c3c', width=3),
            marker=dict(size=10),
            hovertemplate=f"<b>%{{x}}</b><br>{y_label}: %{{y:.1f}}<extra></extra>"
        ))
    
    # Add median line if requested
    if show_median and 'median_score' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['season'],
            y=df['median_score'],
            mode='lines',
            name='Median Score',
            line=dict(color='gray', width=1.5, dash='dash'),
            opacity=0.6,
            hovertemplate="Median: %{y:.1f}<extra></extra>"
        ))
    
    # Highlight specific seasons
    if highlight_seasons:
        highlight_df = df[df['season'].isin(highlight_seasons)]
        if len(highlight_df) > 0:
            fig.add_trace(go.Scatter(
                x=highlight_df['season'],
                y=highlight_df[metric_col],
                mode='markers',
                name='Key Seasons',
                marker=dict(
                    size=15, 
                    color='gold', 
                    symbol='star',
                    line=dict(width=2, color='darkorange')
                ),
                hovertemplate=f"<b>%{{x}}</b><br>{y_label}: %{{y:.1f}}<extra></extra>"
            ))
    
    # Layout
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=20, family='Inter, sans-serif'),
            x=0.01
        ),
        xaxis=dict(
            title="Season",
            gridcolor='rgba(0,0,0,0.05)',
            type='category'
        ),
        yaxis=dict(
            title=y_label,
            gridcolor='rgba(0,0,0,0.05)',
            zerolinecolor='rgba(0,0,0,0.1)'
        ),
        hovermode='x unified',
        template='plotly_white',
        height=500,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='right',
            x=1
        ),
        margin=dict(t=60, b=40, l=60, r=20)
    )
    
    return fig


def create_run_rate_evolution(
    df: pd.DataFrame,
    title: str = "Run Rate Evolution by Phase",
) -> go.Figure:
    """
    Create run rate evolution chart with phase breakdown.
    """
    fig = go.Figure()
    
    phase_colors = {
        'Powerplay': '#2ecc71',
        'Middle Overs': '#3498db',
        'Death Overs': '#e74c3c'
    }
    
    if 'phase' in df.columns:
        for phase in df['phase'].unique():
            phase_data = df[df['phase'] == phase].sort_values('season')
            if 'run_rate' not in phase_data.columns and 'avg_run_rate' in phase_data.columns:
                y_col = 'avg_run_rate'
            else:
                y_col = 'run_rate'
            
            color = phase_colors.get(phase, '#999999')
            fig.add_trace(go.Scatter(
                x=phase_data['season'],
                y=phase_data[y_col],
                mode='lines+markers',
                name=phase,
                line=dict(color=color, width=3),
                marker=dict(size=8),
                hovertemplate=f"<b>%{{x}}</b><br>{phase}: %{{y:.2f}}<extra></extra>"
            ))
    else:
        if 'avg_run_rate' in df.columns:
            y_col = 'avg_run_rate'
        elif 'run_rate' in df.columns:
            y_col = 'run_rate'
        else:
            fig.update_layout(
                title=title,
                xaxis_title="Season",
                yaxis_title="Run Rate",
                template='plotly_white',
                height=500,
            )
            return fig

        season_data = df.sort_values('season')
        fig.add_trace(go.Scatter(
            x=season_data['season'],
            y=season_data[y_col],
            mode='lines+markers',
            name='Overall Run Rate',
            line=dict(color='#e74c3c', width=3),
            marker=dict(size=9, color='#e74c3c'),
            fill='tozeroy',
            fillcolor='rgba(231, 76, 60, 0.12)',
            hovertemplate="<b>%{x}</b><br>Run Rate: %{y:.2f}<extra></extra>",
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Season",
        yaxis_title="Run Rate",
        template='plotly_white',
        height=500,
        hovermode='x unified',
        legend=dict(orientation='h', y=1.02)
    )
    
    return fig


def create_six_evolution_chart(
    df: pd.DataFrame,
    title: str = "Six-Hitting Evolution",
) -> go.Figure:
    """
    Create chart showing the evolution of six-hitting.
    """
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Sixes per innings
    fig.add_trace(
        go.Bar(
            x=df['season'],
            y=df.get('sixes_per_inn', df.get('avg_sixes_per_inn', [0])),
            name='Sixes per Innings',
            marker_color='#e74c3c',
            hovertemplate="%{x}<br>Sixes/Inn: %{y:.1f}<extra></extra>"
        ),
        secondary_y=False
    )
    
    # Six percentage line
    if 'six_pct' in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df['season'],
                y=df['six_pct'],
                mode='lines+markers',
                name='Six % of Deliveries',
                line=dict(color='#2c3e50', width=3),
                marker=dict(size=8, color='#2c3e50'),
                hovertemplate="Six %: %{y:.1f}%<extra></extra>"
            ),
            secondary_y=True
        )
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=500,
        hovermode='x unified',
        legend=dict(orientation='h', y=1.02),
        bargap=0.3
    )
    
    fig.update_yaxes(title_text="Sixes per Innings", secondary_y=False)
    fig.update_yaxes(title_text="Six Percentage (%)", secondary_y=True)
    
    return fig


def create_boundary_trends_chart(
    df: pd.DataFrame,
    title: str = "Six-to-Four Ratio Evolution"
) -> go.Figure:
    """
    Create a chart showing the evolution of boundary composition.
    """
    fig = go.Figure()
    
    # Add six-to-four ratio as bars
    fig.add_trace(go.Bar(
        x=df['season'],
        y=df.get('six_four_ratio', [0]),
        name='Six:Four Ratio',
        marker=dict(
            color=df.get('six_four_ratio', [0]),
            colorscale='Reds',
            showscale=True,
            colorbar=dict(title="Ratio")
        ),
        hovertemplate="%{x}<br>Ratio: %{y:.3f}<extra></extra>"
    ))
    
    # Add threshold line at 0.5
    fig.add_hline(
        y=0.5, 
        line_dash="dash", 
        line_color="red",
        annotation_text="Six-heavy threshold (0.5)",
        annotation_position="top right"
    )
    
    fig.update_layout(
        title=title,
        xaxis_title="Season",
        yaxis_title="Six-to-Four Ratio",
        template='plotly_white',
        height=450,
        showlegend=False
    )
    
    return fig


def create_dot_ball_trend_chart(
    df: pd.DataFrame,
    title: str = "Dot Ball Percentage Evolution"
) -> go.Figure:
    """
    Visualize the reduction in dot ball percentage over time.
    """
    fig = go.Figure()
    
    # Dot ball % area chart
    fig.add_trace(go.Scatter(
        x=df['season'],
        y=df['dot_pct'],
        mode='lines+markers',
        fill='tozeroy',
        name='Dot Ball %',
        line=dict(color='#e74c3c', width=3),
        fillcolor='rgba(231, 76, 60, 0.15)',
        hovertemplate="%{x}<br>Dot %: %{y:.1f}%<extra></extra>"
    ))
    
    # Add trend line
    from scipy import stats
    x_nums = range(len(df))
    y_vals = df['dot_pct'].values
    mask = ~np.isnan(y_vals)
    if mask.sum() > 1:
        slope, intercept, _, _, _ = stats.linregress(
            np.array(x_nums)[mask], y_vals[mask]
        )
        trend = intercept + slope * np.array(x_nums)
        fig.add_trace(go.Scatter(
            x=df['season'],
            y=trend,
            mode='lines',
            name='Trend',
            line=dict(color='gray', width=1.5, dash='dot'),
            hoverinfo='skip'
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Season",
        yaxis_title="Dot Ball Percentage",
        template='plotly_white',
        height=450,
        hovermode='x unified'
    )
    
    return fig
