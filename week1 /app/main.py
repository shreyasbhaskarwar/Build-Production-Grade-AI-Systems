from app.config import settings
from app.logging_setup import configure_logging
from app.schemas import (
    AskRequest,
    AskResponse,
    ClassifyRequest,
    ClassifyResponse,
    HealthResponse,
)
from app.services.intent_model import IntentModel, load_default_model
from app.services.llm import LLMService
from fastapi import FastAPI, Request
import logging
import time
import uuid

configure_logging()
logger = logging.getLogger("acme.api")

app = FastAPI(title="Acme Enterprise AI Platform", version="0.1.0")
llm = LLMService()
intent_model: IntentModel | None = None


@app.on_event("startup")
def _load_artifact() -> None:
    global intent_model
    intent_model = load_default_model()
    logger.info(
        "artifact_loaded",
        extra={"request_id": "-", "model_version": intent_model.model_version},
    )


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_complete",
        extra={
            "request_id": request_id,
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "latency_ms": round(elapsed_ms, 2),
        },
    )
    return response


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        env=settings.app_env,
        model_version=settings.model_version,
        artifact_loaded=intent_model is not None,
    )


@app.post("/classify", response_model=ClassifyResponse)
async def classify(body: ClassifyRequest) -> ClassifyResponse:
    assert intent_model is not None
    result = intent_model.predict(body.text)
    return ClassifyResponse(**result)


@app.post("/ask", response_model=AskResponse)
async def ask(body: AskRequest, request: Request) -> AskResponse:
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    intent = intent_model.predict(body.question) if intent_model else None
    logger.info("ask_received", extra={"request_id": request_id, "question": body.question[:200]})
    answer = await llm.complete(body.question, request_id=request_id)
    if intent:
        answer = f"(intent={intent['label']}@{intent['model_version']}) {answer}"
    return AskResponse(
        answer=answer,
        request_id=request_id,
        model=settings.llm_model,
        intent=intent,
    )
