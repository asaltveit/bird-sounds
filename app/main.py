"""FastAPI app: CORS and router."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import bird_calls

app = FastAPI(
    title="Bird Calls API",
    description="API for Unity to fetch bird call audio by species and optional description.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bird_calls.router, prefix="/api", tags=["bird-calls"])
