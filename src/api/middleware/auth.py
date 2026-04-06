from fastapi import HTTPException, Request

from src.config.settings import get_settings


async def verify_api_key(request: Request) -> dict:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Missing API key")
    key = auth.replace("Bearer ", "")
    api_keys = get_settings().get_api_keys_map()
    if key not in api_keys:
        raise HTTPException(403, "Invalid API key")
    return api_keys[key]
