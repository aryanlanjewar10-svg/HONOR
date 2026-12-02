"""Parquet export and reusable climate-audit package build instructions."""
from pathlib import Path
import pandas as pd

def export_parquet(regional_csv,output_dir="data/parquet"):
    df=pd.read_csv(regional_csv,parse_dates=["date"])
    df["year"]=df.date.dt.year; df["decade"]=(df.year//10)*10
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    try:
        df.to_parquet(out,index=False,partition_cols=["decade","region"])
        return True,str(out)
    except ImportError:
        return False,"Parquet engine missing. Install it with: python -m pip install pyarrow"

def package_instructions(output_dir="outputs"):
    Path(output_dir).mkdir(parents=True,exist_ok=True)
    Path(output_dir,"package_build_instructions.txt").write_text(
        "Build the climate-audit wheel:\n"
        "  python -m pip install build\n"
        "  cd climate_audit_package\n"
        "  python -m build --wheel\n",encoding="utf-8")
