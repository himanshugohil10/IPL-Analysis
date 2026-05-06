# pages/10_impact_player_era.py

"""
Impact Player Era page - Pre/Post rule change analysis.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.styles import insight_box, section_header
from charts.comparison_charts import create_phase_bar_chart


def render_impact_player_era(data_loader, filters):
    """Render the impact player era analysis page."""
    
    st.title("Impact Player Era Analysis")
    
    st.markdown("""
    The introduction of the Impact Player rule in IPL 2023 represents the most significant 
    rule change in the tournament's history. This page directly compares batting dynamics 
    before and after this rule change, quantifying its effect on scoring inflation.
    
    **The Rule:** Teams can substitute one player during the match, effectively giving them 
    12 players to choose from. This has fundamentally changed team composition strategy, 
    allowing teams to field an extra specialist batter or bowler based on match situation.
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    impact_summary = data_loader.get('impact_player_era_summary')
    impact_phase = data_loader.get('impact_phase_comparison')
    season_summary = data_loader.get('season_summary')
    
    if impact_summary is None:
        st.warning("Impact Player era comparison data not available.")
        return
    
    # ── Pre vs Post Comparison ─────────────────────────────────────────────────
    section_header("Pre-Impact vs Impact Player Era: Head-to-Head")
    
    # Display comparison metrics
    display_cols = [
        'impact_era_label', 'avg_score', 'run_rate', 'strike_rate',
        'dot_pct', 'six_pct', 'sixes_per_inn', 'freq_180plus', 'freq_200plus'
    ]
    available_cols = [c for c in display_cols if c in impact_summary.columns]
    
    if available_cols:
        st.dataframe(
            impact_summary[available_cols].round(2),
            use_container_width=True,
            hide_index=True
        )
    
    # ── Key Metric Changes ─────────────────────────────────────────────────────
    st.subheader("Key Metric Changes")
    
    pre_data = impact_summary[impact_summary['impact_era_label'] == 'Pre-Impact Era']
    post_data = impact_summary[impact_summary['impact_era_label'] == 'Impact Player Era']
    
    if len(pre_data) > 0 and len(post_data) > 0:
        metrics_to_compare = {
            'avg_score': ('Average Score', 'runs'),
            'run_rate': ('Run Rate', 'runs/over'),
            'dot_pct': ('Dot Ball %', '%'),
            'six_pct': ('Six %', '%'),
            'sixes_per_inn': ('Sixes per Innings', 'sixes'),
            'freq_200plus': ('200+ Score Frequency', 'proportion'),
        }
        
        cols = st.columns(min(4, len(metrics_to_compare)))
        
        for i, (metric, (label, unit)) in enumerate(metrics_to_compare.items()):
            if metric in impact_summary.columns:
                with cols[i % len(cols)]:
                    pre_val = pre_data[metric].values[0]
                    post_val = post_data[metric].values[0]
                    delta = post_val - pre_val
                    
                    st.metric(
                        label,
                        f"{post_val:.1f}",
                        delta=f"{delta:+.1f} {unit}",
                        delta_color="normal" if metric != 'dot_pct' else "inverse"
                    )
    
    # ── Phase Breakdown ────────────────────────────────────────────────────────
    section_header("Phase-Level Impact Analysis")
    
    if impact_phase is not None:
        st.subheader("Where Does the Impact Player Effect Matter Most?")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = create_phase_bar_chart(
                impact_phase,
                metric_col='run_rate',
                color_col='impact_era_label',
                title="Run Rate by Phase: Pre vs Post Impact Player"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'six_pct' in impact_phase.columns:
                fig = create_phase_bar_chart(
                    impact_phase,
                    metric_col='six_pct',
                    color_col='impact_era_label',
                    title="Six Percentage by Phase: Pre vs Post"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Phase contribution change
        st.subheader("Phase Contribution Change")
        
        phase_pivot = impact_phase.pivot_table(
            values='total_runs',
            index='impact_era_label',
            columns='phase',
            aggfunc='sum'
        )
        
        if len(phase_pivot) == 2:
            phase_pct = phase_pivot.div(phase_pivot.sum(axis=1), axis=0) * 100
            
            fig = go.Figure()
            
            phases = phase_pct.columns
            for phase in phases:
                fig.add_trace(go.Bar(
                    x=phase_pct.index,
                    y=phase_pct[phase],
                    name=phase,
                    text=phase_pct[phase].round(1).astype(str) + '%',
                    textposition='inside',
                    hovertemplate=f"{phase}: %{{y:.1f}}%<extra></extra>"
                ))
            
            fig.update_layout(
                barmode='stack',
                title="Phase Run Distribution: Pre vs Post Impact Player",
                xaxis_title="Era",
                yaxis_title="Percentage of Total Runs",
                template='plotly_white',
                height=400,
                yaxis_ticksuffix='%'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ── Season-by-Season Impact ────────────────────────────────────────────────
    section_header("Season-by-Season Scoring Since 2023")
    
    if season_summary is not None:
        recent_seasons = season_summary[season_summary['season'].astype(int) >= 2020].copy()
        recent_seasons['season'] = recent_seasons['season'].astype(int)
        recent_seasons = recent_seasons.sort_values('season')
        
        if len(recent_seasons) > 0:
            fig = go.Figure()
            
            # Add vertical line at 2023
            fig.add_vline(x=2023, line_dash="dash", line_color="red",
                         annotation_text="Impact Player Introduced",
                         annotation_position="top left")
            
            fig.add_trace(go.Scatter(
                x=recent_seasons['season'],
                y=recent_seasons['avg_score'],
                mode='lines+markers',
                line=dict(color='#e74c3c', width=4),
                marker=dict(size=12),
                name='Average Score',
                hovertemplate="Season: %{x}<br>Avg Score: %{y:.1f}<extra></extra>"
            ))
            
            fig.update_layout(
                title="Scoring Jump: Before and After Impact Player Rule",
                xaxis_title="Season",
                yaxis_title="Average Score",
                template='plotly_white',
                height=450
            )
            fig.update_xaxes(dtick=1)
            st.plotly_chart(fig, use_container_width=True)
    
    # ── Impact Player Effect Summary ───────────────────────────────────────────
    section_header("Impact Player Effect Summary")
    
    if len(pre_data) > 0 and len(post_data) > 0:
        score_pre = pre_data['avg_score'].values[0]
        score_post = post_data['avg_score'].values[0]
        six_pre = pre_data['six_pct'].values[0] if 'six_pct' in pre_data.columns else 0
        six_post = post_data['six_pct'].values[0] if 'six_pct' in post_data.columns else 0
        
        insight_box(
            f"**The Impact Player Rule Effect:** The introduction of the Impact Player rule "
            f"coincides with a **{score_post - score_pre:.1f} run increase** in average scores "
            f"({((score_post/score_pre - 1) * 100):.1f}% increase). Six-hitting has increased "
            f"by **{(six_post - six_pre):.1f} percentage points**. This rule has fundamentally "
            f"altered team composition strategy, allowing teams to field extra specialist batters "
            f"and encouraging more aggressive batting approaches throughout the innings. The "
            f"psychological safety net of an extra batter has reduced the perceived cost of "
            f"wicket loss, leading to sustained aggression across all phases.",
            "highlight"
        )
        
        insight_box(
            "**Key Mechanisms of Impact:**\n\n"
            "1. **Batting Depth Insurance:** Teams can now bat deeper, reducing the fear of collapse\n"
            "2. **Specialist Utilization:** Extra batter allows top-order to play more freely\n"
            "3. **Matchup Optimization:** Teams can substitute based on match situation (spin vs pace)\n"
            "4. **Psychological Effect:** Risk-taking is encouraged when there's a safety net\n"
            "5. **Death Overs Impact:** Extra batting depth means more wickets in hand at the death",
            "success"
        )
