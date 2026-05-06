# components/metrics.py

"""
Reusable metric display components for the dashboard.
Includes metric cards, insight boxes, and comparison tables.
"""

import streamlit as st
import pandas as pd
from typing import List, Optional, Dict, Any


def render_metric_card(
    label: str,
    value: Any,
    delta: Optional[Any] = None,
    delta_color: str = "normal",
    help_text: Optional[str] = None,
    prefix: str = "",
    suffix: str = "",
    format_str: str = "{:.1f}"
) -> None:
    """
    Render a styled metric card.
    
    Parameters:
    -----------
    label : str
        Metric label
    value : Any
        Metric value
    delta : Any, optional
        Change value to display
    delta_color : str
        "normal", "inverse", or "off"
    help_text : str, optional
        Tooltip text
    prefix : str
        Prefix for the value
    suffix : str
        Suffix for the value
    format_str : str
        Format string for the value
    """
    try:
        formatted_value = format_str.format(float(value))
    except (ValueError, TypeError):
        formatted_value = str(value)
    
    display_value = f"{prefix}{formatted_value}{suffix}"
    
    kwargs = {
        'label': label,
        'value': display_value,
    }
    
    if delta is not None:
        kwargs['delta'] = delta
        kwargs['delta_color'] = delta_color
    
    if help_text:
        kwargs['help'] = help_text
    
    st.metric(**kwargs)


def render_metric_row(
    metrics: List[Dict[str, Any]],
    columns: int = 4,
    container=None
) -> None:
    """
    Render a row of metric cards.
    
    Parameters:
    -----------
    metrics : List[Dict]
        List of metric dictionaries with keys:
        - label, value (required)
        - delta, delta_color, help_text (optional)
    columns : int
        Number of columns to use
    container : st.container, optional
        Container to render in
    """
    if container is None:
        cols = st.columns(columns)
    else:
        cols = container.columns(columns)
    
    for i, metric in enumerate(metrics[:columns]):
        with cols[i % columns]:
            render_metric_card(
                label=metric.get('label', 'Metric'),
                value=metric.get('value', 'N/A'),
                delta=metric.get('delta'),
                delta_color=metric.get('delta_color', 'normal'),
                help_text=metric.get('help_text'),
                prefix=metric.get('prefix', ''),
                suffix=metric.get('suffix', ''),
                format_str=metric.get('format_str', '{:.1f}')
            )


def render_insight_box(
    text: str,
    box_type: str = "info"
) -> None:
    """
    Render a styled insight/information box.
    
    Parameters:
    -----------
    text : str
        Text content (supports markdown)
    box_type : str
        "info", "highlight", "warning", or "success"
    """
    box_styles = {
        "info": {
            "class": "insight-box",
            "icon": "💡",
            "border": "#3498db",
            "bg": "linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)"
        },
        "highlight": {
            "class": "highlight-box",
            "icon": "🔍",
            "border": "#f39c12",
            "bg": "linear-gradient(135deg, #fff9e6 0%, #fff3cd 100%)"
        },
        "warning": {
            "class": "warning-box",
            "icon": "⚠️",
            "border": "#e74c3c",
            "bg": "linear-gradient(135deg, #fde8e8 0%, #f8d7da 100%)"
        },
        "success": {
            "class": "success-box",
            "icon": "✅",
            "border": "#27ae60",
            "bg": "linear-gradient(135deg, #e8f5e9 0%, #d4edda 100%)"
        }
    }
    
    style = box_styles.get(box_type, box_styles["info"])
    
    st.markdown(f"""
    <div class="{style['class']}">
        <strong>{style['icon']} {text.split('**')[0] if '**' in text else ''}</strong>
        <br>{text if '**' not in text else text.split('**')[1] if len(text.split('**')) > 1 else ''}
    </div>
    """, unsafe_allow_html=True)


def render_section_header(
    title: str,
    description: Optional[str] = None,
    level: int = 2
) -> None:
    """
    Render a styled section header.
    
    Parameters:
    -----------
    title : str
        Section title
    description : str, optional
        Subtitle or description
    level : int
        Heading level (2 or 3)
    """
    if level == 2:
        st.markdown(f"## {title}")
    else:
        st.markdown(f"### {title}")
    
    if description:
        st.markdown(f"*{description}*")
    
    st.markdown("---")


def render_comparison_table(
    df: pd.DataFrame,
    columns: List[str] = None,
    highlight_col: str = None,
    title: str = None,
    round_decimals: int = 2
) -> None:
    """
    Render a styled comparison table.
    
    Parameters:
    -----------
    df : pd.DataFrame
        Dataframe to display
    columns : List[str], optional
        Columns to display
    highlight_col : str, optional
        Column to highlight
    title : str, optional
        Table title
    round_decimals : int
        Number of decimal places
    """
    if title:
        st.subheader(title)
    
    if columns:
        display_df = df[columns].copy()
    else:
        display_df = df.copy()
    
    # Round numeric columns
    numeric_cols = display_df.select_dtypes(include=['float64', 'float32']).columns
    display_df[numeric_cols] = display_df[numeric_cols].round(round_decimals)
    
    # Style the dataframe
    if highlight_col and highlight_col in display_df.columns:
        st.dataframe(
            display_df.style.background_gradient(
                subset=[highlight_col],
                cmap='RdYlGn'
            ),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )


def render_tab_metric_display(
    metrics_dict: Dict[str, Dict],
    columns: int = 4
) -> None:
    """
    Render metrics organized in tabs.
    
    Parameters:
    -----------
    metrics_dict : Dict[str, Dict]
        Dictionary with tab names as keys and metric dicts as values
    columns : int
        Number of columns for metric cards
    """
    if not metrics_dict:
        return
    
    tabs = st.tabs(list(metrics_dict.keys()))
    
    for tab, (tab_name, metrics) in zip(tabs, metrics_dict.items()):
        with tab:
            if isinstance(metrics, list):
                render_metric_row(metrics, columns=columns)
            elif isinstance(metrics, dict):
                # Single metric display
                cols = st.columns(columns)
                with cols[0]:
                    render_metric_card(**metrics)
            elif isinstance(metrics, pd.DataFrame):
                render_comparison_table(metrics)