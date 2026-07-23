"""Health / meta."""
from fastapi import APIRouter

from ..config import settings

router = APIRouter(tags=["meta"])


@router.get("/health")
def health():
    return {"status": "ok", "provider": settings.provider}
