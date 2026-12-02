"""Chunked HDF5 storage, parallel percentile scanning and visualizations."""
from pathlib import Path
import numpy as np, pandas as pd, h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
try:
    from numba import njit,prange
except ImportError:
    prange=range
    def njit(*args,**kwargs):
        def deco(fn): return fn
        return deco

@njit(parallel=True)
def percentile_scan(values,percentile=95.0):
    nt,nc=values.shape; thresholds=np.empty(nc); counts=np.zeros(nc,dtype=np.int64)
    for j in prange(nc):
        col=np.sort(values[:,j].copy())
        threshold=col[int((percentile/100.0)*(nt-1))]
        thresholds[j]=threshold; count=0
        for i in range(nt):
            if values[i,j]>threshold: count+=1
        counts[j]=count
    return thresholds,counts

def create_hdf5(grid_csv,path):
    df=pd.read_csv(grid_csv,parse_dates=["date"]); path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    variables=["temperature_c","precipitation_mm","temperature_anomaly_c","precipitation_anomaly_mm"]
    with h5py.File(path,"w") as h5:
        h5.attrs["description"]="ERA5 monthly climate data; Nagpur region; 2000-2019"
        for variable in variables:
            for (decade,region),part in df.assign(decade=(df.date.dt.year//10)*10).groupby(["decade","region"]):
                g=h5.require_group(f"{variable}/{decade}s/{region}")
                g.create_dataset("values",data=part[variable].to_numpy("float32"),chunks=True,compression="gzip",compression_opts=4)
                g.create_dataset("date",data=part.date.astype(str).to_numpy(dtype="S10"))
                g.create_dataset("lat",data=part.lat.to_numpy("float32"))
                g.create_dataset("lon",data=part.lon.to_numpy("float32"))
    return path

def update_warehouse(grid_csv,output_dir="outputs"):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    h5=create_hdf5(grid_csv,out/"climate_warehouse.h5")
    df=pd.read_csv(grid_csv,parse_dates=["date"])
    wide=df.pivot_table(index="date",columns=["region","lat","lon"],values="temperature_anomaly_c")
    thresholds,counts=percentile_scan(wide.to_numpy(float),95.0)
    pd.DataFrame({"grid_cell":[str(x) for x in wide.columns],"p95_threshold_c":thresholds,
                  "exceedance_count":counts}).to_csv(out/"extreme_percentile_analysis.csv",index=False)
    means=df.groupby(["lat","lon"],as_index=False).temperature_anomaly_c.mean()
    fig,ax=plt.subplots(figsize=(8,5))
    sc=ax.scatter(means.lon,means.lat,c=means.temperature_anomaly_c,s=180,cmap="coolwarm",edgecolor="black")
    ax.set(title="Mean temperature anomaly by grid cell",xlabel="Longitude",ylabel="Latitude")
    fig.colorbar(sc,ax=ax,label="Temperature anomaly (°C)"); fig.tight_layout()
    fig.savefig(out/"temperature_anomaly_map.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,5))
    ax.scatter(df.temperature_anomaly_c,df.precipitation_anomaly_mm,alpha=.35)
    ax.set(title="Temperature vs precipitation anomalies",xlabel="Temperature anomaly (°C)",ylabel="Precipitation anomaly (mm)")
    ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(out/"climate_variable_relationships.png",dpi=160); plt.close(fig)
    return h5
