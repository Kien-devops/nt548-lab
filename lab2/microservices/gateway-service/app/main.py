import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="NT548 API Gateway", version="1.0.0")

CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8001")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8002")


class GatewayOrderRequest(BaseModel):
    product_id: int = Field(..., ge=1)
    quantity: int = Field(..., ge=1, le=100)


def forward_request(method: str, url: str, json_body: dict | None = None) -> tuple[int, object]:
    try:
        response = httpx.request(method, url, json=json_body, timeout=5.0)
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Upstream service unavailable: {exc}",
        ) from exc

    if response.status_code >= 400:
        raise HTTPException(status_code=response.status_code, detail=response.text)
    return response.status_code, response.json()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "gateway-service"}


@app.get("/api/products")
def get_products() -> object:
    _, data = forward_request("GET", f"{CATALOG_SERVICE_URL}/products")
    return data


@app.get("/api/orders")
def get_orders() -> object:
    _, data = forward_request("GET", f"{ORDER_SERVICE_URL}/orders")
    return data


@app.post("/api/orders", status_code=201)
def create_order(payload: GatewayOrderRequest) -> object:
    _, data = forward_request("POST", f"{ORDER_SERVICE_URL}/orders", payload.model_dump())
    return data
