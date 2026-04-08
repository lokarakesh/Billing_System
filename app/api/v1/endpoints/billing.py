"""Billing endpoints — generate bill and query purchase history."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.billing import (
    GenerateBillRequest,
    GenerateBillResponse,
    PurchaseRead,
    PurchaseDetailRead,
)
from app.services.billing_service import BillingService

router = APIRouter(prefix="/billing", tags=["Billing"])


def _get_service(db: Session = Depends(get_db)) -> BillingService:
    return BillingService(db)


@router.post("/generate", response_model=GenerateBillResponse, status_code=status.HTTP_201_CREATED)
def generate_bill(
    request: GenerateBillRequest,
    background_tasks: BackgroundTasks,
    svc: BillingService = Depends(_get_service),
):
    """
    Generate a bill, persist it, deduct stock, and dispatch invoice email
    asynchronously in a background task.
    """
    return svc.generate_bill(request, background_tasks)


@router.get("/purchases", response_model=list[PurchaseRead])
def get_purchase_history(email: str, svc: BillingService = Depends(_get_service)):
    """Return all purchases for a given customer email."""
    return svc.get_purchases_by_email(email)


@router.get("/purchases/{purchase_id}", response_model=PurchaseDetailRead)
def get_purchase_detail(purchase_id: int, svc: BillingService = Depends(_get_service)):
    """Return full detail (line items) for a single purchase."""
    detail = svc.get_purchase_detail(purchase_id)
    if not detail:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase not found.")
    return detail