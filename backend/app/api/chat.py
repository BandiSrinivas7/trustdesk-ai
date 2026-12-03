import time
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.entities import Conversation
from app.services.agent import SupportAgent
from app.services.runtime import retriever
from app.services.cache import ResponseCache
from app.schemas.chat import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])
cache = ResponseCache()

@router.post("")
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    trace_id = str(uuid.uuid4())
    t0 = time.perf_counter()
    cached = cache.get(req.message)
    if cached and cached.get("decision") == "ANSWER":
        latency_ms = round((time.perf_counter()-t0)*1000, 2)
        hit = {**cached, "cached": True, "trace_id": trace_id, "latency_ms": latency_ms}
        db.add(Conversation(message=req.message, response=hit["answer"], decision=hit["decision"], confidence=hit["confidence"], citations=hit["citations"], tools_used=hit["tools_used"], latency_ms=latency_ms))
        db.commit()
        return hit
    result = SupportAgent(retriever).run(db, req.message)
    latency_ms = round((time.perf_counter()-t0)*1000, 2)
    result.update({"cached": False, "trace_id": trace_id, "latency_ms": latency_ms})
    db.add(Conversation(message=req.message, response=result["answer"], decision=result["decision"], confidence=result["confidence"], citations=result["citations"], tools_used=result["tools_used"], latency_ms=latency_ms))
    # Order status is live data: never serve it from cache.
    if result["decision"] == "ANSWER" and "get_order_status" not in result["tools_used"]:
        cache.set(req.message, result)
    db.commit()
    return result
