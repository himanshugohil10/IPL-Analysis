# utils/data_loader.py

"""
Centralized data loading with caching for all analytical datasets.
"""

import pandas as pd
from pathlib import Path
import streamlit as st
from typing import Dict, Optional, List
import logging

log = logging.getLogger(__name__)


class DataLoader:
    """Handles loading and caching of all analytical datasets."""
    
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self._datasets: Dict[str, pd.DataFrame] = {}
        self._available_datasets: List[str] = []
        
    def discover_datasets(self) -> List[str]:
        """Discover available CSV files in the data directory."""
        if self.data_dir.exists():
            return sorted([
                f.stem for f in self.data_dir.glob("*.csv")
            ])
        return []
    
    @st.cache_data(ttl=3600)
    def load_dataset(_self, dataset_name: str) -> Optional[pd.DataFrame]:
        """Load a specific dataset with caching."""
        filepath = _self.data_dir / f"{dataset_name}.csv"
        
        if not filepath.exists():
            log.warning(f"Dataset not found: {filepath}")
            return None
        
        try:
            df = pd.read_csv(filepath, low_memory=False)
            
            # Convert date columns if present
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
            
            # Ensure season is string
            if 'season' in df.columns:
                df['season'] = df['season'].astype(str).str.strip()
            
            # Convert era to categorical with proper ordering
            if 'era' in df.columns:
                era_order = [
                    "Classical IPL", "Analytical IPL", 
                    "Intent Revolution", "Hyper Aggression"
                ]
                df['era'] = pd.Categorical(
                    df['era'], 
                    categories=era_order, 
                    ordered=True
                )
            
            _self._datasets[dataset_name] = df
            return df
            
        except Exception as e:
            log.error(f"Error loading {dataset_name}: {e}")
            st.error(f"Failed to load {dataset_name}: {e}")
            return None
    
    def load_all(self) -> Dict[str, pd.DataFrame]:
        """Load all available datasets."""
        available = self.discover_datasets()
        for name in available:
            self.load_dataset(name)
        return self._datasets
    
    def get(self, name: str) -> Optional[pd.DataFrame]:
        """Get a loaded dataset by name."""
        if name in self._datasets:
            return self._datasets[name]
        return self.load_dataset(name)
    
    @property
    def available_datasets(self) -> List[str]:
        return self.discover_datasets()