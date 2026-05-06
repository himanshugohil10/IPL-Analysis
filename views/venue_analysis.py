# pages/06_venue_analysis.py

"""
Venue Analysis page - Batting-friendly venue identification and inflation tracking.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.styles import insight_box, section_header
from charts.comparison_charts import create_venue_comparison_chart


def _shorten_venue_name(name: str, limit: int = 30) -> str:
    """Shorten long venue names for chart labels."""
    if not isinstance(name, str):
        return str(name)
    if len(name) <= limit:
        return name
    return name[: limit - 3].rstrip() + "..."


def render_venue_analysis(data_loader, filters):
    """Render the venue analysis page."""
    
    st.title("Venue Analysis: Scoring Environments")
    
    st.markdown("""
    Analyze how different venues influence scoring patterns and identify which 
    grounds have become the most batting-friendly over time. Venue characteristics 
    play a crucial role in shaping match dynamics and team strategies.
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    venue_summary = data_loader.get('venue_summary')
    venue_season_summary = data_loader.get('venue_season_summary')
    venue_inflation = data_loader.get('venue_inflation')
    
    if venue_summary is None:
        st.warning("Venue summary data not available.")
        return

    venue_summary = venue_summary.copy()
    venue_summary['venue_short'] = venue_summary['venue'].apply(_shorten_venue_name)
    
    # ── Batting-Friendly Venues ────────────────────────────────────────────────
    section_header("Batting-Friendly Venue Rankings")
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        fig = create_venue_comparison_chart(
            venue_summary,
            metric_col='avg_score',
            top_n=15,
            title="Highest Scoring Venues"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Venue stats table
        st.subheader("Top 10 Venues by Average Score")
        top_venues = venue_summary.nlargest(10, 'avg_score')[
            ['venue_short', 'avg_score', 'avg_run_rate', 'avg_sixes_per_inn', 'n_innings']
        ].round(2)
        top_venues = top_venues.rename(columns={'venue_short': 'venue'})
        st.dataframe(top_venues, use_container_width=True, hide_index=True)
    
    # ── Venue Inflation Analysis ───────────────────────────────────────────────
    section_header("Venue Scoring Inflation")
    
    if venue_inflation is not None:
        st.subheader("Pre-2023 vs Post-2023 Scoring Comparison")
        
        fig = go.Figure()
        
        # Sort by inflation index
        inflation_sorted = venue_inflation.sort_values('inflation_index', ascending=False).copy()
        inflation_sorted['venue_short'] = inflation_sorted['venue'].apply(_shorten_venue_name)
        
        fig.add_trace(go.Bar(
            y=inflation_sorted['venue_short'].head(10),
            x=inflation_sorted['inflation_runs'].head(10),
            orientation='h',
            customdata=inflation_sorted['venue'].head(10),
            marker=dict(
                color=inflation_sorted['inflation_runs'].head(10),
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Run Increase")
            ),
            hovertemplate="<b>%{customdata}</b><br>Score Increase: +%{x:.1f} runs<extra></extra>"
        ))
        
        fig.update_layout(
            title="Venue Scoring Inflation (Post-2023 vs Pre-2023)",
            xaxis_title="Average Score Increase (runs)",
            template='plotly_white',
            height=450,
            margin=dict(l=20, r=20, t=60, b=40)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "Stadiums like the Narendra Modi Stadium in Ahmedabad and Wankhede Stadium "
            "in Mumbai have shown the highest scoring inflation. Larger boundaries at some "
            "venues are being neutralized by modern power-hitting techniques, reducing the "
            "traditional advantage bowlers had at bigger grounds.",
            "info"
        )
    
    # ── Venue Characteristics ──────────────────────────────────────────────────
    section_header("Venue Characteristic Analysis")
    
    if venue_summary is not None:
        # Scatter plot: Run Rate vs Sixes
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=venue_summary['avg_run_rate'],
            y=venue_summary['avg_sixes_per_inn'],
            mode='markers',
            customdata=venue_summary[['venue', 'n_innings', 'avg_score']],
            marker=dict(
                size=venue_summary['n_innings'] / venue_summary['n_innings'].max() * 30 + 10,
                color=venue_summary['avg_score'],
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Avg Score"),
                line=dict(width=1, color='white')
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Run Rate: %{x:.2f}<br>"
                "Sixes/Inn: %{y:.1f}<br>"
                "Avg Score: %{customdata[2]:.1f}<br>"
                "Sample Innings: %{customdata[1]}<extra></extra>"
            )
        ))

        top_annotated = venue_summary.nlargest(6, 'avg_score')
        fig.add_trace(go.Scatter(
            x=top_annotated['avg_run_rate'],
            y=top_annotated['avg_sixes_per_inn'],
            mode='text',
            text=top_annotated['venue_short'],
            textposition='top center',
            textfont=dict(size=10, color='#2c3e50'),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.update_layout(
            title="Venue Scoring Profile: Run Rate vs Six-Hitting",
            xaxis_title="Average Run Rate",
            yaxis_title="Average Sixes Per Innings",
            template='plotly_white',
            height=550,
            margin=dict(l=30, r=30, t=60, b=40)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # ── Venue Phase Analysis ───────────────────────────────────────────────────
    section_header("Venue-Specific Phase Performance")
    
    if venue_season_summary is not None:
        selected_venue = st.selectbox(
            "Select Venue for Detailed Analysis",
            options=sorted(venue_season_summary['venue'].unique()),
            index=0
        )
        
        venue_data = venue_season_summary[venue_season_summary['venue'] == selected_venue].copy()
        venue_data['season'] = venue_data['season'].astype(int)
        venue_data = venue_data.sort_values('season')
        
        if len(venue_data) > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=venue_data['season'],
                    y=venue_data['avg_score'],
                    mode='lines+markers',
                    line=dict(color='#e74c3c', width=3),
                    name='Avg Score'
                ))
                
                fig.update_layout(
                    title=f"Score Evolution at {selected_venue[:40]}",
                    xaxis_title="Season",
                    yaxis_title="Average Score",
                    template='plotly_white',
                    height=400
                )
                fig.update_xaxes(type='linear', dtick=1)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=venue_data['season'],
                    y=venue_data['avg_run_rate'],
                    mode='lines+markers',
                    line=dict(color='#3498db', width=3),
                    name='Run Rate'
                ))
                
                fig.update_layout(
                    title=f"Run Rate Evolution at {selected_venue[:40]}",
                    xaxis_title="Season",
                    yaxis_title="Average Run Rate",
                    template='plotly_white',
                    height=400
                )
                fig.update_xaxes(type='linear', dtick=1)
                st.plotly_chart(fig, use_container_width=True)
