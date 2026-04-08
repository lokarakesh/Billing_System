"""Tests for HTML view routes."""


class TestViews:
    def test_billing_page_loads(self, client, sample_product):
        res = client.get("/")
        assert res.status_code == 200
        assert b"Billing Page" in res.content or b"NEW BILL" in res.content

    def test_history_page_loads(self, client):
        res = client.get("/history")
        assert res.status_code == 200
        assert b"HISTORY" in res.content or b"history" in res.content.lower()

    def test_products_page_loads(self, client, sample_product):
        res = client.get("/products-page")
        assert res.status_code == 200
        assert b"PRODUCTS" in res.content or b"products" in res.content.lower()

    def test_bill_result_page(self, client, sample_product):
        # Generate a bill first
        payload = {
            "customer_email": "view@test.com",
            "items": [{"product_id": sample_product["id"], "quantity": 1}],
            "denominations": {"d500":1,"d100":0,"d50":0,"d20":0,"d10":0,"d5":0,"d2":0,"d1":0},
            "cash_paid": 500.0,
        }
        gen = client.post("/api/v1/billing/generate", json=payload)
        assert gen.status_code == 201
        pid = gen.json()["purchase_id"]

        res = client.get(f"/bill/{pid}")
        assert res.status_code == 200
        assert b"view@test.com" in res.content

    def test_bill_result_not_found(self, client):
        res = client.get("/bill/99999")
        assert res.status_code == 404

    def test_history_page_with_email_filter(self, client, sample_product):
        payload = {
            "customer_email": "filterme@test.com",
            "items": [{"product_id": sample_product["id"], "quantity": 1}],
            "denominations": {"d500":1,"d100":0,"d50":0,"d20":0,"d10":0,"d5":0,"d2":0,"d1":0},
            "cash_paid": 200.0,
        }
        client.post("/api/v1/billing/generate", json=payload)

        res = client.get("/history?email=filterme@test.com")
        assert res.status_code == 200
        assert b"filterme@test.com" in res.content