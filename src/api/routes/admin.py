from fastapi import APIRouter, Depends

from src.api.middleware.auth import verify_api_key
from src.prompts.registry import PromptRegistry

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/prompts")
async def list_prompts(auth: dict = Depends(verify_api_key)):
    registry = PromptRegistry()
    return registry.list_all()


@router.get("/prompts/{name}")
async def get_prompt(name: str, version: str | None = None, auth: dict = Depends(verify_api_key)):
    registry = PromptRegistry()
    if version:
        p = registry.get_version(name, version)
    else:
        p = registry.get_latest(name)
    return {
        "name": p.name,
        "version": p.version,
        "hash": p.hash,
        "template": p.template,
        "model": p.model,
        "temperature": p.temperature,
    }
