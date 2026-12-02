
"""Convert official ERA5 NetCDF files into the project's CSV format."""

from pathlib import Path
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "raw" / "official_era5"

TEMPERATURE_FILE = DATA_DIR / "data_stream-moda_stepType-avgua.nc"
PRECIPITATION_FILE = DATA_DIR / "data_stream-moda_stepType-avgad.nc"

OUTPUT_FILE = DATA_DIR / "era5_nagpur_monthly.csv"


def standardize_columns(df):
    df = df.rename(columns={
        "valid_time": "date",
        "time": "date",
        "latitude": "lat",
        "longitude": "lon",
    })

    required = {"date", "lat", "lon"}
    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["date"] = pd.to_datetime(df["date"])

    return df


def convert_era5():

    if not TEMPERATURE_FILE.exists():
        raise FileNotFoundError(TEMPERATURE_FILE)

    if not PRECIPITATION_FILE.exists():
        raise FileNotFoundError(PRECIPITATION_FILE)

    print("Reading ERA5 temperature data...")

    with xr.open_dataset(TEMPERATURE_FILE) as ds:
        temperature = (
            ds["t2m"]
            .to_dataframe(name="temperature_k")
            .reset_index()
        )

    print("Reading ERA5 precipitation data...")

    with xr.open_dataset(PRECIPITATION_FILE) as ds:
        precipitation = (
            ds["tp"]
            .to_dataframe(name="precipitation_m")
            .reset_index()
        )

    temperature = standardize_columns(temperature)
    precipitation = standardize_columns(precipitation)

    # Match records by calendar month instead of exact timestamp.
    for df in (temperature, precipitation):
        df["year_month"] = df["date"].dt.to_period("M")

    print("Combining temperature and precipitation...")

    data = pd.merge(
        temperature[[
            "year_month", "lat", "lon", "temperature_k"
        ]],
        precipitation[[
            "year_month", "lat", "lon", "precipitation_m"
        ]],
        on=["year_month", "lat", "lon"],
        how="inner",
        validate="one_to_one"
    )

    if data.empty:
        raise ValueError(
            "No matching months and coordinates found. "
            "Check the downloaded files."
        )

    # Convert Kelvin to Celsius.
    data["temperature_c"] = data["temperature_k"] - 273.15

    # Convert precipitation metres to millimetres.
    days_in_month = data["year_month"].dt.days_in_month

    data["precipitation_mm"] = (data["precipitation_m"] * 1000 * days_in_month)

    # Assign the first day of each month as its date label.
    data["date"] = data["year_month"].dt.to_timestamp()

    # Label the study region.
    data["region"] = "Nagpur_Region"

    final_data = data[[
        "date",
        "region",
        "lat",
        "lon",
        "temperature_c",
        "precipitation_mm"
    ]].copy()

    final_data["temperature_c"] = final_data["temperature_c"].round(3)
    final_data["precipitation_mm"] = final_data["precipitation_mm"].round(3)

    final_data.to_csv(OUTPUT_FILE, index=False)

    print("\nERA5 conversion completed successfully!")
    print(f"Records created: {len(final_data):,}")
    print(f"Output: {OUTPUT_FILE}")
    print("\nFirst five records:")
    print(final_data.head())


if __name__ == "__main__":
    convert_era5()
