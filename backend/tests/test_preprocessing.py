import unittest

import numpy as np
import pandas as pd

from backend.src.inference.artifacts import read_json
from backend.src.inference.preprocessing import apply_scaling, build_feature_frame
from research.scripts.export_inference_artifacts import ARTIFACT_DIR, DATA_DIR, SCALE_COLUMNS, TARGET


class PreprocessingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = read_json(ARTIFACT_DIR / "preprocessing.json")
        cls.raw = pd.read_csv(DATA_DIR / "dataset_merged.csv")

    def test_matches_saved_features_for_all_rows(self):
        expected = pd.read_csv(DATA_DIR / "preprocessed_data.csv")
        features = apply_scaling(build_feature_frame(self.raw, self.config), self.config)
        columns = expected.columns.drop(TARGET).tolist()
        self.assertEqual(features.columns.tolist(), columns)
        np.testing.assert_allclose(
            features.to_numpy(), expected[columns].to_numpy(), rtol=1e-8, atol=1e-8
        )

    def test_scaling_and_usage_cutoff_are_fitted_on_training_rows_only(self):
        row_ids = [
            pd.read_csv(DATA_DIR / f"{split}_data.csv")["row_id"]
            for split in ("train", "validation", "test")
        ]
        combined = pd.concat(row_ids, ignore_index=True)
        self.assertCountEqual(combined.to_list(), self.raw.index.to_list())
        train = self.raw.loc[row_ids[0]]
        self.assertAlmostEqual(
            self.config["heavy_usage_threshold"], train["daily_social_media_hours"].quantile(0.75)
        )
        unscaled_train = build_feature_frame(train, self.config)
        for column in SCALE_COLUMNS:
            with self.subTest(column=column):
                self.assertAlmostEqual(self.config["scaling"][column]["mean"], unscaled_train[column].mean())
                self.assertAlmostEqual(self.config["scaling"][column]["scale"], unscaled_train[column].std(ddof=0))
