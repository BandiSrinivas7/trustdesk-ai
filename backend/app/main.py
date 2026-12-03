import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import Base, engine
from app.models import entities  # noqa: F401  (register tables)
from app.api.chat import router as chat_router
from app.api.orders import router as orders_router
from app.api.health import router as health_router
from app.api.admin import router as admin_router
from app.api.evaluate import router as evaluate_router
from app.api.metrics import router as metrics_router

log = logging.getLogger("trustdesk")


def init_db(retries: int = 30, delay: float = 1.0):
    """Postgres may accept connections a few seconds after the container starts."""
    for attempt in range(1, retries + 1):
        try:
            Base.metadata.create_all(bind=engine)
            return
        except Exception as exc:
            if attempt == retries:
                raise
            log.warning("database not ready (%s/%s): %s", attempt, retries, exc)
            time.sleep(delay)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="TrustDesk AI", version="6.0.0", description="Evaluation-first AI support agent", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=False, allow_methods=["*"], allow_headers=["*"],
)
for r in (health_router, chat_router, orders_router, admin_router, evaluate_router, metrics_router):
    app.include_router(r)
