import unittest

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import f1_score, roc_auc_score

from backend.src.api.schemas import Profile
from backend.src.inference.artifacts import load_artifacts
from backend.src.inference.clustering import cluster_coordinates
from research.scripts.export_inference_artifacts import ARTIFACT_DIR, RESEARCH_DIR


class ArchiveResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifacts = load_artifacts(ARTIFACT_DIR)

    def test_classifier_metrics_match_saved_test_results(self):
        test = pd.read_csv(RESEARCH_DIR / "data/processed/test_data.csv")
        features = test[self.artifacts["config"]["feature_columns"]]
        labels = test["depression_label"]
        ml_report = pd.read_csv(RESEARCH_DIR / "models/ml/exported_top_models.csv")
        dl_report = pd.read_csv(RESEARCH_DIR / "models/dl/exported_top_dl_models.csv")
        expected_dl = dl_report.loc[dl_report["validation_rank"] == 1].iloc[0]

        for model_id, model in self.artifacts["models"].items():
            with self.subTest(model=model_id):
                if model["kind"] == "dl":
                    inputs = torch.tensor(features.to_numpy(dtype="float32"))
                    with torch.inference_mode():
                        probability = torch.sigmoid(model["estimator"](inputs)).flatten().numpy()
                    expected_f1 = expected_dl["f1"]
                    expected_auc = expected_dl["roc_auc"]
                else:
                    probability = model["estimator"].predict_proba(features)[:, 1]
                    expected_ml = ml_report.loc[ml_report["path"].str.endswith(f"/{model_id}.pkl")].iloc[0]
                    expected_f1 = expected_ml["test_f1"]
                    expected_auc = expected_ml["test_roc_auc"]

                prediction = (probability >= model["threshold"]).astype(int)
                self.assertAlmostEqual(f1_score(labels, prediction), expected_f1, places=6)
                self.assertAlmostEqual(roc_auc_score(labels, probability), expected_auc, places=4)

    def test_four_clustering_models_match_saved_assignments(self):
        raw = pd.read_csv(RESEARCH_DIR / "data/processed/dataset_merged.csv")
        assignments = pd.read_csv(
            RESEARCH_DIR / "results/clustering/multi_view_cluster_assignments.csv",
            index_col="row_id",
        ).sort_index()
        profiles = raw.loc[assignments.index, list(Profile.model_fields)]
        for view, model in self.artifacts["clusters"].items():
            with self.subTest(view=view):
                coordinates, _ = cluster_coordinates(model, profiles)
                predicted_ids = model["kmeans"].predict(coordinates)
                np.testing.assert_array_equal(predicted_ids, assignments[f"{view}_cluster_id"])
