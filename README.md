# Task API

Petite API REST de gestion de tâches (FastAPI).

## Lancer en local

```bash
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Documentation interactive : http://localhost:8000/docs

## Tests

```bash
pytest
```

## Exemple

```bash
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title": "Ma tâche"}'
curl http://localhost:8000/tasks
```
