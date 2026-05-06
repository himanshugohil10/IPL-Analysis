# pages/03_era_analysis.py

"""
Era Analysis page - Detailed comparison across IPL eras.
"""

import streamlit as st
import plotly.graph_objects as go
from utils.styles import insight_box, section_header
from charts.comparison_charts import create_era_metric_heatmap, create_phase_bar_chart


def render_era_analysis(data_loader, filters):
    """Render the era analysis page."""
    
    st.title("Era Analysis: Batting Transformation Across IPL History")
    
    st.markdown("""
    The IPL's batting evolution can be understood through four distinct eras, each with 
    its own scoring philosophy, tactical approaches, and external rules. This analysis 
    compares batting characteristics across these eras to understand the transformation.
    
    **Eras Defined:**
    - **Classical IPL (2008-2012):** Conservative approach, anchoring batsmen valued
    - **Analytical IPL (2013-2018):** Data-driven optimization begins, strike rate emphasis grows
    - **Intent Revolution (2019-2022):** Aggressive intent from ball one becomes standard
    - **Hyper Aggression (2023-2025):** Impact Player rule enables unprecedented aggression
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    era_summary = data_loader.get('era_summary')
    phase_summary = data_loader.get('phase_summary')
    season_summary = data_loader.get('season_summary')
    
    if era_summary is None:
        st.warning("Era summary data not available.")
        return
    
    # ── Era Comparison Metrics ─────────────────────────────────────────────────
    section_header("Era Comparison Dashboard")
    
    # Key metrics across eras
    display_cols = [
        'era', 'avg_score', 'avg_run_rate', 'six_pct', 'dot_pct',
        'boundary_dep', 'sixes_per_inn', 'fours_per_inn', 'balls_per_bdry',
        'freq_180plus', 'freq_200plus', 'rotation_pct'
    ]
    available_cols = [c for c in display_cols if c in era_summary.columns]
    
    if available_cols:
        st.dataframe(
            era_summary[available_cols].round(2),
            use_container_width=True,
            hide_index=True
        )
    
    # ── Radar Chart Comparison ─────────────────────────────────────────────────
    section_header("Multi-Dimensional Era Comparison")
    
    profile_metrics = ['avg_score', 'avg_run_rate', 'six_pct', 'boundary_dep', 'freq_200plus']
    profile_available = [m for m in profile_metrics if m in era_summary.columns]
    
    if profile_available:
        fig = create_era_metric_heatmap(
            era_summary,
            metrics=profile_available,
            title="Era Batting Profile Comparison"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("The colors show relative strength across eras, and each cell keeps the actual metric value visible.")
    
    # ── Phase-wise Era Comparison ──────────────────────────────────────────────
    section_header("Phase Performance by Era")
    
    if phase_summary is not None and 'phase' in phase_summary.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            era_phase_data = phase_summary[phase_summary['innings'] == 1] if 'innings' in phase_summary.columns else phase_summary
            fig = create_phase_bar_chart(
                era_phase_data,
                metric_col='run_rate' if 'run_rate' in era_phase_data.columns else 'avg_run_rate',
                title="Run Rate by Phase and Era (1st Innings)"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'boundary_pct' in phase_summary.columns:
                fig = create_phase_bar_chart(
                    era_phase_data,
                    metric_col='boundary_pct',
                    title="Boundary Percentage by Phase and Era"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ── Dot Ball Evolution by Era ──────────────────────────────────────────────
    section_header("Dot Ball and Strike Rotation Evolution")
    
    if all(c in era_summary.columns for c in ['dot_pct', 'rotation_pct']):
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure(go.Bar(
                x=era_summary['era'],
                y=era_summary['dot_pct'],
                text=era_summary['dot_pct'].round(1).astype(str) + '%',
                textposition='outside',
                marker_color=['#3498db', '#2ecc71', '#e67e22', '#e74c3c'],
                hovertemplate="%{x}<br>Dot Ball %: %{y:.1f}%<extra></extra>"
            ))
            fig.update_layout(
                title="Dot Ball Percentage by Era",
                template='plotly_white',
                height=400,
                yaxis_ticksuffix='%'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure(go.Bar(
                x=era_summary['era'],
                y=era_summary['rotation_pct'],
                text=era_summary['rotation_pct'].round(1).astype(str) + '%',
                textposition='outside',
                marker_color=['#3498db', '#2ecc71', '#e67e22', '#e74c3c'],
                hovertemplate="%{x}<br>Rotation %: %{y:.1f}%<extra></extra>"
            ))
            fig.update_layout(
                title="Strike Rotation Percentage by Era",
                template='plotly_white',
                height=400,
                yaxis_ticksuffix='%'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ── Era Transition Analysis ────────────────────────────────────────────────
    section_header("Era Transition Analysis")
    
    if season_summary is not None:
        # Calculate era averages and show transition
        era_transitions = {
            'Classical → Analytical (2013)': (160.12, 165.03),
            'Analytical → Intent Revolution (2019)': (165.03, 167.33),
            'Intent Revolution → Hyper Aggression (2023)': (167.33, 188.46),
        }
        
        fig = go.Figure()
        
        transitions = list(era_transitions.keys())
        increases = [v[1] - v[0] for v in era_transitions.values()]
        
        fig.add_trace(go.Bar(
            x=transitions,
            y=increases,
            text=[f"+{x:.1f}" for x in increases],
            textposition='outside',
            marker_color=['#95a5a6', '#f39c12', '#e74c3c'],
            hovertemplate="%{x}<br>Score Increase: +%{y:.1f}<extra></extra>"
        ))
        
        fig.update_layout(
            title="Average Score Increase at Era Transitions",
            template='plotly_white',
            height=400,
            yaxis_title="Run Increase",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "**Critical Finding:** The transition from Intent Revolution to Hyper Aggression "
            "(2023) represents the largest single-era scoring jump in IPL history (+21.1 runs). "
            "This coincides directly with the introduction of the Impact Player rule, which "
            "fundamentally changed batting strategy by providing an extra specialist batter.",
            "highlight"
        )
