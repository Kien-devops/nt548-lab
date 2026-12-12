from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "catalog-service"}


def test_list_and_get_products() -> None:
    list_res = client.get("/products")
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 2

    item_res = client.get("/products/1")
    assert item_res.status_code == 200
    assert item_res.json()["id"] == 1


def test_get_missing_product_returns_404() -> None:
    response = client.get("/products/9999")
    assert response.status_code == 404


def test_create_product() -> None:
    response = client.post(
        "/products",
        json={"name": "Kubernetes Handbook", "price": 30.0, "stock": 10},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Kubernetes Handbook"
    assert data["id"] >= 3
