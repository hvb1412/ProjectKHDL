import unittest

import numpy as np
import pandas as pd

from backend.src.inference.artifacts import read_json
from backend.src.inference.preprocessing import apply_scaling, build_feature_frame
from research.scripts.export_inference_artifacts import ARTIFACT_DIR, RESEARCH_DIR, TARGET


class PreprocessingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = read_json(ARTIFACT_DIR / "preprocessing.json")
        cls.raw = pd.read_csv(RESEARCH_DIR / "data/processed/dataset_merged.csv")

    def test_matches_saved_features_for_all_rows(self):
        expected = pd.read_csv(RESEARCH_DIR / "data/processed/preprocessed_data.csv")
        features = apply_scaling(build_feature_frame(self.raw, self.config), self.config)
        columns = expected.columns.drop(TARGET).tolist()
        self.assertEqual(features.columns.tolist(), columns)
        np.testing.assert_allclose(
            features.to_numpy(), expected[columns].to_numpy(), rtol=1e-8, atol=1e-8
        )

    def test_heavy_usage_boundary(self):
        profile = self.raw.iloc[:2].copy()
        profile["daily_social_media_hours"] = [6.2, 6.3]
        features = build_feature_frame(profile, self.config)
        self.assertEqual(features["heavy_sm_user"].tolist(), [0, 1])
