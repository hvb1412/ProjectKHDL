from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api.routes import router
from .inference.artifacts import load_artifacts
from .settings import ARTIFACT_DIR, CORS_ORIGINS


@asynccontextmanager
async def lifespan(app):
    try:
        app.state.artifacts = load_artifacts(ARTIFACT_DIR)
    except Exception as error:
        raise RuntimeError(
            f"Không nạp được mô hình từ {ARTIFACT_DIR}. "
            "Kiểm tra ARTIFACT_DIR và hướng dẫn xuất mô hình trong README."
        ) from error
    yield


app = FastAPI(title="Teen Social Media Stress Analysis", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request: Request, error: RequestValidationError):
    detail = [
        {key: item[key] for key in ("loc", "msg", "type")}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detail})


app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(router)
