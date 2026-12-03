import os
from pathlib import Path

# Tests run on in-memory SQLite and the repo's policy files; no Postgres/Redis needed.
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("REDIS_URL", "redis://127.0.0.1:1/0")
os.environ["OPENAI_API_KEY"] = ""
os.environ.setdefault("POLICY_DIR", str(Path(__file__).resolve().parents[2] / "data" / "policies"))
