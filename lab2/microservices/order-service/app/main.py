import os
import httpx
from fastapi import FastAPI, HTTPException

from app.models import Order, OrderCreate

app = FastAPI(title="NT548 Order Service", version="1.0.0")

CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8001")
ORDERS: dict[int, Order] = {}


def fetch_product(product_id: int) -> dict:
    try:
        response = httpx.get(
            f"{CATALOG_SERVICE_URL}/products/{product_id}",
            timeout=3.0,
        )
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Catalog service unavailable: {exc}",
        ) from exc

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found in catalog")
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="Catalog service error")
    return response.json()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "order-service"}


@app.get("/orders", response_model=list[Order])
def list_orders() -> list[Order]:
    return list(ORDERS.values())


@app.post("/orders", response_model=Order, status_code=201)
def create_order(payload: OrderCreate) -> Order:
    product = fetch_product(payload.product_id)
    next_id = max(ORDERS.keys(), default=0) + 1
    total_price = round(float(product["price"]) * payload.quantity, 2)
    order = Order(
        id=next_id,
        product_id=payload.product_id,
        product_name=str(product["name"]),
        quantity=payload.quantity,
        total_price=total_price,
        status="created",
    )
    ORDERS[next_id] = order
    return order
