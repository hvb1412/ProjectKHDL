import unittest

import numpy as np
import pandas as pd

from backend.src.inference.artifacts import load_artifacts
from backend.src.inference.clustering import cluster_coordinates
from research.scripts.export_inference_artifacts import ARTIFACT_DIR, DATA_DIR, RESULTS_DIR, TARGET


class ArchiveResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifacts = load_artifacts(ARTIFACT_DIR)

    def test_classifier_accuracy_matches_saved_test_results(self):
        test = pd.read_csv(DATA_DIR / "test_data.csv", index_col="row_id")
        train = pd.read_csv(DATA_DIR / "train_data.csv")
        features = test[self.artifacts["config"]["feature_columns"]]
        report = pd.read_csv(RESULTS_DIR / "metrics/final_test_metrics.csv", index_col="model_id")
        sources = pd.read_csv(DATA_DIR / "dataset_merged.csv", usecols=["source_dataset"])["source_dataset"]
        test_sources = sources.loc[test.index]
        source_report = pd.read_csv(
            RESULTS_DIR / "metrics/test_results_by_source.csv", index_col=["model_id", "source_dataset"],
        )
        predictions = {"majority_baseline": np.full(len(test), train[TARGET].mode().iat[0])}
        for model_id, model in self.artifacts["models"].items():
            estimator = model["estimator"]
            predictions[model_id] = estimator.predict(features)
            labels = estimator.classes_[estimator.predict_proba(features).argmax(axis=1)]
            np.testing.assert_array_equal(labels, predictions[model_id])

        self.assertCountEqual(report.index.tolist(), predictions)
        self.assertEqual(len(source_report), len(predictions) * test_sources.nunique())
        for model_id, prediction in predictions.items():
            with self.subTest(model=model_id):
                correct = prediction == test[TARGET].to_numpy()
                self.assertAlmostEqual(report.loc[model_id, "test_accuracy"], correct.mean())
                for source in test_sources.unique():
                    mask = test_sources.eq(source).to_numpy()
                    positive = mask & test[TARGET].eq(1).to_numpy()
                    row = source_report.loc[(model_id, source)]
                    self.assertEqual(row["test_rows"], mask.sum())
                    self.assertEqual(row["correct"], correct[mask].sum())
                    self.assertAlmostEqual(row["test_accuracy"], correct[mask].mean())
                    self.assertEqual(row["label_1_rows"], positive.sum())
                    self.assertEqual(row["label_1_correct"], correct[positive].sum())

    def test_kmeans_assignments_and_projection_match_saved_results(self):
        raw = pd.read_csv(DATA_DIR / "dataset_merged.csv")
        saved = pd.read_csv(RESULTS_DIR / "clustering/cluster_assignments.csv", index_col="row_id")
        self.assertEqual(len(self.artifacts["clusters"]), 1)
        cluster = next(iter(self.artifacts["clusters"].values()))
        features, points = cluster_coordinates(cluster, raw.loc[saved.index])

        np.testing.assert_array_equal(cluster["kmeans"].predict(features), saved["cluster_id"])
        np.testing.assert_allclose(points, saved[["pc1", "pc2"]].to_numpy(), atol=1e-10)
