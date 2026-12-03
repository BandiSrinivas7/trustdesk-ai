import os
from pathlib import Path
from app.services.retriever import PolicyRetriever

APP_ROOT = Path(__file__).resolve().parents[2]          # backend/ locally, /app in Docker
CANDIDATES = [
    Path(os.environ["POLICY_DIR"]) if os.environ.get("POLICY_DIR") else None,
    APP_ROOT / "data" / "policies",                      # Docker image
    APP_ROOT.parent / "data" / "policies",               # repo checkout
    Path("/data/policies"),
]
CANDIDATES = [p for p in CANDIDATES if p]
POLICY_DIR = next((p for p in CANDIDATES if p.exists()), CANDIDATES[0])
retriever = PolicyRetriever(str(POLICY_DIR))
