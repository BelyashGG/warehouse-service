from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.order import OrderCreate, OrderResponse
from app.crud import order as crud_order
from app.crud.order import InsufficientStockError

router = APIRouter(prefix="/api/orders", tags=["Orders"])

@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate, db: AsyncSession = Depends(get_db)):
    try:
        return await crud_order.create_order(db, order)
    except InsufficientStockError as e:
        # 409 Conflict - идеальный код для нехватки товара
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        # 400 Bad Request - для дубликатов SKU или отсутствия товара
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await crud_order.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await crud_order.cancel_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    # Если заказ уже был отменен, вернется 200 OK с текущим статусом (идемпотентность)
    return order