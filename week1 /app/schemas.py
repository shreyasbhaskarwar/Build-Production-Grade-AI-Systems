from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class AskResponse(BaseModel):
    answer: str
    request_id: str
    model: str
    intent: dict | None = None


class ClassifyRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class ClassifyResponse(BaseModel):
    label: str
    confidence: float
    scores: dict
    model_version: str
    artifact_sha256: str


class HealthResponse(BaseModel):
    status: str
    service: str
    env: str
    model_version: str
    artifact_loaded: bool
