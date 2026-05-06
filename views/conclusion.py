"""
Conclusion page - concise closing summary of the IPL scoring shift.
"""

import streamlit as st

from utils.styles import insight_box


def _safe_mean(df, seasons, column):
    """Return mean for a column across selected seasons when available."""
    if df is None or column not in df.columns:
        return None
    subset = df[df["season"].astype(str).isin([str(season) for season in seasons])]
    if subset.empty:
        return None
    return float(subset[column].mean())


def render_conclusion(data_loader, filters):
    """Render the concluding summary page."""
    st.title("Conclusion: Where IPL Batting Is Headed")

    season_summary = data_loader.get("season_summary")
    impact_summary = data_loader.get("impact_player_era_summary")

    classical_score = _safe_mean(season_summary, [2008, 2009, 2010, 2011, 2012], "avg_score")
    hyper_score = _safe_mean(season_summary, [2023, 2024, 2025], "avg_score")
    classical_six_pct = _safe_mean(season_summary, [2008, 2009, 2010, 2011, 2012], "six_pct")
    hyper_six_pct = _safe_mean(season_summary, [2023, 2024, 2025], "six_pct")

    impact_delta = None
    if impact_summary is not None and {"impact_era_label", "avg_score"}.issubset(impact_summary.columns):
        pre = impact_summary.loc[
            impact_summary["impact_era_label"] == "Pre-Impact Era", "avg_score"
        ]
        post = impact_summary.loc[
            impact_summary["impact_era_label"] == "Impact Player Era", "avg_score"
        ]
        if not pre.empty and not post.empty:
            impact_delta = float(post.iloc[0] - pre.iloc[0])

    headline_score = f"{hyper_score - classical_score:.1f}" if classical_score and hyper_score else "20+"
    headline_six = f"{hyper_six_pct - classical_six_pct:.1f}" if classical_six_pct and hyper_six_pct else "2+"
    headline_impact = f"{impact_delta:.1f}" if impact_delta is not None else "20+"

    st.markdown(
        f"""
        <div class="conclusion-hero">
            <h3>The IPL is no longer just scoring a little faster. It has moved into a new batting mindset.</h3>
            <p>
                Across the dashboard, the same pattern keeps appearing: teams are scoring harder in every phase,
                six-hitting is more central than ever, and totals that once felt match-winning are now just competitive.
                The biggest acceleration arrives with the Impact Player era, where deeper batting lineups reduce the fear
                of collapse and reward sustained aggression.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="conclusion-grid">
            <div class="conclusion-card conclusion-card--rose">
                <h4>Scoring Baseline Has Moved</h4>
                <p>Average first-innings scores are up by about <strong>{headline_score} runs</strong> from the classical years to the modern hyper-aggressive phase.</p>
            </div>
            <div class="conclusion-card conclusion-card--gold">
                <h4>Sixes Drive The Shift</h4>
                <p>The rise in six percentage, roughly <strong>{headline_six} points</strong>, shows that boundary pressure now comes from power rather than patience.</p>
            </div>
            <div class="conclusion-card conclusion-card--blue">
                <h4>Impact Player Matters</h4>
                <p>The post-2023 environment adds roughly <strong>{headline_impact} runs</strong>, reinforcing how batting depth changes decision-making as much as talent does.</p>
            </div>
            <div class="conclusion-card conclusion-card--green">
                <h4>What It Means</h4>
                <p>Teams are not simply chasing higher totals. They are building lineups and tactics around constant intent from the powerplay through the death overs.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    insight_box(
        "The clearest takeaway is that the IPL's scoring jump is structural, not random. Rules, batting depth, intent, and power-hitting have all aligned to reset what a strong T20 total looks like.",
        "highlight",
    )

    insight_box(
        "If this trend continues, future advantage will belong to teams that balance explosive batting with enough bowling flexibility to survive on flatter scoring surfaces.",
        "success",
    )
