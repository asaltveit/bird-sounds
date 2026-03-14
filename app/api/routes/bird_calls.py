"""GET /api/bird-calls: fetch bird call recordings by species and optional description."""

from fastapi import APIRouter, HTTPException, Query

from app.config import settings
from app.schemas.recordings import RecordingResponse
from app.services import xenocanto

router = APIRouter()

DESCRIPTION_VALUES = ("old", "sickly", "healthy", "baby")
TYPE_VALUES = ("song", "call")


@router.get(
    "/bird-calls",
    response_model=list[RecordingResponse],
    summary="Get bird call recordings",
    description="Returns a set of bird call audio metadata (including URLs) for the given species. "
    "Optional description (old/sickly/healthy/baby) maps to xeno-canto filters where possible.",
)
async def get_bird_calls(
    species: str = Query(..., description="Species name (e.g. scientific 'Parus major' or common)"),
    description: str
    | None = Query(
        None,
        description="Optional: old, sickly, healthy, or baby (affects type filter when applicable)",
    ),
    limit: int = Query(
        default=None,
        ge=1,
        le=50,
        description="Max number of recordings to return",
    ),
    type_override: str
    | None = Query(
        None,
        alias="type",
        description="Override sound type: song or call",
    ),
) -> list[RecordingResponse]:
    if not species.strip():
        return []

    if not (settings.xenocanto_api_key or "").strip():
        raise HTTPException(
            status_code=503,
            detail="Xeno-canto API key not configured. Set BIRD_XENOCANTO_API_KEY. Get a key at https://xeno-canto.org/account",
        )

    if description is not None and description.lower() not in DESCRIPTION_VALUES:
        description = None
    if type_override is not None and type_override.lower() not in TYPE_VALUES:
        type_override = None

    effective_limit = limit if limit is not None else settings.default_limit
    effective_limit = min(effective_limit, settings.max_limit)

    recordings = await xenocanto.fetch_recordings(
        species=species,
        description=description,
        type_override=type_override,
        limit=effective_limit,
    )
    return recordings
