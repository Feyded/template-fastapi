from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.extension import _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware

from app.core.logging import setup_logging
from app.core.rate_limiter import limiter
from app.core.settings import settings
from app.exception_handlers import app_error_handler
from app.exceptions import AppError
from app.features.auth.router import router as auth_router
from app.features.tasks.router import router as task_router
from app.features.users.router import router as user_router
from app.integrations.redis.client import redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis_client

    yield

    await redis_client.close()


setup_logging()

is_production = settings.app_env == "production"

app = FastAPI(
    title="FastAPI Template",
    lifespan=lifespan,
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json",
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)
app.add_exception_handler(AppError, app_error_handler)

app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(task_router)
app.include_router(user_router)


@app.get("/")
def root():
    return {"message": "FastAPI Template is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
