# config/__init__.py

"""
Configuration package for the IPL Analytics Dashboard.
Contains global settings, constants, and styling configurations.
"""

from .settings import (
    PAGE_CONFIG,
    DATA_DIR,
    STYLES_DIR,
    ERA_ORDER,
    ERA_COLORS,
    PHASES,
    PHASE_COLORS,
    METRIC_DESCRIPTIONS,
    SEQUENTIAL_COLORS,
    TEAM_COLORS_DEFAULT,
    CHART_TEMPLATE,
    CHART_HEIGHT_DEFAULT,
    CHART_HEIGHT_SMALL,
    CHART_HEIGHT_LARGE,
    DEFAULT_SEASONS,
    DEFAULT_ERAS,
    CACHE_TTL,
    CUSTOM_CSS
)

__all__ = [
    'PAGE_CONFIG',
    'DATA_DIR',
    'STYLES_DIR',
    'ERA_ORDER',
    'ERA_COLORS',
    'PHASES',
    'PHASE_COLORS',
    'METRIC_DESCRIPTIONS',
    'SEQUENTIAL_COLORS',
    'TEAM_COLORS_DEFAULT',
    'CHART_TEMPLATE',
    'CHART_HEIGHT_DEFAULT',
    'CHART_HEIGHT_SMALL',
    'CHART_HEIGHT_LARGE',
    'DEFAULT_SEASONS',
    'DEFAULT_ERAS',
    'CACHE_TTL',
    'CUSTOM_CSS'
]