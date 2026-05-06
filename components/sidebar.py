# components/sidebar.py

"""
Advanced sidebar component with navigation and filters.
Provides consistent sidebar experience across all pages.
"""

import streamlit as st
from typing import List, Optional, Dict, Callable, Tuple
import pandas as pd


def render_page_navigation(
    pages: Dict[str, str],
    current_page: str,
    on_page_change: Callable = None
) -> str:
    """
    Render the page navigation buttons in the sidebar.
    
    Parameters:
    -----------
    pages : Dict[str, str]
        Dictionary mapping page names to emoji icons
    current_page : str
        Currently active page name
    on_page_change : Callable, optional
        Callback when page changes
    
    Returns:
    --------
    str : Selected page name
    """
    st.sidebar.markdown("### Navigation")
    
    selected_page = current_page
    
    for page_name, icon in pages.items():
        button_type = "primary" if current_page == page_name else "secondary"
        
        if st.sidebar.button(
            f"{icon} {page_name}",
            key=f"nav_{page_name}",
            use_container_width=True,
            type=button_type
        ):
            selected_page = page_name
            if on_page_change:
                on_page_change(page_name)
            st.session_state.current_page = page_name
            st.rerun()
    
    return selected_page


def render_global_filters(
    data_loader,
    filter_state: Dict = None
) -> Dict:
    """
    Render global filter widgets in the sidebar.
    
    Parameters:
    -----------
    data_loader : DataLoader
        Data loader instance for accessing datasets
    filter_state : Dict, optional
        Existing filter state to populate defaults
    
    Returns:
    --------
    Dict : Updated filter state
    """
    if filter_state is None:
        filter_state = {}
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Global Filters")
    
    filters = {}
    
    # ── Season Range Filter ────────────────────────────────────────────────────
    season_summary = data_loader.get('season_summary')
    if season_summary is not None and 'season' in season_summary.columns:
        seasons = sorted([
            int(s) for s in season_summary['season'].unique() 
            if s.isdigit()
        ])
        
        if seasons:
            default_start = filter_state.get('season_start', min(seasons))
            default_end = filter_state.get('season_end', max(seasons))
            
            season_range = st.sidebar.select_slider(
                "Season Range",
                options=seasons,
                value=(
                    max(default_start, min(seasons)), 
                    min(default_end, max(seasons))
                ),
                format_func=lambda x: f"IPL {x}",
                help="Select the range of seasons to analyze"
            )
            
            filters['season_range'] = season_range
            filters['season_start'] = season_range[0]
            filters['season_end'] = season_range[1]
    
    # ── Era Filter ─────────────────────────────────────────────────────────────
    era_options = [
        "Classical IPL",
        "Analytical IPL", 
        "Intent Revolution",
        "Hyper Aggression"
    ]
    
    default_eras = filter_state.get('selected_eras', era_options)
    valid_defaults = [e for e in default_eras if e in era_options]
    
    filters['selected_eras'] = st.sidebar.multiselect(
        "Eras",
        options=era_options,
        default=valid_defaults if valid_defaults else era_options,
        help="Select IPL eras to include in analysis"
    )
    
    # ── Team Filter ────────────────────────────────────────────────────────────
    team_season = data_loader.get('team_season_summary')
    available_teams = []
    
    if team_season is not None and 'batting_team' in team_season.columns:
        available_teams = sorted(team_season['batting_team'].unique())
    
    if not available_teams:
        # Try other datasets
        for dataset_name in ['season_summary', 'scoring_distribution']:
            df = data_loader.get(dataset_name)
            if df is not None and 'batting_team' in df.columns:
                available_teams = sorted(df['batting_team'].unique())
                break
    
    if available_teams:
        default_teams = filter_state.get('selected_teams', [])
        filters['selected_teams'] = st.sidebar.multiselect(
            "Teams",
            options=available_teams,
            default=default_teams if default_teams else [],
            placeholder="All Teams",
            help="Select specific franchises or leave empty for all"
        )
        filters['available_teams'] = available_teams
    else:
        filters['selected_teams'] = []
        filters['available_teams'] = []
    
    # ── Venue Filter ───────────────────────────────────────────────────────────
    venue_data = data_loader.get('venue_summary')
    available_venues = []
    
    if venue_data is not None and 'venue' in venue_data.columns:
        available_venues = sorted(venue_data['venue'].unique())
    
    if not available_venues:
        venue_season = data_loader.get('venue_season_summary')
        if venue_season is not None and 'venue' in venue_season.columns:
            available_venues = sorted(venue_season['venue'].unique())
    
    if available_venues:
        default_venues = filter_state.get('selected_venues', [])
        filters['selected_venues'] = st.sidebar.multiselect(
            "Venues",
            options=available_venues,
            default=default_venues if default_venues else [],
            placeholder="All Venues",
            help="Select specific venues or leave empty for all"
        )
        filters['available_venues'] = available_venues
    else:
        filters['selected_venues'] = []
        filters['available_venues'] = []
    
    # ── Phase Filter ───────────────────────────────────────────────────────────
    show_phase_filter = filter_state.get('show_phase_filter', False)
    if show_phase_filter:
        phase_options = ["Powerplay", "Middle Overs", "Death Overs"]
        default_phases = filter_state.get('selected_phases', phase_options)
        
        filters['selected_phases'] = st.sidebar.multiselect(
            "Match Phases",
            options=phase_options,
            default=default_phases,
            help="Select innings phases to analyze"
        )
    
    # ── Score Threshold Filter ─────────────────────────────────────────────────
    show_score_filter = filter_state.get('show_score_filter', False)
    if show_score_filter:
        filters['score_threshold'] = st.sidebar.slider(
            "Minimum Score Threshold",
            min_value=0,
            max_value=300,
            value=filter_state.get('score_threshold', 0),
            step=10,
            help="Show only innings above this score"
        )
    
    # ── Innings Filter ─────────────────────────────────────────────────────────
    show_innings_filter = filter_state.get('show_innings_filter', False)
    if show_innings_filter:
        filters['innings_filter'] = st.sidebar.selectbox(
            "Innings",
            options=["All", "1st Innings", "2nd Innings"],
            index=filter_state.get('innings_filter_index', 0),
            help="Filter by innings number"
        )
    
    st.sidebar.markdown("---")
    
    return filters


def render_chart_options() -> Dict:
    """
    Render chart customization options in the sidebar.
    
    Returns:
    --------
    Dict : Chart configuration options
    """
    with st.sidebar.expander("Chart Options"):
        options = {}
        
        options['chart_theme'] = st.selectbox(
            "Chart Theme",
            options=["plotly_white", "plotly_dark", "ggplot2", "seaborn"],
            index=0,
            help="Select the visual theme for charts"
        )
        
        options['show_trendline'] = st.checkbox(
            "Show Trend Lines",
            value=True,
            help="Display trend lines on charts"
        )
        
        options['chart_height'] = st.slider(
            "Chart Height",
            min_value=300,
            max_value=800,
            value=500,
            step=50,
            help="Adjust the height of charts"
        )
        
        options['show_data_points'] = st.checkbox(
            "Show Data Points",
            value=True,
            help="Display individual data points on line charts"
        )
        
        options['show_grid'] = st.checkbox(
            "Show Grid Lines",
            value=True,
            help="Display grid lines for easier reading"
        )
    
    return options


def render_sidebar(
    page_title: str = "IPL Analytics",
    current_page: str = "Overview",
    data_loader = None,
    filter_state: Dict = None,
    show_phase_filter: bool = False,
    show_score_filter: bool = False,
    show_innings_filter: bool = False,
    on_page_change: Callable = None
) -> Tuple[str, Dict, Dict]:
    """
    Render the complete sidebar with navigation and filters.
    
    Parameters:
    -----------
    page_title : str
        Title to display at top of sidebar
    current_page : str
        Currently active page
    data_loader : DataLoader
        Data loader instance
    filter_state : Dict, optional
        Existing filter state
    show_*_filter : bool
        Whether to show specific filter sections
    on_page_change : Callable, optional
        Callback for page changes
    
    Returns:
    --------
    Tuple[str, Dict, Dict]: (selected_page, filters, chart_options)
    """
    
    # ── Header ─────────────────────────────────────────────────────────────────
    st.sidebar.markdown(f"""
    <div style='text-align: center; padding: 1.5rem 0 1rem 0;'>
        <div style='font-size: 2rem; margin-bottom: 0.5rem;'>🏏</div>
        <h2 style='color: #e94560; margin: 0; font-size: 1.5rem; font-weight: 700;'>
            {page_title}
        </h2>
        <p style='color: #a0a0b0; font-size: 0.8rem; margin-top: 0.3rem;'>
            Scoring Evolution Dashboard
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    
    # ── Page Navigation ────────────────────────────────────────────────────────
    pages = {
        "Overview": "📊",
        "Scoring Evolution": "📈",
        "Era Analysis": "🏛️",
        "Phase Analysis": "⚡",
        "Team Evolution": "🏆",
        "Venue Analysis": "🏟️",
        "Chase Analysis": "🎯",
        "Impact Player Era": "🔄",
        "Data Explorer": "🔍",
    }
    
    selected_page = render_page_navigation(pages, current_page, on_page_change)
    
    # ── Global Filters ─────────────────────────────────────────────────────────
    if filter_state is None:
        filter_state = {}
    
    filter_state['show_phase_filter'] = show_phase_filter
    filter_state['show_score_filter'] = show_score_filter
    filter_state['show_innings_filter'] = show_innings_filter
    
    filters = render_global_filters(data_loader, filter_state) if data_loader else {}
    
    # ── Chart Options ──────────────────────────────────────────────────────────
    chart_options = render_chart_options()
    
    # ── Footer ─────────────────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    
    with st.sidebar.expander("About"):
        st.markdown("""
        **IPL Scoring Evolution Analytics**
        
        A research-grade analytics platform 
        investigating how and why IPL scoring 
        has significantly inflated after the 
        2021–2022 seasons.
        
        **Key Features:**
        - Era comparisons
        - Phase analysis
        - Team evolution
        - Venue effects
        - Impact Player rule
        - Chase dynamics
        
        **Data:** IPL 2008–2025
        
        **Methodology:** 
        Ball-by-ball analysis with 
        statistical trend validation
        """)
    
    st.sidebar.markdown("---")
    st.sidebar.caption("© 2025 IPL Analytics | v1.0.0")
    
    return selected_page, filters, chart_options


def apply_filter_to_dataframe(
    df: pd.DataFrame,
    filters: Dict,
    season_col: str = 'season',
    era_col: str = 'era',
    team_col: str = None,
    venue_col: str = None
) -> pd.DataFrame:
    """
    Apply sidebar filters to a dataframe.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Dataframe to filter
    filters : Dict
        Filter state from sidebar
    season_col : str
        Column name for season
    era_col : str
        Column name for era
    team_col : str
        Column name for team
    venue_col : str
        Column name for venue
    
    Returns:
    --------
    pd.DataFrame : Filtered dataframe
    """
    if df is None:
        return None
    
    filtered = df.copy()
    
    # Season range filter
    if 'season_range' in filters and season_col in filtered.columns:
        season_start, season_end = filters['season_range']
        filtered[season_col] = filtered[season_col].astype(int)
        filtered = filtered[
            (filtered[season_col] >= season_start) & 
            (filtered[season_col] <= season_end)
        ]
    
    # Era filter
    if 'selected_eras' in filters and era_col in filtered.columns:
        if filters['selected_eras']:
            filtered = filtered[filtered[era_col].isin(filters['selected_eras'])]
    
    # Team filter
    if team_col and 'selected_teams' in filters and filters.get('selected_teams'):
        if team_col in filtered.columns:
            filtered = filtered[filtered[team_col].isin(filters['selected_teams'])]
    
    # Venue filter
    if venue_col and 'selected_venues' in filters and filters.get('selected_venues'):
        if venue_col in filtered.columns:
            filtered = filtered[filtered[venue_col].isin(filters['selected_venues'])]
    
    # Score threshold filter
    if 'score_threshold' in filters and filters.get('score_threshold', 0) > 0:
        score_cols = [c for c in filtered.columns if 'score' in c.lower() or 'total_runs' in c.lower()]
        if score_cols:
            filtered = filtered[filtered[score_cols[0]] >= filters['score_threshold']]
    
    return filtered