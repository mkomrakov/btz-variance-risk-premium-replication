import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import pandas as pd

from btz.training import predict, save_model, train_model


class TrainingTest(unittest.TestCase):
    def setUp(self):
        months = pd.period_range("2000-01", periods=18, freq="M")
        self.panel = pd.DataFrame({
            "excess_return": [7, 1, 3, 5, 6, 8, 1, 2, 4, 7, 4, 11, 5, 8, 7, -2, 1, 5],
            "vrp": np.arange(len(months), dtype=float),
        }, index=months)
        self.cutoff = "2000-10"

    def test_return_windows_do_not_cross_the_cutoff(self):
        artifact = train_model(self.panel, self.cutoff)
        evaluation = artifact["holdout_evaluation"]
        self.assertEqual(evaluation["training_last_forecast_origin"], "2000-07")
        self.assertEqual(evaluation["first_forecast_origin"], "2000-10")
        self.assertEqual(evaluation["first_return_month"], "2000-11")
        self.assertEqual(evaluation["training_observations"], 7)
        self.assertEqual(evaluation["observations"], 6)

        updated = self.panel.copy()
        updated.loc["2000-11":, "excess_return"] += 100
        new_evaluation = train_model(updated, self.cutoff)["holdout_evaluation"]
        self.assertEqual(evaluation["training_coefficients"], new_evaluation["training_coefficients"])
        self.assertEqual(evaluation["benchmark_forecast"], new_evaluation["benchmark_forecast"])
        self.assertNotEqual(evaluation["rmse"], new_evaluation["rmse"])

    def test_saved_model_forecasts_with_the_full_sample_coefficients(self):
        artifact = train_model(self.panel, self.cutoff)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "model.json"
            save_model(artifact, path)
            saved = json.loads(path.read_text(encoding="utf-8"))
            beta = saved["full_sample_fit"]["coefficients"]
            self.assertEqual(saved, artifact)
            self.assertAlmostEqual(predict(path, 20.0), beta["intercept"] + 20 * beta["vrp"])

    def test_cutoff_must_leave_a_complete_holdout_window(self):
        with self.assertRaisesRegex(ValueError, "three months"):
            train_model(self.panel, "2001-04")
