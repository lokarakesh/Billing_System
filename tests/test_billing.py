"""Tests for /api/v1/billing/ endpoints and billing calculations."""
import pytest


def _build_bill_payload(product_id: int, quantity: int = 2, cash: float = 500.0) -> dict:
    return {
        "customer_email": "test@example.com",
        "items": [{"product_id": product_id, "quantity": quantity}],
        "denominations": {
            "d500": 1, "d100": 0, "d50": 0,
            "d20": 0, "d10": 0, "d5": 0, "d2": 0, "d1": 0,
        },
        "cash_paid": cash,
    }


class TestGenerateBill:
    def test_generate_bill_success(self, client, sample_product):
        """Bill with 2 × ₹50 widget at 10% tax = ₹110 total, pay ₹500, balance ₹390."""
        pid = sample_product["id"]
        res = client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 2, 500.0))
        assert res.status_code == 201
        data = res.json()

        assert data["customer_email"] == "test@example.com"
        assert data["purchase_id"] is not None

        summary = data["summary"]
        assert summary["total_price_without_tax"] == pytest.approx(100.00, rel=1e-3)
        assert summary["total_tax"] == pytest.approx(10.00, rel=1e-3)
        assert summary["net_price"] == pytest.approx(110.00, rel=1e-3)
        assert summary["rounded_net_price"] == pytest.approx(110.00, rel=1e-3)
        assert summary["cash_paid"] == pytest.approx(500.00, rel=1e-3)
        assert summary["balance"] == pytest.approx(390.00, rel=1e-3)

    def test_generate_bill_insufficient_cash(self, client, sample_product):
        pid = sample_product["id"]
        res = client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 2, 5.0))
        assert res.status_code == 422
        assert "less than" in res.json()["detail"].lower()

    def test_generate_bill_invalid_product(self, client):
        res = client.post("/api/v1/billing/generate", json=_build_bill_payload(99999, 1, 100.0))
        assert res.status_code == 404

    def test_generate_bill_insufficient_stock(self, client):
        # Create a product with only 1 in stock
        create = client.post("/api/v1/products/", json={
            "name": "Scarce Item",
            "available_stocks": 1,
            "price": 10.0,
            "tax_percentage": 0.0,
        })
        pid = create.json()["id"]
        res = client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 5, 100.0))
        assert res.status_code == 422
        assert "insufficient stock" in res.json()["detail"].lower()

    def test_stock_is_deducted_after_bill(self, client, sample_product):
        pid = sample_product["id"]
        before = client.get(f"/api/v1/products/{pid}").json()["available_stocks"]
        client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 1, 200.0))
        after = client.get(f"/api/v1/products/{pid}").json()["available_stocks"]
        assert after == before - 1

    def test_generate_bill_empty_items(self, client):
        payload = {
            "customer_email": "x@x.com",
            "items": [],
            "denominations": {"d500": 0,"d100":0,"d50":0,"d20":0,"d10":0,"d5":0,"d2":0,"d1":0},
            "cash_paid": 100.0,
        }
        res = client.post("/api/v1/billing/generate", json=payload)
        assert res.status_code == 422

    def test_generate_bill_invalid_email(self, client, sample_product):
        payload = _build_bill_payload(sample_product["id"])
        payload["customer_email"] = "not-an-email"
        res = client.post("/api/v1/billing/generate", json=payload)
        assert res.status_code == 422

    def test_line_item_calculations(self, client, sample_product):
        """Verify per-line tax and total calculations."""
        pid = sample_product["id"]
        # product: price=50, tax=10%, qty=3
        payload = _build_bill_payload(pid, 3, 200.0)
        res = client.post("/api/v1/billing/generate", json=payload)
        assert res.status_code == 201
        item = res.json()["items"][0]
        assert item["purchase_price"] == pytest.approx(150.00, rel=1e-3)   # 50*3
        assert item["tax_for_item"] == pytest.approx(15.00, rel=1e-3)      # 150*10%
        assert item["total_price_for_item"] == pytest.approx(165.00, rel=1e-3)

    def test_balance_denominations_returned(self, client, sample_product):
        """Balance should contain a non-empty denomination breakdown."""
        pid = sample_product["id"]
        res = client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 1, 500.0))
        assert res.status_code == 201
        denoms = res.json()["summary"]["balance_denominations"]
        assert isinstance(denoms, dict)
        total = sum(int(k) * v for k, v in denoms.items())
        assert total == pytest.approx(res.json()["summary"]["balance"], abs=1)


class TestPurchaseHistory:
    def test_get_purchases_by_email(self, client, sample_product):
        pid = sample_product["id"]
        email = "history@test.com"
        payload = _build_bill_payload(pid, 1, 200.0)
        payload["customer_email"] = email
        client.post("/api/v1/billing/generate", json=payload)

        res = client.get(f"/api/v1/billing/purchases?email={email}")
        assert res.status_code == 200
        data = res.json()
        assert len(data) >= 1
        assert all(p["customer_email"] == email for p in data)

    def test_get_purchases_unknown_email(self, client):
        res = client.get("/api/v1/billing/purchases?email=nobody@nowhere.com")
        assert res.status_code == 200
        assert res.json() == []

    def test_get_purchase_detail(self, client, sample_product):
        pid = sample_product["id"]
        gen_res = client.post("/api/v1/billing/generate", json=_build_bill_payload(pid, 1, 200.0))
        purchase_id = gen_res.json()["purchase_id"]

        res = client.get(f"/api/v1/billing/purchases/{purchase_id}")
        assert res.status_code == 200
        data = res.json()
        assert data["id"] == purchase_id
        assert len(data["items"]) == 1

    def test_get_purchase_detail_not_found(self, client):
        res = client.get("/api/v1/billing/purchases/99999")
        assert res.status_code == 404