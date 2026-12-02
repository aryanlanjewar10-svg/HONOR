"""Spherical grid areas, covariance and Numba extreme-heat spell detection."""
from pathlib import Path
import numpy as np, pandas as pd
try:
    from numba import njit
except ImportError:
    def njit(*args,**kwargs):
        def deco(fn): return fn
        return deco

R=6371000.0
def grid_cell_area_km2(latitudes,longitudes):
    lat=np.asarray(latitudes,float); lon=np.asarray(longitudes,float)
    if len(lat)<2 or len(lon)<2: raise ValueError("Need at least two latitudes and longitudes.")
    le=np.empty(len(lat)+1); oe=np.empty(len(lon)+1)
    le[1:-1]=(lat[:-1]+lat[1:])/2; oe[1:-1]=(lon[:-1]+lon[1:])/2
    le[0]=max(-90,lat[0]-(lat[1]-lat[0])/2); le[-1]=min(90,lat[-1]+(lat[-1]-lat[-2])/2)
    oe[0]=lon[0]-(lon[1]-lon[0])/2; oe[-1]=lon[-1]+(lon[-1]-lon[-2])/2
    a=np.zeros((len(lat),len(lon)))
    for i in range(len(lat)):
        p1,p2=np.radians(le[i:i+2])
        for j in range(len(lon)):
            q1,q2=np.radians(oe[j:j+2])
            a[i,j]=R**2*abs(q2-q1)*abs(np.sin(p2)-np.sin(p1))/1e6
    return a

@njit
def heatwave_spells_numba(temperatures,threshold):
    lengths=[]; current=0
    for value in temperatures:
        if value>threshold: current+=1
        elif current>0: lengths.append(current); current=0
    if current>0: lengths.append(current)
    return lengths


def run_spatial_analysis(grid_csv, daily_csv=None, output_dir="outputs"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    grid = pd.read_csv(grid_csv)
    coords = grid[["lat", "lon"]].drop_duplicates()

    lats = np.sort(coords.lat.unique())
    lons = np.sort(coords.lon.unique())

    if len(lats) > 1 and len(lons) > 1:
        pd.DataFrame(
            grid_cell_area_km2(lats, lons),
            index=lats,
            columns=lons
        ).to_csv(out / "grid_cell_area_km2.csv")

    regional = pd.read_csv(
        out / "regional_climate_report.csv"
    )

    regional.pivot(
        index="date",
        columns="region",
        values="temperature_anomaly_c"
    ).cov().to_csv(
        out / "temperature_anomaly_covariance.csv"
    )

    regional.pivot(
        index="date",
        columns="region",
        values="precipitation_anomaly_mm"
    ).cov().to_csv(
        out / "precipitation_anomaly_covariance.csv"
    )

    if daily_csv is None:
        (out / "extreme_heat_analysis.txt").write_text(
            "Daily hot-spell analysis skipped.\n"
            "Monthly ERA5 observations cannot establish "
            "daily heat-spell duration.\n",
            encoding="utf-8"
        )
        return None, []

    daily = pd.read_csv(daily_csv, parse_dates=["date"])
    threshold = daily.temperature_c.quantile(0.90)

    spells = heatwave_spells_numba(
        daily.temperature_c.to_numpy(),
        float(threshold)
    )

    pd.DataFrame({
        "spell_number": range(1, len(spells) + 1),
        "duration_days": np.asarray(spells, dtype=int)
    }).to_csv(
        out / "extreme_heat_spell_durations.csv",
        index=False
    )

    (out / "extreme_heat_analysis.txt").write_text(
        f"Daily 90th percentile threshold: {threshold:.2f} C\n"
        f"Hot spells: {len(spells)}\n",
        encoding="utf-8"
    )

    return threshold, spells

