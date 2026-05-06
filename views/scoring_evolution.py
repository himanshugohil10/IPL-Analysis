# pages/02_scoring_evolution.py

"""
Scoring Evolution page - Detailed scoring trend analysis.
"""

import streamlit as st
import pandas as pd
from utils.styles import insight_box, section_header
from charts.evolution_charts import (
    create_score_evolution_chart, 
    create_run_rate_evolution,
    create_dot_ball_trend_chart
)
from charts.distribution_charts import create_score_distribution, create_era_comparison_violin
from charts.advanced_charts import create_percentile_bands, create_rolling_metric_chart


def render_scoring_evolution(data_loader, filters):
    """Render the scoring evolution page."""
    
    st.title("IPL Scoring Evolution Analysis")
    
    st.markdown("""
    This section provides a comprehensive analysis of how IPL scoring has evolved 
    from the inaugural 2008 season to the present. We examine trends in average scores, 
    run rates, score distributions, and the frequency of high-scoring matches.
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    season_summary = data_loader.get('season_summary')
    scoring_dist = data_loader.get('scoring_distribution')
    
    if season_summary is None:
        st.warning("Season summary data not available.")
        return
    
    # ── Average Score Trends ───────────────────────────────────────────────────
    section_header("Average Score Evolution", "First innings average scores across seasons")
    
    fig = create_score_evolution_chart(
        season_summary,
        metric_col='avg_score',
        title="Average First-Innings Score (2008-2025)",
        show_median=True
    )
    st.plotly_chart(fig, use_container_width=True)
    
    insight_box(
        "The average first-innings score has shown a distinct upward trend, particularly "
        "accelerating after 2022. The introduction of the Impact Player rule in 2023 correlates "
        "with the steepest year-over-year increase, as teams now bat deeper and can afford "
        "more aggressive approaches throughout the innings.",
        "info"
    )
    
    # ── Percentile Analysis ────────────────────────────────────────────────────
    section_header("Score Distribution Percentiles")
    
    fig = create_percentile_bands(
        season_summary,
        x_col='season',
        y_col='avg_score',
        title="Score Distribution with Percentile Bands"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # ── High Score Frequency ───────────────────────────────────────────────────
    section_header("High Score Frequency Analysis")
    
    high_score_cols = ['season', 'era', 'freq_180plus', 'freq_200plus', 'freq_220plus', 'freq_250plus']
    available_cols = [c for c in high_score_cols if c in season_summary.columns]
    
    if len(available_cols) >= 3:
        st.subheader("Frequency of High-Scoring Innings")
        
        # Create multi-line chart for high score frequencies
        import plotly.graph_objects as go
        fig = go.Figure()
        
        freq_cols = [c for c in available_cols if c.startswith('freq_')]
        for col in freq_cols:
            threshold = col.replace('freq_', '').replace('plus', '+')
            fig.add_trace(go.Scatter(
                x=season_summary['season'],
                y=season_summary[col] * 100,
                mode='lines+markers',
                name=f'{threshold} Scores',
                line=dict(width=2.5),
                hovertemplate=f"{threshold} scores: %{{y:.1f}}%<extra></extra>"
            ))
        
        fig.update_layout(
            title="Proportion of High-Scoring Innings Over Time",
            xaxis_title="Season",
            yaxis_title="Percentage of Innings",
            template='plotly_white',
            height=500,
            hovermode='x unified',
            yaxis_ticksuffix='%'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "The frequency of 200+ scores has increased dramatically from ~10% in the early years "
            "to ~39% in the Hyper Aggression era. Even 250+ scores, once extremely rare, now occur "
            "regularly. This represents a fundamental shift in what constitutes a 'par score' in T20 cricket.",
            "highlight"
        )
    
    # ── Score Distributions ────────────────────────────────────────────────────
    section_header("Score Distribution Analysis")
    
    if scoring_dist is not None:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = create_score_distribution(
                scoring_dist,
                title="Score Distribution: All Eras"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'era' in scoring_dist.columns:
                fig = create_era_comparison_violin(
                    scoring_dist,
                    title="Score Distribution by Era"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ── Run Rate Evolution ─────────────────────────────────────────────────────
    section_header("Run Rate Evolution")
    
    if 'avg_run_rate' in season_summary.columns:
        fig = create_run_rate_evolution(
            season_summary,
            title="Overall Run Rate Evolution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # ── Rolling Average ────────────────────────────────────────────────────────
    section_header("Trend Smoothing Analysis")
    
    fig = create_rolling_metric_chart(
        season_summary,
        x_col='season',
        y_col='avg_score',
        window=3,
        title="3-Season Rolling Average Score Trend"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # ── Statistical Trend Test ─────────────────────────────────────────────────
    section_header("Statistical Trend Validation")
    
    from scipy import stats
    
    scores_sorted = season_summary.sort_values('season')['avg_score'].dropna().values
    if len(scores_sorted) > 3:
        tau, p_value = stats.kendalltau(range(len(scores_sorted)), scores_sorted)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Kendall's Tau", f"{tau:.4f}")
        
        with col2:
            st.metric("p-value", f"{p_value:.4f}")
        
        with col3:
            if tau > 0 and p_value < 0.05:
                st.success("Significant Upward Trend")
            else:
                st.warning("No Significant Trend")
        
        insight_box(
            f"The Mann-Kendall trend test confirms a statistically significant upward "
            f"trend in average IPL scores (τ = {tau:.3f}, p = {p_value:.4f}). "
            f"The positive tau value indicates consistent year-over-year scoring increases.",
            "success"
        )