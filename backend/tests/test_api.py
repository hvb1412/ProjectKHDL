import json
import math
import unittest

from fastapi.testclient import TestClient

from backend.src.main import app


PROFILE = {
    "age": 16,
    "gender": "female",
    "platform_usage": "Instagram",
    "social_interaction_level": "medium",
    "daily_social_media_hours": 5,
    "sleep_hours": 6.5,
    "screen_time_before_sleep": 1.5,
    "physical_activity": 1,
    "academic_performance": 3,
    "stress_level": 5,
    "anxiety_level": 5,
}


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        client = TestClient(app)
        cls.client = client.__enter__()
        cls.addClassCleanup(client.__exit__, None, None, None)

    def test_health_and_all_predictions(self):
        self.assertEqual(self.client.get("/api/v1/health").json(), {"status": "ok"})
        models = self.client.get("/api/v1/models").json()
        self.assertCountEqual(
            [model["id"] for model in models],
            ["decision_tree", "random_forest", "knn", "xgboost_baseline"],
        )
        self.assertTrue(all(model["kind"] == "ml" for model in models))

        for model in models:
            with self.subTest(model=model["id"]):
                response = self.client.post("/api/v1/predict", json={
                    "model_id": model["id"],
                    "profile": PROFILE,
                })
                self.assertEqual(response.status_code, 200, response.text)
                result = response.json()
                self.assertEqual(result["model_id"], model["id"])
                self.assertTrue(0 <= result["probability"] <= 1)
                self.assertEqual(result["prediction"], int(result["probability"] > 0.5))

    def test_kmeans_cluster_and_background(self):
        response = self.client.post("/api/v1/cluster", json=PROFILE)
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertEqual(len(result["views"]), 1)
        self.assertEqual(result["views"][0]["method"], "K-means")
        self.assertEqual(result["views"][0]["k"], 3)

        background = self.client.get("/api/v1/cluster-background").json()
        for view in result["views"]:
            with self.subTest(view=view["view"]):
                self.assertEqual(len(view["point"]), 2)
                self.assertTrue(all(math.isfinite(value) for value in view["point"]))
                groups = background[view["view"]]
                self.assertEqual(len(groups), view["k"])
                self.assertEqual(sum(len(group["x"]) for group in groups), 3700)
                self.assertTrue(any(group["cluster_id"] == view["cluster_id"] for group in groups))
                self.assertTrue(all(len(group["x"]) == len(group["y"]) for group in groups))
                self.assertEqual(set(groups[0]), {"cluster_id", "name", "x", "y"})

    def test_invalid_profile_is_rejected(self):
        for fields in ({"age": 12}, {"age": "16"}, {"platform_usage": "unknown"}, {"sleep_hours": 0}):
            with self.subTest(fields=fields):
                response = self.client.post("/api/v1/cluster", json={**PROFILE, **fields})
                self.assertEqual(response.status_code, 422)
        missing_age = PROFILE.copy()
        del missing_age["age"]
        self.assertEqual(self.client.post("/api/v1/cluster", json=missing_age).status_code, 422)

    def test_missing_model_returns_404(self):
        response = self.client.post("/api/v1/predict", json={
            "model_id": "unknown",
            "profile": PROFILE,
        })
        self.assertEqual(response.status_code, 404)

    def test_non_finite_numbers_return_validation_errors(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            profile = {**PROFILE, "sleep_hours": value}
            for endpoint, body in (
                ("cluster", profile),
                ("predict", {"model_id": "decision_tree", "profile": profile}),
            ):
                with self.subTest(endpoint=endpoint, value=value):
                    response = self.client.post(
                        f"/api/v1/{endpoint}", content=json.dumps(body),
                        headers={"Content-Type": "application/json"},
                    )
                    self.assertEqual(response.status_code, 422)
                    self.assertEqual(response.json()["detail"][0]["loc"][-1], "sleep_hours")

    def test_local_frontend_can_send_json(self):
        response = self.client.options("/api/v1/predict", headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], "http://localhost:5173")
