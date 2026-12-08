from fastapi import FastAPI
from app.api import products, orders

app = FastAPI(
    title="Warehouse Service",
    description="Сервис учёта товаров и резервирования остатков",
    version="1.0.0"
)

# Подключаем роутеры
app.include_router(products.router)
app.include_router(orders.router)

@app.get("/")
async def root():
    return {"message": "Warehouse API is running. Go to /docs for Swagger UI."}