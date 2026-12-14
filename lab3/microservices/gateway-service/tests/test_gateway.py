from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_metrics() -> None:
    assert client.get("/health").status_code == 200
    assert client.get("/simulate-error").status_code == 500
    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "http_requests_total" in metrics_res.text
    assert 'status="500"' in metrics_res.text


def test_get_products_proxies_to_catalog() -> None:
    expected = [{"id": 1, "name": "AWS Cloud Lab Kit", "price": 25.0, "stock": 50}]
    with patch("app.main.forward_request", return_value=(200, expected)):
        res = client.get("/api/products")
    assert res.status_code == 200
    assert res.json() == expected
