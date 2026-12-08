from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductStockUpdate

async def create_product(db: AsyncSession, product_in: ProductCreate) -> Product:
    db_product = Product(
        sku=product_in.sku,
        name=product_in.name,
        price=product_in.price,
        stock=product_in.stock
    )
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product

async def get_products(db: AsyncSession, skip: int = 0, limit: int = 10, search: str = None):
    stmt = select(Product)
    if search:
        stmt = stmt.where(Product.name.ilike(f"%{search}%") | Product.sku.ilike(f"%{search}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_product(db: AsyncSession, product_id: int) -> Product | None:
    return await db.get(Product, product_id)

async def update_stock(db: AsyncSession, product_id: int, stock_update: ProductStockUpdate) -> Product | None:
    product = await get_product(db, product_id)
    if not product:
        return None
    product.stock = stock_update.stock
    await db.commit()
    await db.refresh(product)
    return product