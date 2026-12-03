up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f backend

seed:
	docker compose exec backend python /scripts/seed.py

test:
	cd backend && python -m pytest -q

eval:
	docker compose exec backend python -c "from app.db.session import SessionLocal; from app.services.runtime import retriever; from app.services.evaluation import run_evaluation; print(run_evaluation(SessionLocal(), retriever))"
