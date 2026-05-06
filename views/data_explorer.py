# pages/11_data_explorer.py

"""
Data Explorer page - Interactive dataset inspection and filtering.
"""

import streamlit as st
import pandas as pd
from utils.styles import section_header


def render_data_explorer(data_loader, filters):
    """Render the data explorer page."""
    
    st.title("Data Explorer")
    
    st.markdown("""
    Explore the underlying analytical datasets used throughout the dashboard. 
    Filter, sort, and inspect data tables to conduct your own analysis.
    """)
    
    # ── Dataset Selection ──────────────────────────────────────────────────────
    available_datasets = data_loader.available_datasets
    
    if not available_datasets:
        st.warning("No datasets found. Check the data directory.")
        return
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        selected_dataset = st.selectbox(
            "Select Dataset to Explore",
            options=available_datasets,
            format_func=lambda x: x.replace('_', ' ').title()
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        export_format = st.selectbox(
            "Export Format",
            options=["None", "CSV", "Excel"],
            index=0
        )
    
    # ── Load and Display Data ──────────────────────────────────────────────────
    df = data_loader.get(selected_dataset)
    
    if df is None:
        st.error(f"Failed to load dataset: {selected_dataset}")
        return
    
    # Dataset info
    st.markdown(f"**Dataset:** {selected_dataset}")
    st.markdown(f"**Shape:** {df.shape[0]:,} rows × {df.shape[1]} columns")
    
    # ── Column Filters ─────────────────────────────────────────────────────────
    st.subheader("Column Filters")
    
    # Let users select which columns to display
    all_columns = df.columns.tolist()
    default_columns = all_columns[:min(8, len(all_columns))]
    
    displayed_columns = st.multiselect(
        "Select Columns to Display",
        options=all_columns,
        default=default_columns,
        help="Choose which columns to show in the table"
    )
    
    # ── Row Filters ────────────────────────────────────────────────────────────
    st.subheader("Row Filters")
    
    filtered_df = df.copy()
    
    # Season filter
    if 'season' in df.columns:
        seasons = sorted(df['season'].unique())
        selected_seasons = st.multiselect(
            "Seasons",
            options=seasons,
            default=seasons[:min(5, len(seasons))],
            placeholder="All Seasons"
        )
        if selected_seasons:
            filtered_df = filtered_df[filtered_df['season'].isin(selected_seasons)]
    
    # Era filter
    if 'era' in df.columns:
        eras = sorted(df['era'].dropna().unique())
        selected_eras = st.multiselect(
            "Eras",
            options=eras,
            default=list(eras),
            placeholder="All Eras"
        )
        if selected_eras:
            filtered_df = filtered_df[filtered_df['era'].isin(selected_eras)]
    
    # Team filter
    team_cols = [c for c in df.columns if 'team' in c.lower()]
    if team_cols:
        team_col = st.selectbox("Team Column", options=team_cols)
        teams = sorted(df[team_col].dropna().unique())
        selected_teams = st.multiselect(
            "Teams",
            options=teams,
            default=[],
            placeholder="All Teams"
        )
        if selected_teams:
            filtered_df = filtered_df[filtered_df[team_col].isin(selected_teams)]
    
    # Numeric range filters
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    if numeric_cols:
        st.subheader("Numeric Range Filters")
        
        selected_num_cols = st.multiselect(
            "Filter by Numeric Columns",
            options=numeric_cols,
            default=[],
            max_selections=2,
            help="Select up to 2 numeric columns to apply range filters"
        )
        
        for col in selected_num_cols:
            col_min = float(df[col].min())
            col_max = float(df[col].max())
            
            if col_max > col_min:
                filter_range = st.slider(
                    f"{col.replace('_', ' ').title()} Range",
                    min_value=col_min,
                    max_value=col_max,
                    value=(col_min, col_max),
                    step=(col_max - col_min) / 100
                )
                filtered_df = filtered_df[
                    (filtered_df[col] >= filter_range[0]) & 
                    (filtered_df[col] <= filter_range[1])
                ]
    
    # ── Search ─────────────────────────────────────────────────────────────────
    st.subheader("Text Search")
    
    object_cols = df.select_dtypes(include=['object']).columns.tolist()
    if object_cols:
        search_col = st.selectbox("Search in Column", options=['None'] + object_cols)
        if search_col != 'None':
            search_term = st.text_input("Search Term", placeholder="Enter text to filter...")
            if search_term:
                filtered_df = filtered_df[
                    filtered_df[search_col].astype(str).str.contains(
                        search_term, case=False, na=False
                    )
                ]
    
    # ── Display Filtered Data ──────────────────────────────────────────────────
    st.markdown("---")
    st.subheader(f"Filtered Data ({len(filtered_df):,} rows)")
    
    if displayed_columns:
        display_df = filtered_df[displayed_columns]
    else:
        display_df = filtered_df
    
    st.dataframe(
        display_df,
        use_container_width=True,
        height=500,
        hide_index=True
    )
    
    # ── Export ──────────────────────────────────────────────────────────────────
    if export_format != "None":
        st.markdown("---")
        
        if export_format == "CSV":
            csv_data = display_df.to_csv(index=False)
            st.download_button(
                label=f"Download {selected_dataset} as CSV",
                data=csv_data,
                file_name=f"{selected_dataset}_filtered.csv",
                mime="text/csv"
            )
        elif export_format == "Excel":
            from io import BytesIO
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                display_df.to_excel(writer, index=False, sheet_name=selected_dataset[:30])
            
            st.download_button(
                label=f"Download {selected_dataset} as Excel",
                data=buffer.getvalue(),
                file_name=f"{selected_dataset}_filtered.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    # ── Summary Statistics ─────────────────────────────────────────────────────
    with st.expander("View Summary Statistics"):
        if len(filtered_df) > 0:
            st.dataframe(
                filtered_df.describe(include='all').round(2),
                use_container_width=True
            )