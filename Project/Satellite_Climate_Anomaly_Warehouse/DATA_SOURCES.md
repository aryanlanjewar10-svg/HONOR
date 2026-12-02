# Climate data download links

Use these official sources to replace the bundled synthetic demonstration data. The project ZIP contains synthetic sample data so the workflow can run immediately; these links are for real research data.

| What you need | Recommended source | What it provides / notes |
|---|---|---|
| Air temperature, precipitation and atmospheric variables | [Copernicus ERA5 single levels](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | Global hourly reanalysis from 1940 onward. Requires a free CDS account and accepting the dataset licence. Download NetCDF or GRIB; select 2 m temperature and total precipitation for this project. |
| Land-focused temperature / precipitation | [Copernicus ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land) | Higher-resolution land reanalysis; useful for India/regional analysis. Requires CDS account. |
| Satellite + gauge rainfall | [CHIRPS v3 overview and downloads](https://www.chc.ucsb.edu/data/chirps3) · [CHIRPS v3 data directory](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/) | 0.05° gridded rainfall, 1981 to near-present, quasi-global 60°S–60°N. NetCDF/GeoTIFF and other formats are available. |
| ENSO, NAO and other climate indices | [NOAA PSL climate indices](https://psl.noaa.gov/data/climateindices/) | Monthly climate/ocean indices including Niño 3.4/ONI and NAO time series. Check each index's own coverage and definition. |
| NOAA Oceanic Niño Index | [NOAA CPC index data](https://www.cpc.ncep.noaa.gov/data/indices/) | Official ONI / Niño index products. |
| Indian regional rainfall validation | [IMD Data Service Portal](https://imdpune.gov.in/) | India meteorological observations and products; check registration, access conditions and data-use terms. |

## Suggested starter combination for this project

1. **ERA5 monthly data** for 2 m temperature and total precipitation over India.
2. **CHIRPS monthly precipitation** for independent rainfall comparison and drought analysis.
3. **NOAA PSL Niño 3.4 / ONI and NAO indices** for teleconnection analysis.

Keep each source's native units, calendar, spatial resolution and missing-value conventions in its metadata. ERA5 total precipitation is commonly stored in metres of water equivalent; convert to millimetres (multiply by 1000) if the application expects `precipitation_mm`. ERA5 2 m temperature is in Kelvin; convert to Celsius by subtracting 273.15. Do not combine grids until they have been regridded to a documented common grid.

## Downloading ERA5

1. Create/sign in to a free [Copernicus Climate Data Store account](https://cds.climate.copernicus.eu/).
2. Open the [ERA5 single-level dataset](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels).
3. Select variables, date range, geographic area (for India, approximately north 37, west 68, south 6, east 98), time resolution and NetCDF format.
4. Accept the licence and submit the request.
5. For repeated or large downloads, follow the official [CDS API instructions](https://cds.climate.copernicus.eu/how-to-api).

## Downloading CHIRPS

Open the [CHIRPS v3 data directory](https://data.chc.ucsb.edu/products/CHIRPS/v3.0/) and choose the daily or monthly product, then download the required year(s). CHIRPS v3 is the current recommended version; check its documentation before selecting files.
