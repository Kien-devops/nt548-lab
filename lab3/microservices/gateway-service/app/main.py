import os
import time
import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

app = FastAPI(title="NT548 Lab 3 API Gateway", version="1.0.0")

CATALOG_SERVICE_URL = os.environ.get("CATALOG_SERVICE_URL", "http://catalog-service:8001")
ORDER_SERVICE_URL = os.environ.get("ORDER_SERVICE_URL", "http://order-service:8002")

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


class GatewayOrderRequest(BaseModel):
    product_id: int = Field(..., ge=1)
    quantity: int = Field(..., ge=1, le=100)


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    HTTP_REQUESTS.labels(
        service="gateway-service",
        method=request.method,
        endpoint=request.url.path,
        status=str(response.status_code),
    ).inc()
    HTTP_LATENCY.labels(
        service="gateway-service",
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)
    return response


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


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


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


@app.get("/simulate-error")
def simulate_error() -> None:
    raise HTTPException(status_code=500, detail="Simulated internal error for Alertmanager test")
