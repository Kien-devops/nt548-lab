import time
from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.models import Product, ProductCreate

app = FastAPI(title="NT548 Lab 3 Catalog Service", version="1.0.0")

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

PRODUCTS: dict[int, Product] = {
    1: Product(id=1, name="AWS Cloud Lab Kit", price=25.0, stock=50),
    2: Product(id=2, name="DevOps Pipeline Guide", price=15.0, stock=100),
}


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    HTTP_REQUESTS.labels(
        service="catalog-service",
        method=request.method,
        endpoint=request.url.path,
        status=str(response.status_code),
    ).inc()
    HTTP_LATENCY.labels(
        service="catalog-service",
        method=request.method,
        endpoint=request.url.path,
    ).observe(duration)
    return response


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "catalog-service"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/products", response_model=list[Product])
def list_products() -> list[Product]:
    return list(PRODUCTS.values())


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> Product:
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/products", response_model=Product, status_code=201)
def create_product(payload: ProductCreate) -> Product:
    next_id = max(PRODUCTS.keys(), default=0) + 1
    product = Product(id=next_id, **payload.model_dump())
    PRODUCTS[next_id] = product
    return product
