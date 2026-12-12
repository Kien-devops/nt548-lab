from fastapi import FastAPI, HTTPException

from app.models import Product, ProductCreate

app = FastAPI(title="NT548 Catalog Service", version="1.0.0")

PRODUCTS: dict[int, Product] = {
    1: Product(id=1, name="AWS Cloud Lab Kit", price=25.0, stock=50),
    2: Product(id=2, name="DevOps Pipeline Guide", price=15.0, stock=100),
}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "catalog-service"}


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
