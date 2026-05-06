# utils/filters.py

"""
Reusable filtering system for the IPL Analytics Dashboard.
"""

import streamlit as st
import pandas as pd
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class FilterState:
    """Container for filter states."""
    selected_seasons: Tuple[str, str] = ('2008', '2025')
    selected_eras: List[str] = field(default_factory=lambda: [
        "Classical IPL", "Analytical IPL", 
        "Intent Revolution", "Hyper Aggression"
    ])
    selected_teams: List[str] = field(default_factory=list)
    selected_venues: List[str] = field(default_factory=list)
    selected_phases: List[str] = field(default_factory=lambda: [
        "Powerplay", "Middle Overs", "Death Overs"
    ])
    innings_filter: str = "All"
    score_range: Tuple[int, int] = (0, 300)
    run_rate_range: Tuple[float, float] = (0.0, 15.0)


class FilterManager:
    """Manages filter state and renders filter widgets."""
    
    def __init__(self):
        self.state = FilterState()
        self._sidebar = None
    
    def render_global_filters(
        self,
        available_seasons: List[str],
        available_teams: List[str] = None,
        available_venues: List[str] = None,
        show_era: bool = True,
        show_team: bool = True,
        show_venue: bool = True,
        show_phase: bool = False,
        show_innings: bool = False,
        show_score_range: bool = False,
    ) -> FilterState:
        """
        Render global filter widgets in the sidebar.
        
        Parameters:
        -----------
        available_seasons : List[str]
            List of all available seasons
        available_teams : List[str], optional
            List of all available teams
        available_venues : List[str], optional
            List of all available venues
        show_* : bool
            Whether to show specific filter sections
        
        Returns:
        --------
        FilterState: Current filter state
        """
        st.sidebar.markdown("## Global Filters")
        st.sidebar.markdown("---")
        
        # Season range filter
        if available_seasons:
            season_years = sorted([int(s) for s in available_seasons if s.isdigit()])
            if season_years:
                default_start = min(season_years)
                default_end = max(season_years)
                
                self.state.selected_seasons = st.sidebar.select_slider(
                    "Season Range",
                    options=season_years,
                    value=(default_start, default_end),
                    format_func=lambda x: f"IPL {x}"
                )
        
        # Era filter
        if show_era:
            era_options = [
                "Classical IPL", "Analytical IPL", 
                "Intent Revolution", "Hyper Aggression"
            ]
            self.state.selected_eras = st.sidebar.multiselect(
                "Era",
                options=era_options,
                default=era_options,
                help="Select eras to include in analysis"
            )
        
        # Team filter
        if show_team and available_teams:
            self.state.selected_teams = st.sidebar.multiselect(
                "Teams",
                options=sorted(available_teams),
                default=None,
                placeholder="All Teams",
                help="Select specific teams or leave empty for all"
            )
        
        # Venue filter
        if show_venue and available_venues:
            self.state.selected_venues = st.sidebar.multiselect(
                "Venues",
                options=sorted(available_venues),
                default=None,
                placeholder="All Venues",
                help="Select specific venues or leave empty for all"
            )
        
        # Phase filter
        if show_phase:
            self.state.selected_phases = st.sidebar.multiselect(
                "Match Phase",
                options=["Powerplay", "Middle Overs", "Death Overs"],
                default=["Powerplay", "Middle Overs", "Death Overs"],
                help="Select innings phases for analysis"
            )
        
        # Innings filter
        if show_innings:
            self.state.innings_filter = st.sidebar.selectbox(
                "Innings",
                options=["All", "1st Innings", "2nd Innings"],
                index=0
            )
        
        # Score range filter
        if show_score_range:
            self.state.score_range = st.sidebar.slider(
                "Score Range",
                min_value=0,
                max_value=300,
                value=(0, 300),
                step=10,
                help="Filter by total innings score"
            )
        
        return self.state
    
    def apply_season_filter(self, df: pd.DataFrame, season_col: str = 'season') -> pd.DataFrame:
        """Filter dataframe by selected season range."""
        if df is None or season_col not in df.columns:
            return df
        
        start, end = self.state.selected_seasons
        df = df.copy()
        df[season_col] = df[season_col].astype(str)
        
        return df[
            (df[season_col].astype(int) >= start) & 
            (df[season_col].astype(int) <= end)
        ]
    
    def apply_era_filter(self, df: pd.DataFrame, era_col: str = 'era') -> pd.DataFrame:
        """Filter dataframe by selected eras."""
        if df is None or era_col not in df.columns or not self.state.selected_eras:
            return df
        
        return df[df[era_col].isin(self.state.selected_eras)]
    
    def apply_team_filter(self, df: pd.DataFrame, team_col: str = 'batting_team') -> pd.DataFrame:
        """Filter dataframe by selected teams."""
        if df is None or team_col not in df.columns or not self.state.selected_teams:
            return df
        
        return df[df[team_col].isin(self.state.selected_teams)]
    
    def apply_filters(
        self, 
        df: pd.DataFrame,
        season_col: str = 'season',
        era_col: str = 'era',
        team_col: str = None,
        venue_col: str = None,
        phase_col: str = None
    ) -> pd.DataFrame:
        """Apply all active filters to a dataframe."""
        if df is None:
            return df
        
        filtered = df.copy()
        
        filtered = self.apply_season_filter(filtered, season_col)
        filtered = self.apply_era_filter(filtered, era_col)
        
        if team_col and self.state.selected_teams:
            filtered = self.apply_team_filter(filtered, team_col)
        
        if venue_col and self.state.selected_venues:
            filtered = filtered[filtered[venue_col].isin(self.state.selected_venues)]
        
        if phase_col and self.state.selected_phases:
            filtered = filtered[filtered[phase_col].isin(self.state.selected_phases)]
        
        return filtered
    
    def reset_filters(self):
        """Reset all filters to default values."""
        self.state = FilterState()