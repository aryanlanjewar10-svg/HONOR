# Satellite Climate Anomaly & Extreme Weather Analysis System

A single integrated Python project for climate-data ingestion, quality checks, temperature and precipitation anomalies, drought indicators, ENSO/NAO analysis, extreme-event detection, forecasting, compressed storage and report generation. The code is organized into reusable modules, but it runs as one continuous workflow. There are no assignment-unit outputs or separate applications.

## Run in VS Code (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use Command Prompt: `.venv\Scripts\activate.bat`. The complete analysis runs in the terminal and saves its results in `outputs/`.

## Processing workflow

The program loads and validates gridded climate observations, calculates monthly temperature and precipitation anomalies, computes a one-month SPI indicator, evaluates seasonal and ENSO/NAO relationships, fits a seasonal precipitation model, calculates spatial statistics, detects hot spells from daily observations, updates a compressed HDF5 warehouse, creates visualizations and prepares Parquet export when PyArrow is installed.

## Main results

- `outputs/climate_analysis_report.csv` — consolidated regional monthly climate report.
- `outputs/climate_analysis_summary.json` — overall processing summary and model metrics.
- `outputs/grid_climate_anomalies.csv` — grid-cell observations and anomaly values.
- `outputs/regional_climate_report.csv` — regional climate indicators including SPI.
- `outputs/climate_warehouse.h5` — compressed HDF5 climate warehouse.
- `outputs/precipitation_forecast.csv` and `outputs/forecast_validation_metrics.csv` — forecast and validation results.
- `outputs/temperature_anomaly_map.png` and `outputs/climate_variable_relationships.png` — generated visualizations.
- Other descriptive CSV/TXT files in `outputs/` contain regression, covariance, heat-spell and extreme-percentile results.

## Real data downloads

See `DATA_SOURCES.md` for official download links and instructions. Recommended sources include [ERA5](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels), [ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land), [CHIRPS v3](https://www.chc.ucsb.edu/data/chirps3), and [NOAA climate indices](https://psl.noaa.gov/data/climateindices/).

The bundled CSVs are synthetic demonstration data so the project runs without registration or large downloads. They are not real satellite observations. Real-data ingestion requires mapping each source's variable names and dimensions to the project schema. ERA5 temperature is Kelvin and precipitation is metres; convert to Celsius and millimetres respectively before analysis.

## Optional scalable processing and deep learning

Install optional packages only when needed: `pip install -r requirements-optional.txt`. PySpark may require Java. The ConvLSTM example is in `src/convlstm_model.py`; the wheel package is in `climate_audit_package/`.

## Scientific limitations

The included data are synthetic. SPI-1 is a teaching-level gamma-fit approximation, not a fully validated operational drought product. The demo heatwave threshold is calculated from the supplied daily series. ENSO/NAO regression measures association, not causation. Formal extreme-weather attribution needs counterfactual climate-model ensembles and uncertainty analysis.
