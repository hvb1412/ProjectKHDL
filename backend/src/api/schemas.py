from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    age: int = Field(ge=13, le=19)
    gender: Literal["female", "male"]
    platform_usage: Literal["Instagram", "TikTok", "Both", "Other"]
    social_interaction_level: Literal["low", "medium", "high"]
    daily_social_media_hours: float = Field(ge=0, le=10)
    sleep_hours: float = Field(ge=3, le=10)
    screen_time_before_sleep: float = Field(ge=0, le=4)
    physical_activity: float = Field(ge=0, le=3)
    academic_performance: float = Field(ge=1, le=4)
    stress_level: int = Field(ge=1, le=10)
    anxiety_level: int = Field(ge=1, le=10)


class PredictionRequest(BaseModel):
    model_id: str = Field(min_length=1)
    profile: Profile


class ModelOption(BaseModel):
    id: str
    label: str
    kind: Literal["ml", "dl"]


class PredictionResult(BaseModel):
    model_id: str
    probability: float
    prediction: Literal[0, 1]
    threshold: float


class ClusterView(BaseModel):
    view: str
    title: str
    cluster_id: int
    cluster_name: str
    method: str
    k: int
    point: tuple[float, float]


class ClusterResult(BaseModel):
    persona: str
    views: list[ClusterView]
