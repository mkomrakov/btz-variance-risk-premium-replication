import os
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from btz.data import SAMPLE, SOURCES, build_panel, validate_panel
from btz.model import estimate, fit_predictive


class PredictiveRegressionTest(unittest.TestCase):
    def test_alignment_and_hodrick_covariance(self):
        returns = np.array([14, 1, 5, 2, 4, -1, 3, 5], dtype=float)
        predictors = np.array([2, 1, 3, 0, 4, 2, 1, 0], dtype=float)
        horizon = 3
        fit = fit_predictive(returns, predictors[:, None], horizon)

        n = len(returns) - horizon
        y = np.array([sum(returns[t + 1:t + 1 + horizon]) / horizon for t in range(n)])
        x = predictors[:n]
        slope = np.sum((x - x.mean()) * (y - y.mean())) / np.sum((x - x.mean()) ** 2)
        np.testing.assert_allclose(fit.coefficients, [y.mean() - slope * x.mean(), slope])
        self.assertEqual(fit.n, n)

        design = np.array([[1.0, value] for value in predictors])
        meat = np.zeros((2, 2))
        for t in range(horizon - 1, len(returns) - 1):
            lagged = sum(design[t - j] for j in range(horizon)) / horizon
            shock = returns[t + 1] - np.mean(returns[1:])
            moment = lagged * shock
            meat += np.outer(moment, moment)
        bread = np.linalg.inv(design[:n].T @ design[:n])
        np.testing.assert_allclose(fit.standard_errors, np.sqrt(np.diag(bread @ meat @ bread)))

    def test_fit_rejects_missing_returns(self):
        returns = np.arange(10.0)
        returns[3] = np.nan
        with self.assertRaisesRegex(ValueError, "complete"):
            fit_predictive(returns, np.arange(10.0)[:, None], 3)

    def test_panel_rejects_a_gap(self):
        columns = ["excess_return", "vrp", "iv", "rv", "log_pe", "log_pd",
                   "default_spread", "term_spread", "relative_rate", "cay"]
        panel = pd.DataFrame(0.0, index=SAMPLE.delete(5), columns=columns)
        with self.assertRaisesRegex(ValueError, "one row per month"):
            validate_panel(panel)


class SourceDataTest(unittest.TestCase):
    def test_federal_reserve_series_and_quarterly_regression(self):
        folder = Path(os.environ.get("BTZ_DATA_DIR", "data/raw"))
        if not all((folder / name).is_file() for name in SOURCES):
            self.skipTest("Run task data to test the original input files.")
        panel = build_panel(folder, "total")
        tables = estimate(panel)
        check = tables["table_1_variance_check"]
        for statistic in ("mean", "std_dev", "skewness", "kurtosis", "ar1"):
            np.testing.assert_array_equal(check[statistic].round(2), check[f"paper_{statistic}"])
        row = tables["table_2_comparison"].set_index("horizon_months").loc[3]
        self.assertEqual(row.n, 213)
        self.assertAlmostEqual(row.vrp_coefficient, 0.475, delta=0.005)
        self.assertAlmostEqual(row.adj_r2_pct, 6.90, delta=0.10)
        self.assertEqual(int(tables["table_4_quarterly"]["model"].nunique()), 14)
        self.assertEqual(int(tables["table_6_tradeoff"]["model"].nunique()), 3)


if __name__ == "__main__":
    unittest.main()
