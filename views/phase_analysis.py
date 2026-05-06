# pages/04_phase_analysis.py

"""
Phase Analysis page - Powerplay, Middle Overs, and Death Overs deep dive.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils.styles import insight_box, section_header
from charts.evolution_charts import create_run_rate_evolution
from charts.comparison_charts import create_phase_bar_chart
from charts.distribution_charts import create_phase_heatmap


def render_phase_analysis(data_loader, filters):
    """Render the phase analysis page."""
    
    st.title("Phase Analysis: Where Scoring Acceleration Happens")
    
    st.markdown("""
    Breaking down innings into three distinct phases reveals where the scoring inflation 
    is most pronounced. Understanding phase-level evolution is crucial for identifying 
    the tactical shifts driving overall scoring increases.
    
    **Phases:**
    - **Powerplay (Overs 1-6):** Fielding restrictions, maximum boundary opportunities
    - **Middle Overs (Overs 7-15):** Consolidation period, spin domination, tactical battles
    - **Death Overs (Overs 16-20):** Finishing phase, maximum risk-taking, six-hitting focus
    """)
    
    # ── Load Data ──────────────────────────────────────────────────────────────
    phase_summary = data_loader.get('phase_summary')
    powerplay_summary = data_loader.get('powerplay_summary')
    middle_overs_summary = data_loader.get('middle_overs_summary')
    death_overs_summary = data_loader.get('death_overs_summary')
    era_summary = data_loader.get('era_summary')
    
    # ── Phase Overview ─────────────────────────────────────────────────────────
    section_header("Phase Performance Overview")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "All Phases", "Powerplay", "Middle Overs", "Death Overs"
    ])
    
    with tab1:
        if phase_summary is not None:
            # Phase run rate evolution
            phase_1st = phase_summary[phase_summary['innings'] == 1] if 'innings' in phase_summary.columns else phase_summary
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = create_run_rate_evolution(
                    phase_1st,
                    title="Run Rate Evolution by Phase (1st Innings)"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = create_phase_heatmap(
                    phase_1st,
                    z_col='run_rate' if 'run_rate' in phase_1st.columns else 'avg_run_rate',
                    title="Phase Run Rate Heatmap"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Phase contributions
            if 'avg_runs_per_inn' in phase_summary.columns:
                st.subheader("Phase Run Contribution Analysis")
                
                phase_contrib = phase_summary.pivot_table(
                    values='avg_runs_per_inn',
                    index='season',
                    columns='phase',
                    aggfunc='mean'
                )
                
                fig = go.Figure()
                
                for phase in phase_contrib.columns:
                    fig.add_trace(go.Bar(
                        name=phase,
                        x=phase_contrib.index,
                        y=phase_contrib[phase],
                        hovertemplate=f"{phase}<br>%{{y:.1f}} runs<extra></extra>"
                    ))
                
                fig.update_layout(
                    barmode='stack',
                    title="Phase Run Distribution Over Time",
                    xaxis_title="Season",
                    yaxis_title="Average Runs",
                    template='plotly_white',
                    height=500,
                    hovermode='x unified'
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ── Powerplay Analysis ─────────────────────────────────────────────────────
    with tab2:
        st.subheader("Powerplay Evolution (Overs 1-6)")
        
        if powerplay_summary is not None:
            col1, col2 = st.columns(2)
            
            with col1:
                # PP run rate trend
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=powerplay_summary['season'],
                    y=powerplay_summary['run_rate'] if 'run_rate' in powerplay_summary.columns else powerplay_summary['avg_pp_runs'],
                    mode='lines+markers',
                    line=dict(color='#2ecc71', width=3),
                    marker=dict(size=10),
                    name='Powerplay Run Rate'
                ))
                fig.update_layout(
                    title="Powerplay Run Rate Evolution",
                    template='plotly_white',
                    height=400,
                    yaxis_title="Run Rate"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # PP dot ball %
                if 'dot_pct' in powerplay_summary.columns:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=powerplay_summary['season'],
                        y=powerplay_summary['dot_pct'],
                        mode='lines+markers',
                        line=dict(color='#e74c3c', width=3),
                        fill='tozeroy',
                        fillcolor='rgba(231,76,60,0.1)',
                        name='Dot Ball %'
                    ))
                    fig.update_layout(
                        title="Powerplay Dot Ball Percentage",
                        template='plotly_white',
                        height=400,
                        yaxis_ticksuffix='%'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            insight_box(
                "Powerplay scoring has accelerated significantly in the Hyper Aggression era. "
                "Teams now average over 9 runs per over in the powerplay (up from ~7.4 in Classical IPL), "
                "while maintaining lower dot ball percentages. The Impact Player rule has encouraged "
                "more aggressive powerplay approaches since teams have batting depth insurance.",
                "info"
            )
    
    # ── Middle Overs Analysis ──────────────────────────────────────────────────
    with tab3:
        st.subheader("Middle Overs Evolution (Overs 7-15)")
        
        if middle_overs_summary is not None:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=middle_overs_summary['season'],
                    y=middle_overs_summary['run_rate'] if 'run_rate' in middle_overs_summary.columns else middle_overs_summary['avg_runs_per_inn'],
                    mode='lines+markers',
                    line=dict(color='#3498db', width=3),
                    name='Middle Overs Run Rate'
                ))
                fig.update_layout(
                    title="Middle Overs Run Rate Evolution",
                    template='plotly_white',
                    height=400,
                    yaxis_title="Run Rate"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                if 'boundary_pct' in middle_overs_summary.columns:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=middle_overs_summary['season'],
                        y=middle_overs_summary['boundary_pct'],
                        mode='lines+markers',
                        line=dict(color='#e67e22', width=3),
                        name='Boundary %'
                    ))
                    fig.update_layout(
                        title="Middle Overs Boundary Percentage",
                        template='plotly_white',
                        height=400,
                        yaxis_ticksuffix='%'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            insight_box(
                "The middle overs have transformed from a consolidation phase to an acceleration "
                "platform. Modern teams no longer 'take the pace off' during overs 7-15; instead, "
                "they maintain aggressive intent throughout. This is one of the most significant "
                "tactical shifts in T20 batting philosophy.",
                "info"
            )
    
    # ── Death Overs Analysis ───────────────────────────────────────────────────
    with tab4:
        st.subheader("Death Overs Evolution (Overs 16-20)")
        
        if death_overs_summary is not None:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = go.Figure()
                y_col = 'run_rate' if 'run_rate' in death_overs_summary.columns else 'avg_runs_per_inn'
                fig.add_trace(go.Scatter(
                    x=death_overs_summary['season'],
                    y=death_overs_summary[y_col],
                    mode='lines+markers',
                    line=dict(color='#e74c3c', width=3),
                    name='Death Overs Run Rate'
                ))
                fig.update_layout(
                    title="Death Overs Run Rate Evolution",
                    template='plotly_white',
                    height=400,
                    yaxis_title="Run Rate"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                if 'six_pct' in death_overs_summary.columns:
                    fig = go.Figure()
                    fig.add_trace(go.Bar(
                        x=death_overs_summary['season'],
                        y=death_overs_summary['six_pct'],
                        name='Six %',
                        marker_color='#c0392b'
                    ))
                    fig.update_layout(
                        title="Death Overs Six Percentage",
                        template='plotly_white',
                        height=400,
                        yaxis_ticksuffix='%'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            # Death overs detailed stats
            if 'strike_rate' in death_overs_summary.columns:
                st.subheader("Death Overs Detailed Metrics")
                
                death_display = death_overs_summary[['season', 'run_rate', 'strike_rate', 
                                                      'six_pct', 'dot_pct', 'wkts_per_over']]
                death_display = death_display.round(2)
                
                st.dataframe(death_display, use_container_width=True, hide_index=True)
            
            insight_box(
                "Death overs scoring has reached unprecedented levels in the Hyper Aggression era. "
                "The average death overs run rate now exceeds 10.8 (up from ~9.4 in Classical IPL), "
                "driven primarily by explosive six-hitting. Over 10% of death-over deliveries now "
                "result in sixes, representing a fundamental shift in finishing capabilities.",
                "highlight"
            )
    
    # ── Phase Wicket Analysis ──────────────────────────────────────────────────
    section_header("Phase Wicket Risk Analysis")
    
    wicket_phase = data_loader.get('wicket_phase')
    if wicket_phase is not None:
        if 'wkts_per_over' in wicket_phase.columns and 'phase' in wicket_phase.columns:
            fig = go.Figure()
            
            phase_data = wicket_phase[wicket_phase['innings'] == 1] if 'innings' in wicket_phase.columns else wicket_phase
            
            for phase in phase_data['phase'].unique():
                data = phase_data[phase_data['phase'] == phase].sort_values('season')
                fig.add_trace(go.Scatter(
                    x=data['season'],
                    y=data['wkts_per_over'],
                    mode='lines+markers',
                    name=phase
                ))
            
            fig.update_layout(
                title="Wickets Lost Per Over by Phase",
                xaxis_title="Season",
                yaxis_title="Wickets Per Over",
                template='plotly_white',
                height=400,
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)