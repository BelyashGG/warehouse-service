from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload # <-- Добавили
from app.models.product import Product
from app.models.order import Order, OrderItem, OrderStatus
from app.schemas.order import OrderCreate

class InsufficientStockError(Exception):
    pass

async def create_order(db: AsyncSession, order_in: OrderCreate) -> Order:
    product_ids = [item.product_id for item in order_in.items]
    if len(product_ids) != len(set(product_ids)):
        raise ValueError("Duplicate products in order")

    db_order = Order(status=OrderStatus.RESERVED)
    db.add(db_order)
    await db.flush()

    for item in order_in.items:
        stmt = select(Product).where(Product.id == item.product_id).with_for_update()
        result = await db.execute(stmt)
        product = result.scalar_one_or_none()

        if not product:
            raise ValueError(f"Product {item.product_id} not found")

        if product.stock < item.quantity:
            raise InsufficientStockError(f"Not enough stock for SKU {product.sku}")

        product.stock -= item.quantity
        
        db_item = OrderItem(
            order_id=db_order.id,
            product_id=product.id,
            quantity=item.quantity,
            price=product.price
        )
        db.add(db_item)

    await db.commit()
    # Явно подгружаем items для ответа
    await db.refresh(db_order, ["items"])
    return db_order

async def get_order(db: AsyncSession, order_id: int) -> Order | None:
    # Добавили selectinload(Order.items)
    stmt = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def cancel_order(db: AsyncSession, order_id: int) -> Order | None:
    # Добавили selectinload(Order.items)
    stmt = select(Order).options(selectinload(Order.items)).where(Order.id == order_id).with_for_update()
    result = await db.execute(stmt)
    order = result.scalar_one_or_none()

    if not order:
        return None
    
    if order.status == OrderStatus.CANCELLED:
        return order

    for item in order.items:
        p_stmt = select(Product).where(Product.id == item.product_id).with_for_update()
        p_result = await db.execute(p_stmt)
        product = p_result.scalar_one()
        product.stock += item.quantity

    order.status = OrderStatus.CANCELLED
    await db.commit()
    await db.refresh(order)
    return order