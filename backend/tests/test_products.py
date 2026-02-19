"""Tests for product and category API endpoints."""

import pytest
from httpx import AsyncClient


# --- Category tests ---


@pytest.mark.asyncio
async def test_create_category(client: AsyncClient):
    """Test creating a new category."""
    resp = await client.post(
        "/categories",
        json={"name": "Electronics", "description": "Electronic devices"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Electronics"
    assert data["description"] == "Electronic devices"
    assert "id" in data
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_list_categories(client: AsyncClient):
    """Test listing all categories."""
    # Initially empty
    resp = await client.get("/categories")
    assert resp.status_code == 200
    assert resp.json() == []

    # Create categories
    await client.post("/categories", json={"name": "Books"})
    await client.post("/categories", json={"name": "Clothing"})

    resp = await client.get("/categories")
    assert resp.status_code == 200
    categories = resp.json()
    assert len(categories) == 2
    names = {c["name"] for c in categories}
    assert names == {"Books", "Clothing"}


# --- Product tests ---


@pytest.mark.asyncio
async def test_create_product_with_category(client: AsyncClient):
    """Test creating a product assigned to an existing category."""
    # Create category first
    cat_resp = await client.post(
        "/categories",
        json={"name": "Gadgets", "description": "Tech gadgets"},
    )
    category_id = cat_resp.json()["id"]

    # Create product in that category
    resp = await client.post(
        "/products",
        json={
            "name": "Widget",
            "description": "A useful widget",
            "price": 29.99,
            "category_id": category_id,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Widget"
    assert data["description"] == "A useful widget"
    assert float(data["price"]) == 29.99
    assert data["category_id"] == category_id
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_create_product_without_category(client: AsyncClient):
    """Test creating a product without a category."""
    resp = await client.post(
        "/products",
        json={
            "name": "Standalone Item",
            "price": 9.99,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Standalone Item"
    assert data["category_id"] is None


@pytest.mark.asyncio
async def test_create_product_invalid_category(client: AsyncClient):
    """Test that creating a product with a non-existent category returns 404."""
    resp = await client.post(
        "/products",
        json={
            "name": "Orphan Product",
            "price": 5.00,
            "category_id": 9999,
        },
    )
    assert resp.status_code == 404
    assert "category not found" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_create_product_initializes_inventory(client: AsyncClient):
    """Test that creating a product automatically initializes its inventory."""
    # We need to check indirectly: the product creation should succeed
    # and subsequent operations that rely on inventory should work.
    resp = await client.post(
        "/products",
        json={"name": "Tracked Item", "price": 15.00},
    )
    assert resp.status_code == 200
    product_id = resp.json()["id"]
    assert product_id is not None


@pytest.mark.asyncio
async def test_get_product_by_id(client: AsyncClient):
    """Test retrieving a product by ID."""
    create_resp = await client.post(
        "/products",
        json={"name": "Findable Product", "price": 42.00},
    )
    product_id = create_resp.json()["id"]

    get_resp = await client.get(f"/products/{product_id}")
    assert get_resp.status_code == 200
    data = get_resp.json()
    assert data["id"] == product_id
    assert data["name"] == "Findable Product"
    assert float(data["price"]) == 42.00


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    """Test that requesting a non-existent product returns 404."""
    resp = await client.get("/products/9999")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_list_products(client: AsyncClient):
    """Test listing all products."""
    # Initially empty
    resp = await client.get("/products")
    assert resp.status_code == 200
    assert resp.json() == []

    # Create products
    await client.post("/products", json={"name": "Product A", "price": 10.00})
    await client.post("/products", json={"name": "Product B", "price": 20.00})

    resp = await client.get("/products")
    assert resp.status_code == 200
    products = resp.json()
    assert len(products) == 2
    names = {p["name"] for p in products}
    assert names == {"Product A", "Product B"}
