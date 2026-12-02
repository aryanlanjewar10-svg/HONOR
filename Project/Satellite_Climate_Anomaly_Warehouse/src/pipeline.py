
"""Integrated climate intelligence processing workflow."""
from pathlib import Path
import json

from src.ingestion import ClimateIngestor
from src.statistical_analysis import run_statistical_analysis
from src.spatial_analysis import run_spatial_analysis
from src.warehouse import update_warehouse
from src.data_export import export_parquet, package_instructions


def run_all():
    root = Path(__file__).resolve().parents[1]
    raw = root / "data" / "raw"
    out = root / "outputs"

    # Use official ERA5 monthly data.
    climate = raw / "official_era5" / "era5_nagpur_monthly.csv"

    out.mkdir(parents=True, exist_ok=True)

    # Do not silently generate synthetic data.
    if not climate.exists():
        raise FileNotFoundError(
            f"Official ERA5 data not found: {climate}\n"
            "Run convert_era5.py first."
        )

    print("\nSATELLITE CLIMATE ANOMALY & EXTREME WEATHER ANALYSIS")
    print("=" * 58)
    print("Data source: ERA5 monthly data, Nagpur region, 2000–2019")

    print("\nLoading, validating and preparing climate observations...")
    ing = ClimateIngestor(climate)
    ing.load_data()
    ing.validate_coordinates()
    ing.create_multiindex()
    ing.calculate_anomalies()

    regional = ing.calculate_regional_indicators()
    ing.save(out)

    print(
        f"      Processed {len(ing.data):,} grid-time records "
        f"across {ing.data.region.nunique()} regions."
    )

    print("\nAnalyzing seasonal patterns and precipitation...")
    metrics = run_statistical_analysis(
        out / "regional_climate_report.csv", out
    )
    print(f"      Forecast validation RMSE: {metrics['RMSE']:.3f}")
    print(f"      Forecast validation MAE: {metrics['MAE']:.3f}")

    print("\nComputing spatial statistics...")
    # Monthly observations cannot establish daily hot spells.
    run_spatial_analysis(
        out / "grid_climate_anomalies.csv",
        None,
        out
    )
    print("      Spatial analysis completed.")
    print("      Daily hot-spell detection skipped: daily ERA5 data not supplied.")

    print("\nUpdating the climate warehouse...")
    h5 = update_warehouse(out / "grid_climate_anomalies.csv", out)
    print(f"      Warehouse updated: {h5.name}")

    print("\nPreparing data exports...")
    ok, msg = export_parquet(
        out / "regional_climate_report.csv",
        root / "data" / "parquet"
    )
    package_instructions(out)

    report = regional.reset_index().copy()
    report.to_csv(out / "climate_analysis_report.csv", index=False)

    summary = {
        "status": "complete",
        "data_source": "ERA5",
        "regions": int(ing.data.region.nunique()),
        "grid_time_records": int(len(ing.data)),
        "regional_months": int(len(regional)),
        "forecast_rmse": float(metrics["RMSE"]),
        "forecast_mae": float(metrics["MAE"]),
        "hot_spell_analysis": "skipped_no_daily_data",
        "warehouse": "climate_warehouse.h5",
        "parquet_exported": bool(ok),
        "parquet_message": msg
    }

    (out / "climate_analysis_summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print("\nANALYSIS COMPLETED SUCCESSFULLY")
    print("Reports and warehouse are saved in the outputs folder.")

    return summary
