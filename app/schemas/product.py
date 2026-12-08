from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class ProductBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    price: Decimal = Field(..., gt=0) # Цена должна быть > 0

class ProductCreate(ProductBase):
    stock: int = Field(..., ge=0) # Остаток не может быть отрицательным

class ProductResponse(ProductBase):
    id: int
    stock: int

    model_config = ConfigDict(from_attributes=True)

class ProductStockUpdate(BaseModel):
    stock: int = Field(..., ge=0)