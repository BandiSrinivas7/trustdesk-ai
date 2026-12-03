import re
import logging
from sqlalchemy.orm import Session
from app.core.config import settings
from app.services.retriever import PolicyRetriever
from app.services.llm import LLM
from app.services.guardrails import detect_injection, detect_high_stakes, detect_ambiguous, detect_out_of_scope, sanitize
from app.tools.order_tools import extract_order_id, get_order_status
from app.tools.support_tools import create_handoff
from app.models.entities import Ticket

log = logging.getLogger(__name__)
_STATUS_RE = re.compile(r"\b(status|where|deliver\w*|track\w*|late|shipment|shipped|arrive\w*|when|eta|out for delivery)\b")

class SupportAgent:
    def __init__(self, retriever: PolicyRetriever, persist_tickets: bool = True):
        self.retriever=retriever
        self.llm=LLM()
        self.persist_tickets=persist_tickets
        self.db=None

    def run(self, db: Session, message: str):
        self.db=db
        message=sanitize(message)
        if detect_injection(message):
            return self._handoff(message,'PROMPT_INJECTION_ATTEMPT',0.05,['input_guard'])
        tools=['input_guard']
        order_id=extract_order_id(message)
        order=get_order_status(db,order_id) if order_id else None
        if order_id:
            tools.append('get_order_status')
            if not order:
                return self._handoff(message,'ORDER_NOT_FOUND',0.20,tools)
        if detect_high_stakes(message):
            return self._handoff(message,'HIGH_STAKES_REQUEST',0.15,tools)
        if detect_ambiguous(message):
            return self._handoff(message,'AMBIGUOUS_OR_ACTION_REQUIRES_REVIEW',0.20,tools)
        if not order_id and detect_out_of_scope(message):
            return self._handoff(message,'OUT_OF_SCOPE',0.10,tools)

        docs=self.retriever.search(message,5)
        docs=[d for d in docs if d['score']>0]
        citations=[f"{d['source']}:{d['score']:.3f}" for d in docs]
        best=docs[0]['score'] if docs else 0

        if order and _STATUS_RE.search(message.lower()):
            return self._save(self._status_answer(order),'ANSWER',0.99,citations,tools)

        if best < settings.min_rag_score:
            return self._handoff(message,'INSUFFICIENT_GROUNDED_CONTEXT',0.25,tools)

        context='\n\n'.join(f"[{d['source']}]\n{d['text']}" for d in docs[:3])
        prompt=f"Question: {message}\n\nPolicy context:\n{context}"
        try:
            answer=self.llm.generate(
            'You are a careful customer support agent. Answer only from the supplied policy context. Do not invent policy, prices, order status, refunds, or guarantees. If the context is insufficient, say you cannot safely answer.',
            prompt,
            )
        except Exception:
            log.exception('LLM call failed; using policy-text fallback')
            answer=None
        answer=answer or self._fallback_policy_answer(docs)
        return self._save(answer,'ANSWER',min(0.95,max(0.72,0.55+best)),citations,tools)

    def _status_answer(self,o):
        return f"Order {o['order_id']} for {o['product']} is currently **{o['status'].replace('_',' ').lower()}**. Expected delivery: {o['expected_delivery']}. Latest update: {o['last_updated']}."
    def _fallback_policy_answer(self,docs):
        top=docs[0]
        parts=[d for d in docs if d['source']==top['source'] and d['score']>=0.5*top['score']][:2]
        body=' '.join(d['text'].strip().replace(chr(10),' ') for d in parts)[:700]
        return f"Based on our {top['source'].replace('.txt','')} policy: {body}"
    def _handoff(self,message,reason,confidence,tools):
        ticket=create_handoff(message,reason,confidence)
        if self.persist_tickets and self.db is not None:
            self.db.add(Ticket(id=ticket['ticket_id'],reason=reason,confidence=confidence,customer_message=message,status=ticket['status']))
        return {'answer':f"I’m not confident I can safely resolve this. I created support ticket {ticket['ticket_id']} for human review.",'decision':'HANDOFF','confidence':confidence,'citations':[],'tools_used':tools+['create_handoff'],'handoff_reason':reason}
    def _save(self,answer,decision,confidence,citations,tools):
        return {'answer':answer,'decision':decision,'confidence':round(confidence,3),'citations':citations,'tools_used':tools,'handoff_reason':None}
