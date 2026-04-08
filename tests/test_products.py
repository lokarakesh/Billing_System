"""Tests for /api/v1/products/ endpoints."""
import pytest


class TestProductCreate:
    def test_create_product_success(self, client):
        res = client.post("/api/v1/products/", json={
            "name": "Widget A",
            "available_stocks": 50,
            "price": 99.99,
            "tax_percentage": 18.0,
        })
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "Widget A"
        assert data["price"] == 99.99
        assert data["tax_percentage"] == 18.0
        assert data["id"] is not None

    def test_create_product_missing_name(self, client):
        res = client.post("/api/v1/products/", json={
            "available_stocks": 10,
            "price": 10.0,
            "tax_percentage": 5.0,
        })
        assert res.status_code == 422

    def test_create_product_negative_price(self, client):
        res = client.post("/api/v1/products/", json={
            "name": "Bad",
            "available_stocks": 10,
            "price": -5.0,
            "tax_percentage": 0.0,
        })
        assert res.status_code == 422

    def test_create_product_zero_stock_allowed(self, client):
        res = client.post("/api/v1/products/", json={
            "name": "Out of stock item",
            "available_stocks": 0,
            "price": 10.0,
            "tax_percentage": 0.0,
        })
        assert res.status_code == 201


class TestProductRead:
    def test_list_products(self, client, sample_product):
        res = client.get("/api/v1/products/")
        assert res.status_code == 200
        assert isinstance(res.json(), list)
        ids = [p["id"] for p in res.json()]
        assert sample_product["id"] in ids

    def test_get_product_by_id(self, client, sample_product):
        res = client.get(f"/api/v1/products/{sample_product['id']}")
        assert res.status_code == 200
        assert res.json()["name"] == sample_product["name"]

    def test_get_product_not_found(self, client):
        res = client.get("/api/v1/products/99999")
        assert res.status_code == 404


class TestProductUpdate:
    def test_update_product(self, client, sample_product):
        res = client.patch(f"/api/v1/products/{sample_product['id']}", json={
            "price": 75.00,
            "available_stocks": 200,
        })
        assert res.status_code == 200
        data = res.json()
        assert data["price"] == 75.00
        assert data["available_stocks"] == 200

    def test_update_nonexistent_product(self, client):
        res = client.patch("/api/v1/products/99999", json={"price": 10.0})
        assert res.status_code == 404


class TestProductDelete:
    def test_delete_product(self, client):
        # Create a product to delete
        create_res = client.post("/api/v1/products/", json={
            "name": "To Delete",
            "available_stocks": 5,
            "price": 1.0,
            "tax_percentage": 0.0,
        })
        pid = create_res.json()["id"]

        del_res = client.delete(f"/api/v1/products/{pid}")
        assert del_res.status_code == 204

        get_res = client.get(f"/api/v1/products/{pid}")
        assert get_res.status_code == 404

    def test_delete_nonexistent_product(self, client):
        res = client.delete("/api/v1/products/99999")
        assert res.status_code == 404