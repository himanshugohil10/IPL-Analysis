# IPL Analysis Dashboard

Streamlit dashboard for exploring how IPL batting and scoring patterns evolved from 2008 to 2025, with a strong focus on post-2022 scoring inflation and the Impact Player era.

## What this project includes

- Interactive Streamlit app in `app.py`
- Page-level analysis modules in `views/`
- Reusable Plotly chart builders in `charts/`
- Styling, data loading, and helper utilities in `utils/` and `config/`
- Raw match JSON files in `Dataset/`
- Processed match-level tables in `processed/`
- Aggregated analysis datasets in `data/analysis_outputs/`
- Exploration notebook: `csv_generation.ipynb`
- Exploration notebook: `ipl_analysis.ipynb`

## Main dashboard sections

- `Overview`: high-level scoring inflation summary
- `Scoring Evolution`: average score, run rate, percentiles, and distribution trends
- `Era Analysis`: comparison across Classical IPL, Analytical IPL, Intent Revolution, and Hyper Aggression
- `Phase Analysis`: powerplay, middle overs, and death overs trends
- `Team Evolution`: franchise-wise scoring and aggression changes over time
- `Venue Analysis`: venue scoring environments and inflation patterns
- `Chase Analysis`: chasing dynamics and target-pressure trends
- `Impact Player Era`: pre-vs-post 2023 rule-change analysis
- `Data Explorer`: direct dataset inspection

## Project structure

```text
IPL-Analysis/
|-- app.py
|-- requirements.txt
|-- charts/
|-- components/
|-- config/
|-- data/
|   `-- analysis_outputs/
|-- Dataset/
|-- processed/
|-- utils/
|-- views/
|-- csv_generation.ipynb
`-- ipl_analysis.ipynb
```

## Installation

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the app

```bash
streamlit run app.py
```

The app expects the analysis CSVs inside `data/analysis_outputs/`. Those files are loaded through `utils/data_loader.py`.

## Core dependencies

- `streamlit`
- `pandas`
- `numpy`
- `plotly`
- `scipy`
- `openpyxl`

## Data layout

### Raw source data

- `Dataset/`: ball-by-ball and match JSON source files
- `extras/ipl_json.zip`: archived raw data bundle

### Processed data

- `processed/matches.csv`
- `processed/deliveries.csv`

### Analysis-ready summary data

Stored under `data/analysis_outputs/`, including:

- `season_summary.csv`
- `era_summary.csv`
- `phase_summary.csv`
- `team_season_summary.csv`
- `team_phase_summary.csv`
- `venue_summary.csv`
- `venue_season_summary.csv`
- `venue_inflation.csv`
- `impact_player_era_summary.csv`
- `impact_phase_comparison.csv`
- `scoring_distribution.csv`
- `chase_summary.csv`

## Notes

- The dashboard is modular: each page is rendered from its own file in `views/`.
- Plot generation is separated into reusable functions under `charts/`.
- Several large derived `.parquet` files and local cache artifacts are ignored in `.gitignore`, while the CSV analysis outputs remain available for app usage.

## Future improvements

- Add a reproducible data pipeline script for rebuilding `data/analysis_outputs/`
- Add automated tests for chart and data assumptions
- Add screenshots and deployment instructions
