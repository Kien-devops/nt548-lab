import os
import time
import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.models import Order, OrderCreate

app = FastAPI(title="NT548 Lab 3 Order Service", version="1.0.0")

CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8001")
ORDERS: dict[int, Order] = {}

HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["service", "method", "endpoint", "status"],
)
HTTP_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["service", "method", "endpoint"],
)


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    HTTP_REQUESTS.labels(
        service="order-service",
        method=request.method,
        endpoint=request.url.path,
        status=str(response.status_code),
    ).inc()
    HTTP_LATENCY.labels(
        service="order-service",
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)
    return response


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


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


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
