from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.metrics import Metrics

router=APIRouter(prefix='/api/metrics',tags=['metrics'])
@router.get('')
def metrics(db:Session=Depends(get_db)): return Metrics.summarize(db)
