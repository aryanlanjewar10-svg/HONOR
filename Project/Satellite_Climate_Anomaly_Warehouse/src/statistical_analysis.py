
"""Seasonal regression and precipitation forecasting."""
from pathlib import Path
import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm

from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def run_statistical_analysis(regional_csv, output_dir="outputs"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(regional_csv, parse_dates=["date"])

    d = (
        df[df.region == df.region.iloc[0]]
        .sort_values("date")
        .copy()
    )

    m = d.date.dt.month
    d["sin12"] = np.sin(2 * np.pi * m / 12)
    d["cos12"] = np.cos(2 * np.pi * m / 12)

    # Use ENSO/NAO only if the input actually contains both.
    if {"enso", "nao"}.issubset(d.columns):
        formula = (
            "temperature_anomaly_c ~ sin12 + cos12 + enso * nao"
        )
        regression_note = "ENSO and NAO included."
    else:
        formula = "temperature_anomaly_c ~ sin12 + cos12"
        regression_note = (
            "ENSO/NAO regression skipped: those indices "
            "are not present in the ERA5 input."
        )

    y, X = patsy.dmatrices(
        formula, d, return_type="dataframe"
    )

    ols = sm.OLS(y, X).fit()
    (out / "seasonal_teleconnection_regression.txt").write_text(
        regression_note + "\n\n" + ols.summary().as_text(),
        encoding="utf-8"
    )

    n = len(d)
    rho = 0.35
    idx = np.arange(n)
    sigma = rho ** np.abs(idx[:, None] - idx[None, :])

    gls = sm.GLS(y, X, sigma=sigma).fit()
    (out / "spatial_correlation_regression.txt").write_text(
        gls.summary().as_text(),
        encoding="utf-8"
    )

    split = int(0.8 * len(d))
    train = d.precipitation_mm.iloc[:split].astype(float)
    test = d.precipitation_mm.iloc[split:].astype(float)

    fit = SARIMAX(
        train,
        order=(1, 0, 1),
        seasonal_order=(1, 0, 1, 12),
        enforce_stationarity=False,
        enforce_invertibility=False
    ).fit(disp=False, maxiter=100)

    pred = fit.get_forecast(
        steps=len(test)
    ).predicted_mean

    metrics = {
        "region": d.region.iloc[0],
        "MAE": mean_absolute_error(test, pred),
        "RMSE": mean_squared_error(test, pred) ** 0.5,
        "R2": r2_score(test, pred)
    }

    pd.DataFrame({
        "date": d.date.iloc[split:].to_numpy(),
        "actual": test.to_numpy(),
        "predicted": np.asarray(pred)
    }).to_csv(out / "precipitation_forecast.csv", index=False)

    pd.DataFrame([metrics]).to_csv(
        out / "forecast_validation_metrics.csv",
        index=False
    )

    return metrics
