from fastapi import APIRouter, HTTPException, Request

from ..inference.clustering import assign_clusters
from ..inference.prediction import predict
from .schemas import ClusterResult, ModelOption, PredictionRequest, PredictionResult, Profile


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/models", response_model=list[ModelOption])
def list_models(request: Request):
    models = request.app.state.artifacts["models"]
    return [
        {"id": model["id"], "label": model["label"], "kind": model["kind"]}
        for model in models.values()
    ]


@router.post("/predict", response_model=PredictionResult)
def predict_profile(body: PredictionRequest, request: Request):
    artifacts = request.app.state.artifacts
    model = artifacts["models"].get(body.model_id)
    if model is None:
        raise HTTPException(status_code=404, detail="Mô hình không có trong danh sách.")
    return predict(model, body.profile.model_dump(), artifacts["config"])


@router.post("/cluster", response_model=ClusterResult)
def cluster_profile(profile: Profile, request: Request):
    models = request.app.state.artifacts["clusters"]
    return assign_clusters(models, profile.model_dump())


@router.get("/cluster-background")
def cluster_background(request: Request):
    return request.app.state.artifacts["cluster_background"]
