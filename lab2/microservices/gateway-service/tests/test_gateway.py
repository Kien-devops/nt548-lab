from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "gateway-service"}


def test_get_products_proxies_to_catalog() -> None:
    expected = [{"id": 1, "name": "AWS Cloud Lab Kit", "price": 25.0, "stock": 50}]
    with patch("app.main.forward_request", return_value=(200, expected)):
        response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json() == expected


def test_create_order_proxies_to_order_service() -> None:
    expected = {
        "id": 1,
        "product_id": 1,
        "product_name": "AWS Cloud Lab Kit",
        "quantity": 2,
        "total_price": 50.0,
        "status": "created",
    }
    with patch("app.main.forward_request", return_value=(201, expected)):
        response = client.post("/api/orders", json={"product_id": 1, "quantity": 2})

    assert response.status_code == 201
    assert response.json()["total_price"] == 50.0
