# Task API

A small task management REST API built with FastAPI, used to practice DevOps end to end: tests, containers, CI/CD, observability, security and Kubernetes.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create a task |
| GET | `/tasks/{id}` | Get one task |
| PUT | `/tasks/{id}` | Replace a task |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/metrics` | Prometheus metrics |

Interactive documentation: `/docs`. Data is kept in memory and is lost on restart.

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/OnsChebel/task-api.git
cd task-api
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
uvicorn app.main:app --reload
```

The API runs on http://localhost:8000.

## API examples

Bash syntax (Linux, macOS, Git Bash). On Windows you can use `/docs` instead.

```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title": "Write the report"}'
curl http://localhost:8000/tasks
curl -X PUT http://localhost:8000/tasks/1 -H "Content-Type: application/json" -d '{"title": "Write the report", "done": true}'
curl -X DELETE http://localhost:8000/tasks/1
```

An empty title returns `422`; an unknown id returns `404`.

## Docker

API only:

```bash
docker build -t task-api .
docker run --rm -p 8000:8000 task-api
```

Published image (available after the pipeline has run on `main`):

```bash
docker run --rm -p 8000:8000 <DOCKERHUB_USERNAME>/task-api:latest
```

API with the monitoring stack:

```bash
docker compose up --build
docker compose down
```

## Observability

| Signal | Implementation | Where to look |
|---|---|---|
| Metrics | Request count and response time (Prometheus) | http://localhost:9090 |
| Dashboard | Grafana, dashboard "Task API" (default login `admin` / `admin`, local use only) | http://localhost:3000 |
| Logs | One JSON line per request, with `trace_id` for traced requests | `docker compose logs api` |
| Traces | OpenTelemetry, sent to Jaeger | http://localhost:16686 |

Without `OTEL_EXPORTER_OTLP_ENDPOINT`, traces are printed to the console.

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`):

1. `test`: runs pytest.
2. `sast`: static analysis with Bandit.
3. `build-scan-push`: builds the image, scans the running API with OWASP ZAP, and pushes to Docker Hub (only on `main`).
4. `deploy`: deploys to a temporary kind cluster and runs a smoke test.

Required repository secrets: `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.

The scan reports are attached to each workflow run (`sast-bandit`, `dast-zap`).

## Kubernetes

With [kind](https://kind.sigs.k8s.io/) and kubectl (also works in GitHub Codespaces):

```bash
kind create cluster
docker build -t task-api:ci .
kind load docker-image task-api:ci
kubectl apply -f k8s/
kubectl rollout status deployment/task-api
kubectl port-forward service/task-api 8080:80
```

Then open http://localhost:8080/docs.

The deployment runs one replica (because storage is in memory), as a non-root user, with health probes and resource limits.
