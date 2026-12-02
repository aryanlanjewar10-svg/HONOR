"""Generate deterministic synthetic climate data for a runnable demonstration."""
from pathlib import Path
import math, random
import pandas as pd

def generate_sample_data(output_dir="data/raw"):
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    random.seed(41)
    regions = {
        "Central_India": [(20.,77.),(20.,78.),(21.,77.),(21.,78.)],
        "Western_India": [(19.,72.),(19.,73.),(20.,72.),(20.,73.)]
    }
    rows=[]; indices=[]
    for year in range(2000,2020):
        for month in range(1,13):
            t=(year-2000)*12+month
            enso=math.sin(2*math.pi*t/48)+random.gauss(0,.15)
            nao=math.cos(2*math.pi*t/60)+random.gauss(0,.15)
            indices.append(dict(date=f"{year}-{month:02d}-01",enso=enso,nao=nao))
            st=26+7*math.sin(2*math.pi*(month-4)/12)
            sr=max(2,115*math.exp(-.5*((month-7)/1.7)**2))
            for ri,(region,coords) in enumerate(regions.items()):
                for ci,(lat,lon) in enumerate(coords):
                    temp=st+.025*(year-2000)+ri*.8+ci*.15+.7*enso-.25*nao+random.gauss(0,1)
                    rain=max(0,sr*(.90 if ri==0 else 1.10)*(1+.12*math.sin((year-2000)*.8))-8*enso+4*nao+random.gauss(0,10))
                    if (year+month+ci)%37==0: rain*=.12
                    rows.append(dict(date=f"{year}-{month:02d}-01",region=region,lat=lat,lon=lon,
                        temperature_c=round(temp,3),precipitation_mm=round(rain,3),
                        enso=round(enso,4),nao=round(nao,4)))
    pd.DataFrame(rows).to_csv(out/"sample_climate.csv",index=False)
    pd.DataFrame(indices).to_csv(out/"climate_indices.csv",index=False)
    daily=[]
    for day in pd.date_range("2019-01-01","2020-12-31",freq="D"):
        seasonal=31+7*math.sin(2*math.pi*(day.dayofyear-100)/365.25)
        daily.append(dict(date=day,region="Central_India",
                          temperature_c=round(seasonal+random.gauss(0,2),2)))
    pd.DataFrame(daily).to_csv(out/"sample_daily_temperature.csv",index=False)
    return out/"sample_climate.csv"
