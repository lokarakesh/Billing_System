"""
Views router — serves Jinja2-rendered HTML pages.

Routes:
  GET  /           → Billing page (Page 1)
  GET  /bill/{id}  → Bill result page (Page 2)
  GET  /history    → Customer purchase history lookup
  GET  /products   → Product management page (CRUD)
"""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.services.billing_service import BillingService
from app.services.denomination_calculator import calculate_balance_denominations
from app.services.product_service import ProductService

router = APIRouter(tags=["Views"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()


@router.get("/", response_class=HTMLResponse)
def billing_page(request: Request, db: Session = Depends(get_db)):
    products = ProductService(db).get_all()
    return templates.TemplateResponse(
        "billing.html",
        {
            "request": request,
            "products": products,
            "denominations": settings.denominations,
        },
    )


@router.get("/bill/{purchase_id}", response_class=HTMLResponse)
def bill_result_page(purchase_id: int, request: Request, db: Session = Depends(get_db)):
    detail = BillingService(db).get_purchase_detail(purchase_id)
    if not detail:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase not found.")
    all_avail = {d: 9999 for d in settings.denominations}
    balance_denoms = calculate_balance_denominations(detail.balance, all_avail)

    return templates.TemplateResponse(
        "bill_result.html",
        {
            "request": request,
            "purchase": detail,
            "balance_denoms": balance_denoms,
        },
    )


@router.get("/history", response_class=HTMLResponse)
def history_page(request: Request, email: str = "", db: Session = Depends(get_db)):
    purchases = []
    if email:
        purchases = BillingService(db).get_purchases_by_email(email)
    return templates.TemplateResponse(
        "history.html",
        {"request": request, "email": email, "purchases": purchases},
    )


@router.get("/products-page", response_class=HTMLResponse)
def products_page(request: Request, db: Session = Depends(get_db)):
    products = ProductService(db).get_all()
    return templates.TemplateResponse(
        "products.html",
        {"request": request, "products": products},
    )