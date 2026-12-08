import pytest

@pytest.mark.asyncio
async def test_create_product(client):
    response = await client.post("/api/products", json={"sku": "SKU-1", "name": "Товар 1", "price": 100, "stock": 10})
    assert response.status_code == 201
    assert response.json()["sku"] == "SKU-1"

@pytest.mark.asyncio
async def test_create_duplicate_sku(client):
    await client.post("/api/products", json={"sku": "SKU-1", "name": "Товар 1", "price": 100, "stock": 10})
    response = await client.post("/api/products", json={"sku": "SKU-1", "name": "Товар 2", "price": 200, "stock": 5})
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_negative_price(client):
    response = await client.post("/api/products", json={"sku": "SKU-2", "name": "Товар 2", "price": -10, "stock": 5})
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_get_products(client):
    await client.post("/api/products", json={"sku": "SKU-GET", "name": "Товар", "price": 100, "stock": 10})
    response = await client.get("/api/products")
    assert response.status_code == 200
    assert len(response.json()) > 0

@pytest.mark.asyncio
async def test_update_stock(client):
    resp = await client.post("/api/products", json={"sku": "SKU-UPD", "name": "Товар", "price": 100, "stock": 10})
    p_id = resp.json()["id"]
    response = await client.patch(f"/api/products/{p_id}/stock", json={"stock": 20})
    assert response.status_code == 200
    assert response.json()["stock"] == 20

@pytest.mark.asyncio
async def test_get_product_not_found(client):
    response = await client.get("/api/products/9999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_update_stock_not_found(client):
    response = await client.patch("/api/products/9999/stock", json={"stock": 10})
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_get_products_with_search(client):
    await client.post("/api/products", json={"sku": "FIND-ME", "name": "Уникальный товар", "price": 100, "stock": 10})
    response = await client.get("/api/products?search=Уникальный")
    assert response.status_code == 200
    assert len(response.json()) == 1

@pytest.mark.asyncio
async def test_get_products_pagination(client):
    # Создаем 3 товара
    for i in range(3):
        await client.post("/api/products", json={"sku": f"PAG-{i}", "name": "Товар", "price": 100, "stock": 10})
    
    # Запрашиваем только 1, пропуская 1
    response = await client.get("/api/products?skip=1&limit=1")
    assert response.status_code == 200
    assert len(response.json()) == 1