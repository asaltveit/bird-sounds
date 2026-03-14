"""xeno-canto API v3 client for fetching bird recordings by species and description."""

import httpx
from app.config import settings
from app.schemas.recordings import RecordingResponse

XC_BASE = "https://xeno-canto.org/api/3/recordings"
# Fallback download URL when response has no 'file' field
XC_DOWNLOAD_TEMPLATE = "https://xeno-canto.org/{id}/download"


def _build_query(species: str, description: str | None, type_override: str | None) -> str:
    """Build xeno-canto query string from species and optional description/type."""
    parts = [species.strip()]
    if type_override and type_override.lower() in ("song", "call"):
        parts.append(f"type:{type_override.lower()}")
    elif description:
        d = description.lower()
        if d == "healthy":
            parts.append("type:song")  # prefer song for "healthy"
        elif d == "baby":
            parts.append("type:call")  # juveniles often use calls
        # old / sickly: no direct mapping, leave as species-only
    return " ".join(parts)


async def fetch_recordings(
    species: str,
    description: str | None = None,
    type_override: str | None = None,
    limit: int = 10,
) -> list[RecordingResponse]:
    """
    Query xeno-canto API v3 for recordings matching species and optional description/type.
    Returns list of RecordingResponse (id, species, type, url, duration, license, quality).
    Requires settings.xenocanto_api_key to be set.
    """
    key = (settings.xenocanto_api_key or "").strip()
    if not key:
        return []

    query = _build_query(species, description, type_override)
    params: dict[str, str | int] = {
        "query": query,
        "page": 1,
        "per_page": min(limit, 500),
        "key": key,
    }

    results: list[RecordingResponse] = []
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(XC_BASE, params=params)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPStatusError, httpx.RequestError, ValueError):
        return results

    if data.get("error"):
        return results

    recordings = data.get("recordings") or []
    for rec in recordings[:limit]:
        xc_id = str(rec.get("id", ""))
        if not xc_id:
            continue
        gen = rec.get("gen", "").strip()
        sp = rec.get("sp", "").strip()
        species_name = f"{gen} {sp}".strip() or rec.get("en", "Unknown")
        sound_type = (rec.get("type") or "song").strip() or "song"
        file_url = (rec.get("file") or "").strip()
        if not file_url:
            file_url = XC_DOWNLOAD_TEMPLATE.format(id=xc_id)
        if file_url.startswith("//"):
            file_url = "https:" + file_url
        length = rec.get("length")
        if length is None:
            length = 0.0
        try:
            duration = float(length)
        except (TypeError, ValueError):
            duration = 0.0
        license_ = (rec.get("lic") or "").strip() or "Unknown"
        quality = (rec.get("q") or "").strip() or None

        results.append(
            RecordingResponse(
                id=xc_id,
                species=species_name,
                type=sound_type,
                url=file_url,
                duration=duration,
                license=license_,
                quality=quality,
            )
        )

    return results
