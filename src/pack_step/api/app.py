from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pack_step.api.routes import router
from pack_step.inference.model_loader import get_registry


@asynccontextmanager
async def lifespan(app: FastAPI):
    registry = get_registry()
    app.state.models_ready = registry.is_ready()
    yield


app = FastAPI(
    title="Pack Step",
    description="CatBoost-based cardboard box packaging recommendation service",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
