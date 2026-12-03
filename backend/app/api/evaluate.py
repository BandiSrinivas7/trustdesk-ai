from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.runtime import retriever
from app.services.evaluation import run_evaluation, build_cases

router = APIRouter(prefix="/api/evaluate", tags=["evaluation"])

@router.get("/cases")
def cases():
    return {"total": len(build_cases()), "cases": [c.__dict__ for c in build_cases()]}

@router.post("/run")
def evaluate(db: Session = Depends(get_db)):
    return run_evaluation(db, retriever)
