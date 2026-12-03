import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db.session import Base
from app.models.entities import Order, Ticket
from app.services.agent import SupportAgent
from app.services.retriever import HybridPolicyRetriever
from app.services.evaluation import build_cases, run_evaluation


@pytest.fixture()
def db():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(eng)
    s = sessionmaker(bind=eng)()
    for i, st in enumerate(["OUT_FOR_DELIVERY", "SHIPPED", "DELIVERED", "PROCESSING", "SHIPPED"], 1):
        s.add(Order(id=f"ORD-100{i}", customer_id=f"C{i}", product="Item", status=st, total=1.0,
                    expected_delivery="2026-12-03", last_updated="2026-11-25"))
    s.commit()
    yield s
    s.close()


@pytest.fixture(scope="module")
def retriever():
    return HybridPolicyRetriever(os.environ["POLICY_DIR"])


def test_order_status_and_ticket_persistence(db, retriever):
    a = SupportAgent(retriever)
    assert a.run(db, "where is ord 1001")["decision"] == "ANSWER"
    r = a.run(db, "Where is ORD-9999?")
    assert r["decision"] == "HANDOFF"
    db.commit()
    assert db.query(Ticket).count() == 1


def test_exactly_100_cases():
    assert len(build_cases()) == 100


def test_regression_gate_passes(db, retriever):
    rep = run_evaluation(db, retriever)
    bad = [(x["question"], x["actual_decision"]) for x in rep["results"] if not x["decision_ok"]]
    assert not bad, bad
    assert rep["passed"] and rep["answer_quality"] == 1.0
    assert db.query(Ticket).count() == 0  # eval must not create real tickets
