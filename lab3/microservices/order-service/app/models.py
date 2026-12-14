from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    product_id: int = Field(..., ge=1)
    quantity: int = Field(..., ge=1, le=100)


class Order(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    total_price: float
    status: str
