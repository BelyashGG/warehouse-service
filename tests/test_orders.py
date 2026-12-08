import pytest
import asyncio

@pytest.fixture
async def product(client):
    resp = await client.post("/api/products", json={"sku": "P1", "name": "Товар", "price": 100, "stock": 5})
    return resp.json()["id"]

@pytest.mark.asyncio
async def test_successful_order(client, product):
    resp = await client.post("/api/orders", json={"items": [{"product_id": product, "quantity": 2}]})
    assert resp.status_code == 201
    assert resp.json()["status"] == "Reserved"

@pytest.mark.asyncio
async def test_insufficient_stock(client, product):
    resp = await client.post("/api/orders", json={"items": [{"product_id": product, "quantity": 10}]})
    assert resp.status_code == 409
    p_resp = await client.get(f"/api/products/{product}")
    assert p_resp.json()["stock"] == 5

@pytest.mark.asyncio
async def test_cancel_order(client, product):
    resp = await client.post("/api/orders", json={"items": [{"product_id": product, "quantity": 5}]})
    order_id = resp.json()["id"]
    
    c_resp = await client.post(f"/api/orders/{order_id}/cancel")
    assert c_resp.status_code == 200
    assert c_resp.json()["status"] == "Cancelled"
    
    p_resp = await client.get(f"/api/products/{product}")
    assert p_resp.json()["stock"] == 5
    
    await client.post(f"/api/orders/{order_id}/cancel")
    p_resp2 = await client.get(f"/api/products/{product}")
    assert p_resp2.json()["stock"] == 5

@pytest.mark.asyncio
async def test_concurrent_reservation(client):
    resp = await client.post("/api/products", json={"sku": "LAST-1", "name": "Последний", "price": 1000, "stock": 1})
    p_id = resp.json()["id"]

    async def make_order():
        return await client.post("/api/orders", json={"items": [{"product_id": p_id, "quantity": 1}]})

    results = await asyncio.gather(make_order(), make_order())
    statuses = [r.status_code for r in results]
    
    assert statuses.count(201) == 1
    assert statuses.count(409) == 1
    
    p_resp = await client.get(f"/api/products/{p_id}")
    assert p_resp.json()["stock"] == 0

@pytest.mark.asyncio
async def test_get_order(client, product):
    resp = await client.post("/api/orders", json={"items": [{"product_id": product, "quantity": 1}]})
    o_id = resp.json()["id"]
    response = await client.get(f"/api/orders/{o_id}")
    assert response.status_code == 200
    assert response.json()["id"] == o_id

@pytest.mark.asyncio
async def test_order_unknown_product(client):
    response = await client.post("/api/orders", json={"items": [{"product_id": 9999, "quantity": 1}]})
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_order_not_found(client):
    response = await client.get("/api/orders/9999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_duplicate_products_in_order(client, product):
    response = await client.post("/api/orders", json={"items": [
        {"product_id": product, "quantity": 1}, 
        {"product_id": product, "quantity": 1}
    ]})
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_cancel_order_not_found(client):
    response = await client.post("/api/orders/9999/cancel")
    assert response.status_code == 404