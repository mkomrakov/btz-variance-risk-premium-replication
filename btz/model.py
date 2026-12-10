"""Estimate the monthly predictive regressions in the paper."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from .data import PREDICTORS

HORIZONS = (1, 3, 6, 9, 12, 15, 18, 24)
SUMMARY_COLUMNS = ("excess_return", *PREDICTORS)
SCALED_CONTROLS = ["log_pe", "log_pd", "default_spread"]
SIMPLE_MODELS = {term: (term,) for term in PREDICTORS}
CONTROL_MODELS = {
    "vrp_pe": ("vrp", "log_pe"),
    "vrp_cay": ("vrp", "cay"),
    "pe_cay": ("log_pe", "cay"),
    "vrp_pe_cay": ("vrp", "log_pe", "cay"),
    "vrp_pe_rates": ("vrp", "log_pe", "term_spread", "relative_rate"),
}
TRADEOFF_MODELS = {
    "rv_vrp": ("rv", "vrp"),
    "rv_vrp_pe": ("rv", "vrp", "log_pe"),
    "rv_vrp_pe_rates": ("rv", "vrp", "log_pe", "term_spread", "relative_rate"),
}
PAPER_TABLE_2 = pd.DataFrame({
    "horizon_months": HORIZONS,
    "paper_intercept": [-0.55, -2.08, 1.12, 3.63, 4.62, 4.84, 5.61, 6.48],
    "paper_vrp_coefficient": [0.39, 0.47, 0.30, 0.17, 0.12, 0.11, 0.06, 0.01],
    "paper_vrp_t": [1.76, 2.86, 2.15, 1.36, 1.00, 0.94, 0.56, 0.11],
    "paper_adj_r2_pct": [1.07, 6.82, 5.42, 2.30, 1.23, 1.00, 0.05, -0.50],
})
PAPER_VARIANCE_MOMENTS = pd.DataFrame({
    "variable": ["vrp", "iv", "rv"],
    "paper_mean": [18.30, 33.23, 14.93],
    "paper_std_dev": [15.13, 23.73, 15.25],
    "paper_skewness": [2.14, 2.02, 2.72],
    "paper_kurtosis": [12.06, 9.11, 12.98],
    "paper_ar1": [0.49, 0.79, 0.70],
})


@dataclass(frozen=True)
class Fit:
    coefficients: np.ndarray
    standard_errors: np.ndarray
    n: int
    r2: float
    adjusted_r2: float

    @property
    def t_statistics(self) -> np.ndarray:
        return self.coefficients / self.standard_errors


def forward_average_returns(monthly_returns: np.ndarray, horizon: int) -> np.ndarray:
    """Average the next h months for each origin with a complete return window."""
    return sliding_window_view(monthly_returns[1:], horizon).mean(axis=-1)


def fit_predictive(monthly_returns: np.ndarray, predictors: np.ndarray, horizon: int) -> Fit:
    """Regress the mean of returns at t+1 through t+h on predictors at t."""
    monthly_returns = np.asarray(monthly_returns, dtype=float)
    predictors = np.asarray(predictors, dtype=float)
    size = len(monthly_returns)
    if monthly_returns.ndim != 1 or predictors.ndim != 2 or len(predictors) != size:
        raise ValueError("Returns and the predictor matrix must contain the same months.")
    if not np.isfinite(monthly_returns).all() or not np.isfinite(predictors).all():
        raise ValueError("Regressions require complete, consecutive observations.")
    parameters = predictors.shape[1] + 1
    observations = size - horizon
    if horizon < 1 or observations <= parameters:
        raise ValueError("The horizon leaves too few observations for this model.")

    design = np.column_stack((np.ones(size), predictors))
    target = forward_average_returns(monthly_returns, horizon)
    sample_design = design[:observations]
    beta, _, rank, _ = np.linalg.lstsq(sample_design, target, rcond=None)
    if rank != parameters:
        raise ValueError("The predictors are collinear.")
    residuals = target - sample_design @ beta
    centered = target - target.mean()
    total_squares = centered @ centered
    if total_squares == 0:
        raise ValueError("The forward return series is constant.")
    residual_share = (residuals @ residuals) / total_squares

    # Hodrick (1992) uses one-month errors under the null and a backward
    # regressor window. Average the window because the dependent return is a mean.
    realized = monthly_returns[1:]
    innovations = realized - realized.mean()
    regressors = sliding_window_view(design[:-1], horizon, axis=0).mean(axis=-1)
    scores = innovations[horizon - 1:, None] * regressors
    inverse_gram = np.linalg.inv(sample_design.T @ sample_design)
    influence = scores @ inverse_gram
    standard_errors = np.sqrt(np.square(influence).sum(axis=0))
    adjusted_r2 = 1 - residual_share * (observations - 1) / (observations - parameters)
    return Fit(beta, standard_errors, observations, 1 - residual_share, adjusted_r2)


def summary_statistics(panel: pd.DataFrame) -> pd.DataFrame:
    series = panel[list(SUMMARY_COLUMNS)]
    centered = series - series.mean()
    variance = centered.pow(2).mean()
    return pd.DataFrame({
        "mean": series.mean(),
        "std_dev": series.std(ddof=1),
        "skewness": centered.pow(3).mean() / variance.pow(1.5),
        "kurtosis": centered.pow(4).mean() / variance.pow(2),
        "ar1": (centered * centered.shift(1)).sum() / centered.pow(2).sum(),
    }).rename_axis("variable").reset_index()


def regression_table(
    panel: pd.DataFrame,
    models: dict[str, tuple[str, ...]],
    horizons: tuple[int, ...],
) -> pd.DataFrame:
    rows = []
    y = panel["excess_return"].to_numpy()
    for horizon in horizons:
        for model, terms in models.items():
            fit = fit_predictive(y, panel[list(terms)].to_numpy(), horizon)
            for i, term in enumerate(("intercept", *terms)):
                rows.append({
                    "horizon_months": horizon,
                    "model": model,
                    "term": term,
                    "coefficient": fit.coefficients[i],
                    "hodrick_se": fit.standard_errors[i],
                    "hodrick_t": fit.t_statistics[i],
                    "n": fit.n,
                    "r2_pct": 100 * fit.r2,
                    "adj_r2_pct": 100 * fit.adjusted_r2,
                })
    return pd.DataFrame(rows)


def compare_table_2(table: pd.DataFrame) -> pd.DataFrame:
    slopes = table.loc[table["term"].eq("vrp"), [
        "horizon_months", "n", "coefficient", "hodrick_t", "adj_r2_pct",
    ]].rename(columns={"coefficient": "vrp_coefficient", "hodrick_t": "vrp_t"})
    intercepts = table.loc[table["term"].eq("intercept"), ["horizon_months", "coefficient"]]
    intercepts = intercepts.rename(columns={"coefficient": "intercept"})
    return slopes.merge(intercepts, on="horizon_months").merge(PAPER_TABLE_2, on="horizon_months")


def estimate(panel: pd.DataFrame) -> dict[str, pd.DataFrame]:
    summary = summary_statistics(panel)
    correlation = panel[list(SUMMARY_COLUMNS)].corr().rename_axis("variable").reset_index()
    variance_check = summary.merge(PAPER_VARIANCE_MOMENTS, on="variable")
    scaled = panel.copy()
    scaled[SCALED_CONTROLS] *= 12
    table_2 = regression_table(panel, {"vrp": ("vrp",)}, HORIZONS)
    robustness_panel = panel.assign(volatility_spread=np.sqrt(panel["iv"]) - np.sqrt(panel["rv"]))
    robustness_models = {"volatility_spread": ("volatility_spread",)}
    if "daily_rv" in panel:
        robustness_panel["vrp_daily_rv"] = panel["iv"] - panel["daily_rv"]
        robustness_models["vrp_daily_rv"] = ("vrp_daily_rv",)
    return {
        "table_1_summary": summary,
        "table_1_correlation": correlation,
        "table_1_variance_check": variance_check,
        "table_2_vrp": table_2,
        "table_2_comparison": compare_table_2(table_2),
        "table_3_monthly": regression_table(scaled, SIMPLE_MODELS | CONTROL_MODELS, (1,)),
        "table_4_quarterly": regression_table(scaled, SIMPLE_MODELS | CONTROL_MODELS, (3,)),
        "table_5_annual": regression_table(scaled, SIMPLE_MODELS | CONTROL_MODELS, (12,)),
        "table_6_tradeoff": regression_table(scaled, TRADEOFF_MODELS, (1, 3, 12)),
        "robustness": regression_table(robustness_panel, robustness_models, (3,)),
        "figure_3_horizons": regression_table(panel, {"vrp": ("vrp",)}, tuple(range(1, 25))),
    }
