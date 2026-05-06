# pages/05_team_evolution.py

"""
Team Evolution page - Franchise scoring transformation analysis.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from utils.styles import insight_box, section_header
from charts.comparison_charts import create_team_comparison_chart


def render_team_evolution(data_loader, filters):
    """Render the team evolution page."""
    
    st.title("Team Evolution: Franchise Batting Transformation")
    
    st.markdown("""
    Track how each IPL franchise's batting approach has evolved across eras. This analysis 
    reveals which teams have been at the forefront of the scoring revolution and how 
    team identities have transformed over time.
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    team_season_summary = data_loader.get('team_season_summary')
    team_phase_summary = data_loader.get('team_phase_summary')
    
    if team_season_summary is None:
        st.warning("Team season summary data not available.")
        return
    
    # ── Team Selection ─────────────────────────────────────────────────────────
    available_teams = sorted(team_season_summary['batting_team'].unique())
    
    selected_teams = st.multiselect(
        "Select Teams to Analyze",
        options=available_teams,
        default=available_teams[:5] if len(available_teams) > 5 else available_teams,
        help="Choose specific teams or view all"
    )
    
    if not selected_teams:
        selected_teams = available_teams
    
    filtered_team_data = team_season_summary[
        team_season_summary['batting_team'].isin(selected_teams)
    ].copy()
    filtered_team_data['season'] = filtered_team_data['season'].astype(int)
    filtered_team_data = filtered_team_data.sort_values(['season', 'batting_team'])
    
    # ── Team Scoring Evolution ─────────────────────────────────────────────────
    section_header("Scoring Evolution by Team")
    
    fig = go.Figure()
    
    team_colors = px.colors.qualitative.Set3[:len(selected_teams)]
    
    for i, team in enumerate(selected_teams):
        team_data = filtered_team_data[filtered_team_data['batting_team'] == team].sort_values('season')
        
        fig.add_trace(go.Scatter(
            x=team_data['season'],
            y=team_data['avg_score_per_inn'],
            mode='lines+markers',
            name=team,
            line=dict(width=2.5, color=team_colors[i % len(team_colors)]),
            marker=dict(size=8),
            hovertemplate=f"<b>{team}</b><br>Season: %{{x}}<br>Avg Score: %{{y:.1f}}<extra></extra>"
        ))
    
    fig.update_layout(
        title="Average Score Evolution by Team",
        xaxis_title="Season",
        yaxis_title="Average Score",
        template='plotly_white',
        height=550,
        hovermode='closest',
        legend=dict(orientation='h', y=1.02)
    )
    fig.update_xaxes(type='linear', dtick=1)
    st.plotly_chart(fig, use_container_width=True)
    
    insight_box(
        "Teams have shown varying rates of scoring evolution. Traditional powerhouses like "
        "Mumbai Indians and Chennai Super Kings have maintained relatively consistent scoring "
        "profiles, while teams like Royal Challengers Bangalore have shown dramatic late-era acceleration.",
        "info"
    )
    
    # ── Team Comparison Metrics ────────────────────────────────────────────────
    section_header("Team Comparison Dashboard")
    
    # Get latest era data for comparison
    latest_eras = filtered_team_data[filtered_team_data['season'].astype(int) >= 2023]
    
    if len(latest_eras) > 0:
        team_latest = latest_eras.groupby('batting_team').agg({
            'avg_score_per_inn': 'mean',
            'run_rate': 'mean',
            'six_pct': 'mean',
            'boundary_dep': 'mean',
            'dot_pct': 'mean',
        }).reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = create_team_comparison_chart(
                team_latest,
                metric_col='avg_score_per_inn',
                title="Average Score (Hyper Aggression Era)"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = create_team_comparison_chart(
                team_latest,
                metric_col='boundary_dep',
                title="Boundary Dependency (Hyper Aggression Era)"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ── Team Era Comparison ────────────────────────────────────────────────────
    section_header("Team Era Comparison")
    
    # Compare team performance across eras
    if 'era' in team_season_summary.columns:
        st.subheader("Average Score by Team and Era")
        
        team_era_pivot = filtered_team_data.pivot_table(
            values='avg_score_per_inn',
            index='batting_team',
            columns='era',
            aggfunc='mean'
        )
        
        # Calculate era-to-era change
        if 'Classical IPL' in team_era_pivot.columns and 'Hyper Aggression' in team_era_pivot.columns:
            team_era_pivot['Change'] = team_era_pivot['Hyper Aggression'] - team_era_pivot['Classical IPL']
        
        fig = go.Figure(data=go.Heatmap(
            z=team_era_pivot.values,
            x=team_era_pivot.columns,
            y=team_era_pivot.index,
            colorscale='RdYlGn',
            text=team_era_pivot.values.round(1),
            texttemplate='%{text}',
            textfont={"size": 10},
            hovertemplate="Team: %{y}<br>Era: %{x}<br>Score: %{z:.1f}<extra></extra>",
            colorbar=dict(title="Avg Score")
        ))
        
        fig.update_layout(
            title="Team Scoring Heatmap Across Eras",
            template='plotly_white',
            height=500,
            xaxis_title="Era",
            yaxis_title="Team"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # ── Team Aggression Profile ────────────────────────────────────────────────
    section_header("Team Aggression Profiles")
    
    metric_options = ['run_rate', 'six_pct', 'boundary_dep', 'dot_pct', 'rotation_pct']
    available_metrics = [m for m in metric_options if m in team_season_summary.columns]
    
    if available_metrics:
        selected_metric = st.selectbox(
            "Select Metric",
            options=available_metrics,
            format_func=lambda x: x.replace('_', ' ').title()
        )
        
        # Show team evolution for selected metric
        fig = go.Figure()
        
        for i, team in enumerate(selected_teams[:8]):  # Limit to 8 for readability
            team_data = filtered_team_data[filtered_team_data['batting_team'] == team].sort_values('season')
            
            fig.add_trace(go.Scatter(
                x=team_data['season'],
                y=team_data[selected_metric],
                mode='lines+markers',
                name=team,
                line=dict(width=2.5),
                hovertemplate=f"<b>{team}</b><br>%{{x}}<br>{selected_metric}: %{{y:.2f}}<extra></extra>"
            ))
        
        fig.update_layout(
            title=f"Team {selected_metric.replace('_', ' ').title()} Evolution",
            xaxis_title="Season",
            yaxis_title=selected_metric.replace('_', ' ').title(),
            template='plotly_white',
            height=500,
            hovermode='closest',
            legend=dict(orientation='h', y=1.02)
        )
        fig.update_xaxes(type='linear', dtick=1)
        st.plotly_chart(fig, use_container_width=True)
    
    # ── Detailed Team Table ────────────────────────────────────────────────────
    with st.expander("View Detailed Team Data"):
        st.dataframe(
            filtered_team_data[['batting_team', 'season', 'avg_score_per_inn', 
                               'run_rate', 'six_pct', 'dot_pct', 'boundary_dep']].round(2),
            use_container_width=True,
            hide_index=True
        )
