from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.schemas.product import ProductCreate, ProductResponse, ProductStockUpdate
from app.crud import product as crud_product

router = APIRouter(prefix="/api/products", tags=["Products"])

@router.post("", response_model=ProductResponse, status_code=201)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    try:
        return await crud_product.create_product(db, product)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Product with this SKU already exists")

@router.get("", response_model=list[ProductResponse])
async def get_products(
    skip: int = 0, 
    limit: int = 10, 
    search: str = Query(None, description="Search by name or SKU"),
    db: AsyncSession = Depends(get_db)
):
    return await crud_product.get_products(db, skip, limit, search)

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await crud_product.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.patch("/{product_id}/stock", response_model=ProductResponse)
async def update_stock(product_id: int, stock_update: ProductStockUpdate, db: AsyncSession = Depends(get_db)):
    product = await crud_product.update_stock(db, product_id, stock_update)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product