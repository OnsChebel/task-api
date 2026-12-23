from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_metrics_exposed():
    client.get("/tasks")
    body = client.get("/metrics").text
    assert 'http_requests_total{method="GET",path="/tasks",status="200"}' in body
    assert "http_request_duration_seconds" in body
