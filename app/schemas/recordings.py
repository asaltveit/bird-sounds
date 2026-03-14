"""Pydantic models for bird call recordings."""

from pydantic import BaseModel


class RecordingResponse(BaseModel):
    """Single recording returned to the client."""

    id: str
    species: str
    type: str  # song | call | etc.
    url: str
    duration: float
    license: str
    quality: str | None = None
