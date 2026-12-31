from itertools import count

import pytest
from fastapi.testclient import TestClient

from app import main
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    main.tasks.clear()
    monkeypatch.setattr(main, "ids", count(1))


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


def test_blank_title_rejected():
    assert client.post("/tasks", json={"title": "   "}).status_code == 422


def test_empty_list():
    assert client.get("/tasks").json() == []


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
def test_unknown_task(method):
    response = client.request(method, "/tasks/9999", json={"title": "x"})
    assert response.status_code == 404
