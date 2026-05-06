"""
IPL Scoring Evolution Analytics Dashboard.
Main application entry point.
"""

import streamlit as st

from config.settings import DATA_DIR, PAGE_CONFIG
from utils.data_loader import DataLoader
from utils.styles import apply_custom_css
from views.chase_analysis import render_chase_analysis
from views.conclusion import render_conclusion
from views.data_explorer import render_data_explorer
from views.era_analysis import render_era_analysis
from views.impact_player_era import render_impact_player_era
from views.overview import render_overview
from views.phase_analysis import render_phase_analysis
from views.scoring_evolution import render_scoring_evolution
from views.team_evolution import render_team_evolution
from views.venue_analysis import render_venue_analysis

PAGE_DEFINITIONS = [
    ("Overview", "overview", "Dashboard"),
    ("Scoring Evolution", "scoring-evolution", "Trend"),
    ("Era Analysis", "era-analysis", "Era"),
    ("Phase Analysis", "phase-analysis", "Phase"),
    ("Team Evolution", "team-evolution", "Teams"),
    ("Venue Analysis", "venue-analysis", "Venue"),
    ("Chase Analysis", "chase-analysis", "Chase"),
    ("Impact Player Era", "impact-player-era", "Impact"),
    ("Conclusion", "conclusion", "Close"),
    ("Data Explorer", "data-explorer", "Data"),
]

PAGE_RENDERERS = {
    "Overview": render_overview,
    "Scoring Evolution": render_scoring_evolution,
    "Era Analysis": render_era_analysis,
    "Phase Analysis": render_phase_analysis,
    "Team Evolution": render_team_evolution,
    "Venue Analysis": render_venue_analysis,
    "Chase Analysis": render_chase_analysis,
    "Impact Player Era": render_impact_player_era,
    "Conclusion": render_conclusion,
    "Data Explorer": render_data_explorer,
}

PAGE_TO_SLUG = {page_name: slug for page_name, slug, _ in PAGE_DEFINITIONS}
SLUG_TO_PAGE = {slug: page_name for page_name, slug, _ in PAGE_DEFINITIONS}
DEFAULT_PAGE = "Overview"

st.set_page_config(**PAGE_CONFIG)
apply_custom_css()


def get_query_param(name: str):
    """Read a query param with Streamlit API compatibility."""
    if hasattr(st, "query_params"):
        value = st.query_params.get(name)
        if isinstance(value, list):
            return value[0] if value else None
        return value

    params = st.experimental_get_query_params()
    value = params.get(name)
    if isinstance(value, list):
        return value[0] if value else None
    return value


def set_query_param(name: str, value: str):
    """Write a query param with Streamlit API compatibility."""
    if hasattr(st, "query_params"):
        st.query_params[name] = value
        return
    st.experimental_set_query_params(**{name: value})


def resolve_page_from_query_params() -> str:
    """Resolve the current page from the `page` query parameter."""
    slug = get_query_param("page")
    if not slug:
        return DEFAULT_PAGE
    return SLUG_TO_PAGE.get(str(slug).strip().lower(), DEFAULT_PAGE)


def set_current_page(page_name: str):
    """Persist page selection in session state and query params."""
    normalized_page = page_name if page_name in PAGE_RENDERERS else DEFAULT_PAGE
    st.session_state.current_page = normalized_page
    set_query_param("page", PAGE_TO_SLUG[normalized_page])


def init_session_state():
    """Initialize session state variables."""
    if "data_loader" not in st.session_state:
        st.session_state.data_loader = DataLoader(DATA_DIR)

    if "current_page" not in st.session_state:
        st.session_state.current_page = resolve_page_from_query_params()

    if "filters" not in st.session_state:
        st.session_state.filters = {}


def sync_page_state():
    """Sync session state and query params to a valid current page."""
    resolved_page = resolve_page_from_query_params()
    current_page = st.session_state.get("current_page", DEFAULT_PAGE)

    if current_page not in PAGE_RENDERERS:
        current_page = DEFAULT_PAGE

    if get_query_param("page") and resolved_page != current_page:
        current_page = resolved_page

    set_current_page(current_page)


def render_navigation():
    """Render the sidebar navigation."""
    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <h1>IPL Analytics</h1>
            <p>Scoring Evolution Dashboard</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Navigation")

    for page_name, _, _ in PAGE_DEFINITIONS:
        is_active = st.session_state.current_page == page_name
        if st.sidebar.button(
            page_name,
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            set_current_page(page_name)
            st.rerun()

    st.sidebar.markdown("---")

    with st.sidebar.expander("About"):
        st.markdown(
            """
            **IPL Scoring Evolution Analytics**

            A research-grade analytics platform
            investigating how and why IPL scoring
            has significantly inflated after the
            2021-2022 seasons.

            **Key Analyses:**
            - Score evolution trends
            - Era comparisons
            - Phase analysis
            - Team transformations
            - Venue effects
            - Impact Player rule
            - Chase dynamics

            **Data:** IPL 2008-2025
            """
        )

    st.sidebar.markdown("---")
    st.sidebar.caption("© 2025 IPL Analytics | Research Dashboard")


def render_current_page():
    """Render the selected page and surface page errors clearly."""
    current_page = st.session_state.current_page
    renderer = PAGE_RENDERERS.get(current_page, PAGE_RENDERERS[DEFAULT_PAGE])

    try:
        renderer(st.session_state.data_loader, st.session_state.filters)
    except Exception as exc:
        st.error(f"Unable to render '{current_page}'.")
        st.exception(exc)


def main():
    """Main application entry point."""
    init_session_state()
    sync_page_state()
    render_navigation()
    render_current_page()


if __name__ == "__main__":
    main()
