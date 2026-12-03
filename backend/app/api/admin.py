from dataclasses import asdict
from fastapi import APIRouter
from app.services.evaluation import build_cases

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/evaluation-cases")
def evaluation_cases():
    return [asdict(c) for c in build_cases()]
