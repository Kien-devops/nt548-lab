from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import ORDERS, app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "order-service"}


def test_create_and_list_order() -> None:
    ORDERS.clear()
    mock_product = {"id": 1, "name": "AWS Cloud Lab Kit", "price": 25.0, "stock": 50}
    with patch("app.main.fetch_product", return_value=mock_product):
        create_res = client.post("/orders", json={"product_id": 1, "quantity": 2})

    assert create_res.status_code == 201
    data = create_res.json()
    assert data["total_price"] == 50.0
    assert data["status"] == "created"

    list_res = client.get("/orders")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1
