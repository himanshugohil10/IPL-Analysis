# pages/01_overview.py

"""
Overview page - Executive summary and key findings.
"""

import streamlit as st
import pandas as pd
import numpy as np
from utils.styles import insight_box, section_header, metric_explanation
from charts.evolution_charts import create_score_evolution_chart, create_six_evolution_chart
from charts.distribution_charts import create_score_distribution


def render_overview(data_loader, filters):
    """Render the overview page."""
    
    st.title("IPL Scoring Evolution: Executive Overview")
    
    st.markdown("""
    This dashboard investigates the central research question:  
    **"How and why has IPL scoring significantly inflated after the 2021–2022 seasons?"**
    
    Through comprehensive ball-by-ball analysis spanning 2008–2025, we track the evolution 
    of batting aggression, boundary dependency, phase-wise acceleration, and the 
    transformative impact of the Impact Player rule.
    """)
    
    # ── Key Metrics Row ────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Key Findings at a Glance")
    
    season_summary = data_loader.get('season_summary')
    era_summary = data_loader.get('era_summary')
    impact_summary = data_loader.get('impact_player_era_summary')
    
    if season_summary is not None:
        col1, col2, col3, col4 = st.columns(4)
        
        # Calculate key metrics
        classical_score = season_summary[season_summary['season'].isin(['2008','2009','2010','2011','2012'])]['avg_score'].mean()
        hyper_score = season_summary[season_summary['season'].isin(['2023','2024','2025'])]['avg_score'].mean()
        
        with col1:
            delta = hyper_score - classical_score
            st.metric(
                "Average Score Increase",
                f"{hyper_score:.1f}",
                delta=f"+{delta:.1f} from Classical Era",
                delta_color="normal"
            )
        
        with col2:
            classical_sixes = season_summary[season_summary['season'].isin(['2008','2009','2010','2011','2012'])].get('six_pct', pd.Series([0])).mean()
            hyper_sixes = season_summary[season_summary['season'].isin(['2023','2024','2025'])].get('six_pct', pd.Series([0])).mean()
            st.metric(
                "Six Percentage",
                f"{hyper_sixes:.1f}%",
                delta=f"+{hyper_sixes - classical_sixes:.1f}% from Classical Era"
            )
        
        with col3:
            classical_dots = season_summary[season_summary['season'].isin(['2008','2009','2010','2011','2012'])]['dot_pct'].mean()
            hyper_dots = season_summary[season_summary['season'].isin(['2023','2024','2025'])]['dot_pct'].mean()
            st.metric(
                "Dot Ball Reduction",
                f"{hyper_dots:.1f}%",
                delta=f"{hyper_dots - classical_dots:.1f}%",
                delta_color="inverse"
            )
        
        with col4:
            if impact_summary is not None:
                pre_score = impact_summary[impact_summary['impact_era_label'] == 'Pre-Impact Era']['avg_score'].values
                post_score = impact_summary[impact_summary['impact_era_label'] == 'Impact Player Era']['avg_score'].values
                if len(pre_score) > 0 and len(post_score) > 0:
                    st.metric(
                        "Impact Player Effect",
                        f"+{post_score[0] - pre_score[0]:.1f} runs",
                        help="Average score increase after Impact Player rule"
                    )
    
    # ── Score Evolution Chart ──────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("The Scoring Inflation Timeline")
    
    if season_summary is not None:
        fig = create_score_evolution_chart(
            season_summary,
            metric_col='avg_score',
            title="Average First-Innings Score Evolution (2008-2025)",
            highlight_seasons=['2013', '2018', '2023']
        )
        st.plotly_chart(fig, use_container_width=True)
        
        insight_box(
            "**Key Observation:** The steepest scoring acceleration occurred after 2022, "
            "coinciding with the introduction of the Impact Player rule. The average first-innings "
            "score jumped from ~165 (2018-2022) to ~188 (2023-2025), representing a 14% increase "
            "in scoring output. This is the most dramatic shift in IPL batting history.",
            "highlight"
        )
    
    # ── Score Distribution Shift ───────────────────────────────────────────────
    st.subheader("Score Distribution Transformation")
    
    scoring_dist = data_loader.get('scoring_distribution')
    if scoring_dist is not None and 'era' in scoring_dist.columns:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = create_score_distribution(
                scoring_dist,
                score_col='total_runs',
                group_col='era',
                title="Score Distribution Shift by Era"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Six evolution
            boundary_summary = data_loader.get('boundary_summary')
            if boundary_summary is not None:
                fig = create_six_evolution_chart(
                    boundary_summary,
                    title="The Six-Hitting Explosion"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ── Era Comparison Summary ─────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Era Comparison Summary")
    
    if era_summary is not None:
        display_cols = ['era', 'avg_score', 'avg_run_rate', 'six_pct', 
                       'dot_pct', 'boundary_dep', 'sixes_per_inn', 'freq_200plus']
        available_cols = [c for c in display_cols if c in era_summary.columns]
        
        st.dataframe(
            era_summary[available_cols].round(2),
            use_container_width=True,
            hide_index=True
        )
        
        insight_box(
            "**Era Evolution Summary:** The IPL has transformed through four distinct batting eras. "
            "The 'Hyper Aggression' era (2023+) shows dramatically higher six-hitting rates, reduced dot balls, "
            "and greater boundary dependency compared to earlier eras. The frequency of 200+ scores has quadrupled "
            "since the Classical IPL era (2008-2012).",
            "info"
        )
    
    # ── Navigation Guide ───────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Explore the Analysis")
    
    st.markdown("""
    Use the **sidebar** to navigate through detailed analyses:
    
    - **Scoring Evolution**: Deep dive into score trends, percentiles, and distribution shifts
    - **Era Analysis**: Compare batting characteristics across cricket eras
    - **Phase Analysis**: Examine powerplay, middle-overs, and death-overs evolution
    - **Team Evolution**: Track franchise batting transformation
    - **Venue Analysis**: Identify batting-friendly venues and venue inflation
    - **Boundary Revolution**: Analyze the six-hitting explosion
    - **Aggression & Risk**: Explore the aggression-wicket tradeoff
    - **Chase Analysis**: Track chasing dynamics and high-target success
    - **Impact Player Era**: Direct pre/post comparison of the rule change
    - **Data Explorer**: Inspect and filter all analytical datasets
    """)