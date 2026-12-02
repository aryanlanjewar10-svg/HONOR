def validate_climate_frame(frame):
    required={"date","region","lat","lon","temperature_c","precipitation_mm"}
    missing=required-set(frame.columns)
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    if not frame["lat"].between(-90,90).all(): raise ValueError("Latitude outside [-90,90].")
    if not frame["lon"].between(-180,360).all(): raise ValueError("Longitude outside [-180,360].")
    if (frame["precipitation_mm"]<0).any(): raise ValueError("Negative precipitation.")
    return True

def summarize_by_region(frame):
    return frame.groupby("region").agg(
        mean_temperature_c=("temperature_c","mean"),
        mean_precipitation_mm=("precipitation_mm","mean")).reset_index()
