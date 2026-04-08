"""Pydantic schemas for billing requests and purchase responses."""
from __future__ import annotations

import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------------------
# Request
# ---------------------------------------------------------------------------

class BillItemIn(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class DenominationIn(BaseModel):
    """Count of each denomination note/coin provided by the customer."""
    d500: int = Field(0, ge=0)
    d100: int = Field(0, ge=0)
    d50: int = Field(0, ge=0)
    d20: int = Field(0, ge=0)
    d10: int = Field(0, ge=0)
    d5: int = Field(0, ge=0)
    d2: int = Field(0, ge=0)
    d1: int = Field(0, ge=0)

    def to_dict(self) -> dict[int, int]:
        return {
            500: self.d500,
            100: self.d100,
            50: self.d50,
            20: self.d20,
            10: self.d10,
            5: self.d5,
            2: self.d2,
            1: self.d1,
        }


class GenerateBillRequest(BaseModel):
    customer_email: EmailStr
    items: list[BillItemIn] = Field(..., min_length=1)
    denominations: DenominationIn
    cash_paid: float = Field(..., ge=0)


# ---------------------------------------------------------------------------
# Response
# ---------------------------------------------------------------------------

class BillLineItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product_id: int
    product_name: str
    unit_price: float
    quantity: int
    purchase_price: float
    tax_percentage: float
    tax_for_item: float
    total_price_for_item: float


class BillSummary(BaseModel):
    total_price_without_tax: float
    total_tax: float
    net_price: float
    rounded_net_price: float
    cash_paid: float
    balance: float
    balance_denominations: dict[int, int]


class PurchaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    customer_email: str
    created_at: datetime.datetime
    total_price_without_tax: float
    total_tax: float
    net_price: float
    rounded_net_price: float
    cash_paid: float
    balance: float


class PurchaseDetailRead(PurchaseRead):
    items: list[BillLineItem] = []


class GenerateBillResponse(BaseModel):
    purchase_id: int
    customer_email: str
    items: list[BillLineItem]
    summary: BillSummary