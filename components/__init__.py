# components/__init__.py

"""
Components package for reusable UI components.
Includes sidebar navigation, metric displays, and insight widgets.
"""

from .sidebar import render_sidebar, render_global_filters, render_page_navigation
from .metrics import (
    render_metric_card,
    render_metric_row,
    render_insight_box,
    render_section_header,
    render_comparison_table
)

__all__ = [
    'render_sidebar',
    'render_global_filters',
    'render_page_navigation',
    'render_metric_card',
    'render_metric_row',
    'render_insight_box',
    'render_section_header',
    'render_comparison_table'
]