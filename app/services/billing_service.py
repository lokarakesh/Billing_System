"""
Billing service — orchestrates bill generation, persistence, and email dispatch.

Responsibilities (SRP):
  - Validate items and stock availability
  - Calculate per-line and aggregate totals
  - Persist Purchase + PurchaseItems atomically
  - Enqueue background email via EmailService
"""
import math
from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.purchase import Purchase, PurchaseItem
from app.schemas.billing import (
    GenerateBillRequest,
    GenerateBillResponse,
    BillLineItem,
    BillSummary,
    PurchaseRead,
    PurchaseDetailRead,
)
from app.services.denomination_calculator import calculate_balance_denominations
from app.services.email_service import EmailService
from app.core.config import get_settings


class BillingService:
    """All billing domain logic."""

    def __init__(self, db: Session) -> None:
        self._db = db
        self._email_svc = EmailService()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate_bill(
        self,
        request: GenerateBillRequest,
        background_tasks: BackgroundTasks,
    ) -> GenerateBillResponse:
        products = self._fetch_and_validate_products(request)
        line_items, totals = self._compute_totals(request, products)
        balance = round(request.cash_paid - totals["rounded_net_price"], 2)

        if balance < 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cash paid is less than the bill amount.",
            )

        balance_denoms = calculate_balance_denominations(
            balance, {d: 999 for d in get_settings().denominations}
        )

        purchase = self._persist(request, line_items, totals, balance)
        self._deduct_stock(products, request)

        summary = BillSummary(
            total_price_without_tax=totals["total_without_tax"],
            total_tax=totals["total_tax"],
            net_price=totals["net_price"],
            rounded_net_price=totals["rounded_net_price"],
            cash_paid=request.cash_paid,
            balance=balance,
            balance_denominations=balance_denoms,
        )

        # Fire-and-forget email in background
        background_tasks.add_task(
            self._email_svc.send_invoice,
            customer_email=request.customer_email,
            purchase_id=purchase.id,
            items=[item.model_dump() for item in line_items],
            summary=summary.model_dump(),
        )

        return GenerateBillResponse(
            purchase_id=purchase.id,
            customer_email=request.customer_email,
            items=line_items,
            summary=summary,
        )

    def get_purchases_by_email(self, email: str) -> list[PurchaseRead]:
        purchases = (
            self._db.query(Purchase)
            .filter(Purchase.customer_email == email)
            .order_by(Purchase.created_at.desc())
            .all()
        )
        return [PurchaseRead.model_validate(p) for p in purchases]

    def get_purchase_detail(self, purchase_id: int) -> PurchaseDetailRead | None:
        purchase = (
            self._db.query(Purchase)
            .filter(Purchase.id == purchase_id)
            .first()
        )
        if not purchase:
            return None

        items = []
        for pi in purchase.items:
            items.append(
                BillLineItem(
                    product_id=pi.product_id,
                    product_name=pi.product.name,
                    unit_price=pi.unit_price,
                    quantity=pi.quantity,
                    purchase_price=pi.purchase_price,
                    tax_percentage=pi.tax_percentage,
                    tax_for_item=pi.tax_for_item,
                    total_price_for_item=pi.total_price_for_item,
                )
            )

        return PurchaseDetailRead(
            id=purchase.id,
            customer_email=purchase.customer_email,
            created_at=purchase.created_at,
            total_price_without_tax=purchase.total_price_without_tax,
            total_tax=purchase.total_tax,
            net_price=purchase.net_price,
            rounded_net_price=purchase.rounded_net_price,
            cash_paid=purchase.cash_paid,
            balance=purchase.balance,
            items=items,
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _fetch_and_validate_products(
        self, request: GenerateBillRequest
    ) -> dict[int, Product]:
        products: dict[int, Product] = {}
        for item in request.items:
            product = self._db.query(Product).filter(Product.id == item.product_id).first()
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product ID {item.product_id} not found.",
                )
            if product.available_stocks < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=(
                        f"Insufficient stock for '{product.name}'. "
                        f"Available: {product.available_stocks}, Requested: {item.quantity}"
                    ),
                )
            products[item.product_id] = product
        return products

    def _compute_totals(
        self, request: GenerateBillRequest, products: dict[int, Product]
    ) -> tuple[list[BillLineItem], dict]:
        line_items: list[BillLineItem] = []
        total_without_tax = 0.0
        total_tax = 0.0

        for item in request.items:
            product = products[item.product_id]
            purchase_price = round(product.price * item.quantity, 2)
            tax_for_item = round(purchase_price * product.tax_percentage / 100, 2)
            total_for_item = round(purchase_price + tax_for_item, 2)

            total_without_tax += purchase_price
            total_tax += tax_for_item

            line_items.append(
                BillLineItem(
                    product_id=product.id,
                    product_name=product.name,
                    unit_price=product.price,
                    quantity=item.quantity,
                    purchase_price=purchase_price,
                    tax_percentage=product.tax_percentage,
                    tax_for_item=tax_for_item,
                    total_price_for_item=total_for_item,
                )
            )

        total_without_tax = round(total_without_tax, 2)
        total_tax = round(total_tax, 2)
        net_price = round(total_without_tax + total_tax, 2)
        rounded_net_price = float(math.floor(net_price))

        return line_items, {
            "total_without_tax": total_without_tax,
            "total_tax": total_tax,
            "net_price": net_price,
            "rounded_net_price": rounded_net_price,
        }

    def _persist(
        self,
        request: GenerateBillRequest,
        line_items: list[BillLineItem],
        totals: dict,
        balance: float,
    ) -> Purchase:
        purchase = Purchase(
            customer_email=request.customer_email,
            total_price_without_tax=totals["total_without_tax"],
            total_tax=totals["total_tax"],
            net_price=totals["net_price"],
            rounded_net_price=totals["rounded_net_price"],
            cash_paid=request.cash_paid,
            balance=balance,
        )
        self._db.add(purchase)
        self._db.flush()  # get purchase.id before adding items

        for li in line_items:
            self._db.add(
                PurchaseItem(
                    purchase_id=purchase.id,
                    product_id=li.product_id,
                    quantity=li.quantity,
                    unit_price=li.unit_price,
                    tax_percentage=li.tax_percentage,
                    purchase_price=li.purchase_price,
                    tax_for_item=li.tax_for_item,
                    total_price_for_item=li.total_price_for_item,
                )
            )

        self._db.commit()
        self._db.refresh(purchase)
        return purchase

    def _deduct_stock(
        self, products: dict[int, Product], request: GenerateBillRequest
    ) -> None:
        for item in request.items:
            products[item.product_id].available_stocks -= item.quantity
        self._db.commit()