"""Climate data ingestion, coordinate checks, MultiIndex, anomalies and SPI."""
from pathlib import Path
import numpy as np, pandas as pd, xarray as xr
from scipy.stats import gamma, norm

class CoordinateProjectionError(ValueError):
    """Invalid or missing geographic latitude/longitude coordinates."""

class ClimateIngestor:
    REQUIRED={"date","lat","lon","temperature_c","precipitation_mm"}
    def __init__(self,filepath,baseline_start="2000-01-01",baseline_end="2019-12-31"):
        self.filepath=Path(filepath); self.baseline_start=pd.Timestamp(baseline_start)
        self.baseline_end=pd.Timestamp(baseline_end); self.data=None
        self.indexed_data=None; self.regional_data=None

    def load_data(self):
        if not self.filepath.exists(): raise FileNotFoundError(self.filepath)
        if self.filepath.suffix.lower()==".csv": df=pd.read_csv(self.filepath)
        elif self.filepath.suffix.lower() in {".nc",".netcdf"}:
            with xr.open_dataset(self.filepath) as ds:
                rename={}
                for old,new in [("time","date"),("latitude","lat"),("longitude","lon")]:
                    if old in ds.coords and new not in ds.coords: rename[old]=new
                ds=ds.rename(rename)
                needed={"temperature_c","precipitation_mm"}
                if needed-set(ds.data_vars): raise ValueError(f"NetCDF needs variables {sorted(needed)}")
                df=ds.to_dataframe().reset_index()
        else: raise ValueError("Use .csv, .nc or .netcdf")
        if "time" in df and "date" not in df: df=df.rename(columns={"time":"date"})
        if "region" not in df: df["region"]="Global"
        self.data=df; return df

    def validate_coordinates(self):
        if self.data is None: raise RuntimeError("Call load_data() first.")
        missing=self.REQUIRED-set(self.data.columns)
        if missing & {"lat","lon"}: raise CoordinateProjectionError(f"Missing coordinates: {sorted(missing)}")
        if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
        self.data["date"]=pd.to_datetime(self.data["date"],errors="coerce")
        if self.data.date.isna().any(): raise ValueError("Invalid date values.")
        for c in ["lat","lon","temperature_c","precipitation_mm"]:
            self.data[c]=pd.to_numeric(self.data[c],errors="coerce")
        if self.data[["lat","lon"]].isna().any().any(): raise CoordinateProjectionError("Coordinates are missing/non-numeric.")
        if not self.data.lat.between(-90,90).all(): raise CoordinateProjectionError("Latitude must be between -90 and +90.")
        if not self.data.lon.between(-180,360).all(): raise CoordinateProjectionError("Longitude must be between -180 and 360.")
        if self.data[["temperature_c","precipitation_mm"]].isna().any().any(): raise ValueError("Invalid climate measurements.")
        if (self.data.precipitation_mm<0).any(): raise ValueError("Precipitation cannot be negative.")
        return True

    def create_multiindex(self):
        self.indexed_data=self.data.set_index(["region","date","lat","lon"]).sort_index()
        return self.indexed_data

    def calculate_anomalies(self):
        df=self.data.copy(); df["month"]=df.date.dt.month
        base=df[df.date.between(self.baseline_start,self.baseline_end)]
        if base.empty: raise ValueError("No records in baseline period.")
        keys=["region","lat","lon","month"]
        normals=base.groupby(keys)[["temperature_c","precipitation_mm"]].mean().rename(
            columns={"temperature_c":"temperature_normal_c","precipitation_mm":"precipitation_normal_mm"}).reset_index()
        df=df.merge(normals,on=keys,how="left")
        df["temperature_anomaly_c"]=df.temperature_c-df.temperature_normal_c
        df["precipitation_anomaly_mm"]=df.precipitation_mm-df.precipitation_normal_mm
        self.data=df.drop(columns="month")
        self.indexed_data=self.data.set_index(["region","date","lat","lon"]).sort_index()
        return self.indexed_data

    @staticmethod
    def _spi(series):
        values=series.to_numpy(float); dates=series.index; result=np.full(len(values),np.nan)
        for month in range(1,13):
            pos=np.array([i for i,d in enumerate(dates) if d.month==month])
            if len(pos)<5: continue
            sample=values[pos]; positive=sample[sample>0]
            if len(positive)<3: continue
            try:
                shape,_,scale=gamma.fit(positive,floc=0); p0=np.mean(sample==0)
                p=p0+(1-p0)*gamma.cdf(sample,shape,loc=0,scale=scale)
                result[pos]=norm.ppf(np.clip(p,1e-6,1-1e-6))
            except (ValueError,FloatingPointError): pass
        return pd.Series(result,index=dates)

    def calculate_regional_indicators(self):
        if self.data is None or "temperature_anomaly_c" not in self.data:
            raise RuntimeError("Run calculate_anomalies() first.")
        agg={"temperature_c":("temperature_c","mean"),
             "temperature_anomaly_c":("temperature_anomaly_c","mean"),
             "precipitation_mm":("precipitation_mm","mean"),
             "precipitation_anomaly_mm":("precipitation_anomaly_mm","mean")}
        if "enso" in self.data: agg["enso"]=("enso","mean")
        if "nao" in self.data: agg["nao"]=("nao","mean")
        regional=self.data.groupby(["region","date"],as_index=False).agg(**agg)
        regional["spi_1_month"]=np.nan
        for region in regional.region.unique():
            mask=regional.region==region
            s=regional.loc[mask].set_index("date").precipitation_mm.sort_index()
            regional.loc[mask,"spi_1_month"]=self._spi(s).to_numpy()
        self.regional_data=regional.set_index(["region","date"]).sort_index()
        return self.regional_data

    def save(self,output_dir="outputs"):
        out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
        if self.indexed_data is not None: self.indexed_data.to_csv(out/"grid_climate_anomalies.csv")
        if self.regional_data is not None: self.regional_data.to_csv(out/"regional_climate_report.csv")
