# utils/helpers.py

"""
Utility functions for the IPL Analytics Dashboard.
"""

import numpy as np
import pandas as pd
from typing import Union, Optional, Tuple, Any


def safe_divide(
    numerator: Union[float, pd.Series, np.ndarray],
    denominator: Union[float, pd.Series, np.ndarray],
    default: float = np.nan
) -> Union[float, pd.Series, np.ndarray]:
    """Safe division handling zero denominators."""
    if isinstance(numerator, (pd.Series, np.ndarray)) or \
       isinstance(denominator, (pd.Series, np.ndarray)):
        result = np.where(
            denominator != 0,
            numerator / denominator,
            default
        )
        if isinstance(numerator, pd.Series):
            return pd.Series(result, index=numerator.index)
        return result
    else:
        return numerator / denominator if denominator != 0 else default


def format_pct(value: float, decimals: int = 1) -> str:
    """Format a value as percentage string."""
    if pd.isna(value):
        return "N/A"
    return f"{value:.{decimals}f}%"


def format_number(value: float, decimals: int = 1) -> str:
    """Format a number with thousands separator."""
    if pd.isna(value):
        return "N/A"
    if abs(value) >= 1000:
        return f"{value:,.{decimals}f}"
    return f"{value:.{decimals}f}"


def get_metric_description(metric: str) -> str:
    """Get human-readable description for a metric."""
    descriptions = {
        "avg_score": "Average team score per innings",
        "avg_run_rate": "Average runs scored per over",
        "boundary_pct": "Percentage of deliveries that are boundaries",
        "six_pct": "Percentage of deliveries that are sixes",
        "dot_pct": "Percentage of deliveries with zero runs",
        "boundary_dep": "Percentage of runs coming from boundaries",
        "frequency_200plus": "Proportion of innings with 200+ runs",
        "chase_success_pct": "Percentage of successful run chases",
        "six_four_ratio": "Ratio of sixes to fours hit",
        "balls_per_bdry": "Average balls faced per boundary",
        "wkts_per_over": "Average wickets lost per over",
        "runs_per_wicket": "Runs scored per wicket lost",
        "rotation_pct": "Percentage of deliveries with 1-3 runs scored",
    }
    return descriptions.get(metric, "")


def create_insight_text(
    current_value: float,
    previous_value: float,
    metric_name: str,
    increasing_is_good: bool = True,
    significance_threshold: float = 0.05
) -> str:
    """
    Generate contextual insight text based on metric comparison.
    
    Parameters:
    -----------
    current_value : float
        Current period metric value
    previous_value : float
        Previous period metric value for comparison
    metric_name : str
        Name of the metric for the insight text
    increasing_is_good : bool
        Whether an increase is considered positive
    significance_threshold : float
        Threshold for considering the change significant
    """
    if pd.isna(current_value) or pd.isna(previous_value):
        return ""
    
    change_pct = ((current_value - previous_value) / abs(previous_value)) * 100
    
    if abs(change_pct) < significance_threshold * 100:
        return f"{metric_name} has remained relatively stable ({change_pct:+.1f}% change)."
    
    direction = "increased" if change_pct > 0 else "decreased"
    significance = "significantly" if abs(change_pct) > 10 else "moderately"
    
    if (change_pct > 0 and increasing_is_good) or (change_pct < 0 and not increasing_is_good):
        tone = "This represents an improvement in"
    else:
        tone = "This indicates a decline in"
    
    return (
        f"{metric_name} has {significance} {direction} by {abs(change_pct):.1f}%. "
        f"{tone} batting dynamics."
    )


def detect_trend_direction(
    series: pd.Series,
    window: int = 3
) -> Tuple[str, float]:
    """
    Detect the overall trend direction in a time series.
    
    Returns:
    --------
    Tuple[str, float]: Direction ('increasing', 'decreasing', 'stable') and slope
    """
    from scipy import stats
    
    x = np.arange(len(series))
    y = series.values
    
    # Remove NaN values
    mask = ~np.isnan(y)
    if mask.sum() < 2:
        return "stable", 0.0
    
    x_clean = x[mask]
    y_clean = y[mask]
    
    slope, _, _, p_value, _ = stats.linregress(x_clean, y_clean)
    
    if p_value > 0.05:
        return "stable", slope
    elif slope > 0:
        return "increasing", slope
    else:
        return "decreasing", slope


def create_season_label(season_str: str) -> str:
    """Create a clean season label."""
    try:
        year = int(season_str)
        return f"IPL {year}"
    except:
        return season_str


def get_era_for_season(season: str) -> str:
    """Map season to era."""
    year = int(season) if season.isdigit() else 0
    
    if year <= 2012:
        return "Classical IPL"
    elif year <= 2018:
        return "Analytical IPL"
    elif year <= 2022:
        return "Intent Revolution"
    else:
        return "Hyper Aggression"