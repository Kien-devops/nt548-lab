from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_and_metrics() -> None:
    assert client.get("/health").status_code == 200
    assert client.get("/products").status_code == 200
    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "http_requests_total" in metrics_res.text
    assert "http_request_duration_seconds" in metrics_res.text


def test_get_missing_product_returns_404() -> None:
    assert client.get("/products/9999").status_code == 404


def test_create_product() -> None:
    res = client.post(
        "/products",
        json={"name": "Monitoring Handbook", "price": 20.0, "stock": 15},
    )
    assert res.status_code == 201
    assert res.json()["name"] == "Monitoring Handbook"
