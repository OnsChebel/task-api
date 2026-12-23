from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_task_lifecycle():
    created = client.post("/tasks", json={"title": "Écrire le Dockerfile"})
    assert created.status_code == 201
    url = f"/tasks/{created.json()['id']}"

    assert client.get(url).json()["done"] is False
    updated = client.put(url, json={"title": "Dockerfile", "done": True})
    assert updated.json()["done"] is True
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_empty_title_rejected():
    assert client.post("/tasks", json={"title": ""}).status_code == 422


def test_unknown_task():
    assert client.get("/tasks/9999").status_code == 404
