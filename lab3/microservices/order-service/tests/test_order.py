from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import ORDERS, app

client = TestClient(app)


def test_health_and_metrics() -> None:
    assert client.get("/health").status_code == 200
    metrics_res = client.get("/metrics")
    assert metrics_res.status_code == 200
    assert "http_requests_total" in metrics_res.text


def test_create_and_list_order() -> None:
    ORDERS.clear()
    mock_product = {"id": 1, "name": "AWS Cloud Lab Kit", "price": 25.0, "stock": 50}
    with patch("app.main.fetch_product", return_value=mock_product):
        create_res = client.post("/orders", json={"product_id": 1, "quantity": 2})

    assert create_res.status_code == 201
    assert create_res.json()["total_price"] == 50.0
    assert len(client.get("/orders").json()) == 1
