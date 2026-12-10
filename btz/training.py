"""Fit, evaluate, and save the three-month variance risk premium model."""

import json
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from .model import Fit, fit_predictive, forward_average_returns

MODEL_NAME = "three_month_vrp_ols"
HORIZON_MONTHS = 3
DEFAULT_TRAIN_THROUGH = "2003-12"


def fit_vrp(panel: pd.DataFrame) -> Fit:
    return fit_predictive(
        panel["excess_return"].to_numpy(), panel[["vrp"]].to_numpy(), HORIZON_MONTHS,
    )


def coefficients(fit: Fit) -> dict[str, float]:
    intercept, slope = fit.coefficients
    return {"intercept": float(intercept), "vrp": float(slope)}


def train_model(panel: pd.DataFrame, train_through: str) -> dict:
    cutoff = pd.Period(train_through, freq="M")
    if str(cutoff) != train_through or cutoff not in panel.index:
        raise ValueError("Training cutoff must be a month in the sample, in YYYY-MM format.")

    training = panel.loc[:cutoff]
    # The cutoff is the first forecast origin, with returns starting the next month.
    holdout = panel.loc[cutoff:]
    if len(holdout) <= HORIZON_MONTHS:
        raise ValueError("The cutoff must leave at least three months of holdout returns.")

    evaluation_fit = fit_vrp(training)
    holdout_targets = forward_average_returns(holdout["excess_return"].to_numpy(), HORIZON_MONTHS)
    holdout_vrp = holdout["vrp"].to_numpy()[:len(holdout_targets)]
    intercept, slope = evaluation_fit.coefficients
    forecasts = intercept + slope * holdout_vrp

    training_targets = forward_average_returns(training["excess_return"].to_numpy(), HORIZON_MONTHS)
    benchmark_forecast = training_targets.mean()
    model_mse = np.mean(np.square(holdout_targets - forecasts))
    benchmark_mse = np.mean(np.square(holdout_targets - benchmark_forecast))

    full_fit = fit_vrp(panel)
    return {
        "model": MODEL_NAME,
        "predictor_units": "monthly percent squared",
        "forecast_units": "annualized percentage points of excess return",
        "horizon_months": HORIZON_MONTHS,
        "full_sample_fit": {
            "first_forecast_origin": str(panel.index[0]),
            "last_forecast_origin": str(panel.index[-HORIZON_MONTHS - 1]),
            "last_return_month": str(panel.index[-1]),
            "observations": full_fit.n,
            "coefficients": coefficients(full_fit),
            "adjusted_r2": full_fit.adjusted_r2,
        },
        "holdout_evaluation": {
            "training_first_forecast_origin": str(training.index[0]),
            "training_last_forecast_origin": str(training.index[-HORIZON_MONTHS - 1]),
            "training_last_return_month": str(cutoff),
            "training_observations": evaluation_fit.n,
            "training_coefficients": coefficients(evaluation_fit),
            "first_forecast_origin": str(holdout.index[0]),
            "last_forecast_origin": str(holdout.index[-HORIZON_MONTHS - 1]),
            "first_return_month": str(cutoff + 1),
            "last_return_month": str(holdout.index[-1]),
            "observations": len(holdout_targets),
            "benchmark_forecast": float(benchmark_forecast),
            "rmse": float(np.sqrt(model_mse)),
            "benchmark_rmse": float(np.sqrt(benchmark_mse)),
            "out_of_sample_r2": float(1 - model_mse / benchmark_mse) if benchmark_mse else None,
        },
    }


def save_model(artifact: dict, path: Path) -> None:
    content = json.dumps(artifact, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        pending = Path(directory) / path.name
        pending.write_text(content, encoding="utf-8")
        pending.replace(path)


def predict(path: Path, vrp: float) -> float:
    artifact = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(artifact, dict) or artifact.get("model") != MODEL_NAME:
        raise ValueError(f"Expected a saved {MODEL_NAME} model.")
    try:
        fitted = artifact["full_sample_fit"]["coefficients"]
        intercept, slope = float(fitted["intercept"]), float(fitted["vrp"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("The saved model must contain an intercept and a VRP coefficient.") from error
    forecast = intercept + slope * vrp
    if not isfinite(forecast):
        raise ValueError("The model coefficients and VRP must give a finite forecast.")
    return forecast
