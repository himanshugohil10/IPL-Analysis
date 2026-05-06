# pages/09_chase_analysis.py

"""
Chase Analysis page - Run chase dynamics and toss impact.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.styles import insight_box, section_header


def render_chase_analysis(data_loader, filters):
    """Render the chase analysis page."""
    
    st.title("Chase Analysis: The Evolution of Run Chases")
    
    st.markdown("""
    Examining how chasing dynamics have evolved alongside scoring inflation. 
    As targets continue to rise, has chasing become easier or harder? How has 
    the toss decision and batting-first advantage changed over time?
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    chase_summary = data_loader.get('chase_summary')
    
    if chase_summary is None:
        st.warning("Chase summary data not available.")
        return
    
    # ── Chase Success Evolution ────────────────────────────────────────────────
    section_header("Chase Success Rate Evolution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=chase_summary['season'],
            y=chase_summary['chase_success_pct'],
            mode='lines+markers',
            line=dict(color='#2ecc71', width=3),
            marker=dict(size=10),
            name='Chase Success Rate',
            hovertemplate="Season: %{x}<br>Success Rate: %{y:.1f}%<extra></extra>"
        ))
        
        # Add 50% reference line
        fig.add_hline(y=50, line_dash="dash", line_color="gray", 
                     annotation_text="50% Baseline")
        
        fig.update_layout(
            title="Chase Success Rate Over Time",
            xaxis_title="Season",
            yaxis_title="Success Rate (%)",
            template='plotly_white',
            height=400,
            yaxis_ticksuffix='%'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=chase_summary['season'],
            y=chase_summary['avg_target'],
            mode='lines+markers',
            line=dict(color='#e74c3c', width=3),
            marker=dict(size=10),
            name='Average Target',
            hovertemplate="Season: %{x}<br>Avg Target: %{y:.1f}<extra></extra>"
        ))
        
        fig.update_layout(
            title="Average Target Score Evolution",
            xaxis_title="Season",
            yaxis_title="Average Target",
            template='plotly_white',
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    insight_box(
        "Despite rising targets, chase success rates have remained relatively stable around "
        "50-55%. This suggests that while scores have inflated, teams chasing have adapted "
        "their approach. The Impact Player rule has particularly aided chasing teams by "
        "providing additional batting depth for run chases.",
        "info"
    )
    
    # ── High Target Chases ─────────────────────────────────────────────────────
    section_header("High Target Chase Analysis")
    
    if 'n_high_chases' in chase_summary.columns and 'high_chase_success_pct' in chase_summary.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=chase_summary['season'],
                y=chase_summary['n_high_chases'],
                name='200+ Targets',
                marker_color='#e67e22',
                hovertemplate="%{x}<br>200+ Targets: %{y}<extra></extra>"
            ))
            
            fig.update_layout(
                title="Frequency of 200+ Target Chases",
                xaxis_title="Season",
                yaxis_title="Number of Matches",
                template='plotly_white',
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=chase_summary['season'],
                y=chase_summary['high_chase_success_pct'],
                mode='lines+markers',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=10, color=chase_summary['n_high_chases'], 
                          colorscale='OrRd', showscale=True,
                          colorbar=dict(title="N Chases")),
                name='200+ Chase Success',
                hovertemplate="%{x}<br>Success: %{y:.1f}%<extra></extra>"
            ))
            
            fig.update_layout(
                title="Success Rate in 200+ Target Chases",
                xaxis_title="Season",
                yaxis_title="Success Rate (%)",
                template='plotly_white',
                height=400,
                yaxis_ticksuffix='%'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "The number of 200+ chases has increased dramatically, from rare occurrences to "
            "regular events. Success rates in these high chases have improved in recent seasons, "
            "suggesting that teams have developed better strategies for chasing large totals. "
            "The psychological barrier of 200 is being broken down.",
            "highlight"
        )
    
    # ── Toss Analysis ──────────────────────────────────────────────────────────
    section_header("Toss Decision Analysis")
    
    if all(c in chase_summary.columns for c in ['bat_first_pct', 'field_first_pct']):
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=chase_summary['season'],
                y=chase_summary['bat_first_pct'],
                name='Bat First',
                marker_color='#3498db',
                hovertemplate="%{x}<br>Bat First: %{y:.1f}%<extra></extra>"
            ))
            
            fig.add_trace(go.Bar(
                x=chase_summary['season'],
                y=chase_summary['field_first_pct'],
                name='Field First',
                marker_color='#e74c3c',
                hovertemplate="%{x}<br>Field First: %{y:.1f}%<extra></extra>"
            ))
            
            fig.update_layout(
                title="Toss Decision Trends",
                xaxis_title="Season",
                yaxis_title="Percentage",
                template='plotly_white',
                height=400,
                barmode='stack',
                yaxis_ticksuffix='%'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'toss_win_pct' in chase_summary.columns:
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=chase_summary['season'],
                    y=chase_summary['toss_win_pct'],
                    mode='lines+markers',
                    line=dict(color='#8e44ad', width=3),
                    marker=dict(size=10),
                    name='Toss Winner Win %',
                    hovertemplate="%{x}<br>Win Rate: %{y:.1f}%<extra></extra>"
                ))
                
                fig.add_hline(y=50, line_dash="dash", line_color="gray")
                
                fig.update_layout(
                    title="Toss Winner Match Win Rate",
                    xaxis_title="Season",
                    yaxis_title="Win Rate (%)",
                    template='plotly_white',
                    height=400,
                    yaxis_ticksuffix='%'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "The modern trend heavily favors chasing, with most toss-winning captains "
            "electing to field first. This reflects the confidence teams have in their "
            "chasing abilities and the advantage of knowing the target. The toss itself "
            "has become less decisive as teams have adapted to both scenarios.",
            "info"
        )
    
    # ── Batting First vs Chasing Comparison ────────────────────────────────────
    section_header("Batting First vs Chasing Score Comparison")
    
    if 'avg_chased_runs' in chase_summary.columns and 'avg_target' in chase_summary.columns:
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=chase_summary['season'],
            y=chase_summary['avg_target'],
            mode='lines+markers',
            name='Average 1st Innings Score',
            line=dict(color='#e74c3c', width=3),
            hovertemplate="Batting First: %{y:.1f}<extra></extra>"
        ))
        
        if 'avg_chased_runs' in chase_summary.columns:
            fig.add_trace(go.Scatter(
                x=chase_summary['season'],
                y=chase_summary['avg_chased_runs'],
                mode='lines+markers',
                name='Average Chase Score',
                line=dict(color='#3498db', width=3),
                hovertemplate="Chasing: %{y:.1f}<extra></extra>"
            ))
        
        fig.update_layout(
            title="Batting First Score vs Chase Score Comparison",
            xaxis_title="Season",
            yaxis_title="Average Score",
            template='plotly_white',
            height=450,
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)