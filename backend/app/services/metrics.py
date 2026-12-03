from time import perf_counter
from sqlalchemy.orm import Session
from app.models.entities import Conversation

class Metrics:
    @staticmethod
    def summarize(db: Session):
        rows=db.query(Conversation).all()
        total=len(rows)
        if not total:
            return {'total':0,'answer_rate':0,'handoff_rate':0,'avg_confidence':0,'tool_call_rate':0,'avg_latency_ms':0}
        answers=sum(r.decision=='ANSWER' for r in rows)
        handoffs=sum(r.decision=='HANDOFF' for r in rows)
        tools=sum('get_order_status' in (r.tools_used or []) for r in rows)
        avg=sum(float(r.confidence or 0) for r in rows)/total
        return {
            'total':total,
            'answer_rate':round(answers/total,3),
            'handoff_rate':round(handoffs/total,3),
            'avg_confidence':round(avg,3),
            'tool_call_rate':round(tools/total,3),
            'avg_latency_ms':round(sum(float(r.latency_ms or 0) for r in rows)/total,2),
        }

class Timer:
    def __enter__(self): self.start=perf_counter(); return self
    def __exit__(self,*_): self.elapsed_ms=(perf_counter()-self.start)*1000
