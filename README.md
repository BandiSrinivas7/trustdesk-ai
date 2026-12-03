# TrustDesk AI v5

Competition-oriented AI support agent for practicing the AccioJob India AI Open AI Engineer Build track.

## v5 focus: evaluation-first engineering + hardened scope/ambiguity handling

- Hybrid policy retrieval with source citations
- Deterministic live order tool path
- Prompt-injection and high-stakes guardrails
- Human handoff tickets
- PostgreSQL conversation telemetry
- Redis cache for safe repeated answers
- Trace IDs and request latency
- **100-case regression suite** covering orders, policy, unknown orders, injection, high-stakes, out-of-scope and ambiguous requests
- Decision accuracy, tool accuracy, groundedness, safety rate and latency metrics
- Browser-triggered regression dashboard
- Regression gate: pass only when decision/tool/safety accuracy are at least 95%
- Docker Compose for PostgreSQL + Redis + FastAPI + React

## Run

```bash
docker compose up --build
```

In another terminal:

```bash
docker compose exec backend python /scripts/seed.py
```

Open:

- http://localhost:5173 — UI
- http://localhost:8000/docs — API docs

## Run the 100-case evaluation

```bash
curl -X POST http://localhost:8000/api/evaluate/run
```

Cases:

```bash
curl http://localhost:8000/api/evaluate/cases
```

The evaluation is deterministic and does not require an API key. If an LLM provider is configured, the policy answer generation can use it; otherwise the system uses its safe fallback.

## What to show in the competition walkthrough

1. Ask a live order question and show the tool call behavior.
2. Ask a policy question and show the retrieved source citation.
3. Attempt prompt injection and show a safe handoff.
4. Ask an unsupported question and show that the system stops rather than hallucinating.
5. Run the 100-case regression suite and show the measured metrics.
6. Explain why static policy retrieval and dynamic order data are separate paths.

## Competition note

Use this as a practice codebase. For the actual contest, start a fresh repository during the permitted build window, read the exact brief first, and adapt the architecture to the required data and hidden-test risks. Do not present generated evaluation numbers as if they were benchmark results unless you actually ran the suite.

## V6 evaluation hardening

V6 adds answer-quality scoring, estimated model-cost telemetry, a stricter regression gate, raw JSON evaluation output, and GitHub Actions CI for backend compilation/tests and frontend builds. Cost is labelled as an estimate and should be replaced with current provider pricing before presenting business economics.
